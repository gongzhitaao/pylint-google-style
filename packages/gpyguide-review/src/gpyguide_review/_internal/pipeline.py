"""diff -> mechanical -> select -> judge -> filter."""

from __future__ import annotations

import collections
import dataclasses
import logging
import pathlib
from collections.abc import Sequence
from typing import Any

import gpyguide_review
from gpyguide_review._internal import diff, judge, mechanical, select


@dataclasses.dataclass(frozen=True)
class Options:
    """Inputs of one review run."""

    base: str | None
    staged: bool
    files: tuple[str, ...]
    rules: tuple[gpyguide_review.Rule, ...]
    client: Any
    model: str
    min_confidence: float
    max_findings: int
    repo: pathlib.Path


def review(opts: Options) -> list[gpyguide_review.Finding]:
    """Reviews the changes that opts describes.

    Args:
        opts: The run's inputs.

    Returns:
        Findings sorted by path and line.
    """
    root, files = diff.changed_files(
        opts.repo, opts.base, opts.staged, opts.files
    )
    return review_files(opts, root, files)[0]


def review_files(
    opts: Options, root: pathlib.Path, files: Sequence[diff.FileDiff]
) -> tuple[list[gpyguide_review.Finding], collections.Counter]:
    """Reviews already collected changed files.

    Args:
        opts: The run's inputs; base, staged and files are ignored.
        root: Directory the file paths are relative to.
        files: The changed files.

    Returns:
        Findings sorted by path and line, and the LLM token usage.
    """
    lines = {f.path: f.lines for f in files}
    found = mechanical.check(root, list(lines), opts.rules)
    found = [f for f in found if f.line in lines.get(f.path, ())]
    usage = collections.Counter()
    if opts.client is not None:
        soft, usage = _judge_all(opts, root, files)
        found += _filter(opts, soft, found, lines)
    return sorted(found, key=lambda f: (f.path, f.line, f.rule_id)), usage


def _judge_all(
    opts: Options, root: pathlib.Path, files: Sequence[diff.FileDiff]
) -> tuple[list[gpyguide_review.Finding], collections.Counter]:
    """One judge call per file with matching soft rules; failures skip.

    Skipped files are counted in usage["judge_errors"].
    """
    system = judge.system_prompt(opts.rules)
    found, usage = [], collections.Counter()
    for file in files:
        source = (root / file.path).read_text(encoding="utf-8")
        kinds = select.touched_kinds(source, file.lines)
        rules = select.soft_rules(opts.rules, file.path, kinds)
        if not rules:
            continue
        try:
            more, used = judge.judge(
                opts.client, opts.model, system, file, source, rules
            )
        except judge.JudgeError as e:
            logging.warning("LLM review skipped: %s", e)
            usage["judge_errors"] += 1
            continue
        found += more
        usage += used
    return found, usage


def _filter(
    opts: Options,
    soft: list[gpyguide_review.Finding],
    mech: list[gpyguide_review.Finding],
    lines: dict[str, frozenset[int]],
) -> list[gpyguide_review.Finding]:
    """Keeps confident, changed-line, non-mechanical, unique, capped ones."""
    taken = {(f.path, f.line) for f in mech}
    kept = [
        f
        for f in soft
        if f.confidence >= opts.min_confidence
        and f.line in lines[f.path]
        and (f.path, f.line) not in taken
    ]
    kept.sort(key=lambda f: f.confidence)
    unique = {(f.rule_id, f.path, f.line): f for f in kept}
    return sorted(unique.values(), key=lambda f: -f.confidence)[
        : opts.max_findings
    ]
