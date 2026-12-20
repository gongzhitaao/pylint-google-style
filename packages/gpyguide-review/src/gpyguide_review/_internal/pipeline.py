"""diff -> mechanical -> select -> judge -> filter."""

from __future__ import annotations

import collections
import dataclasses
import logging
import pathlib
from collections.abc import Sequence
from typing import Any

import anthropic

from gpyguide_review import types
from gpyguide_review._internal import diff, judge, mechanical, rules, select


@dataclasses.dataclass(frozen=True)
class Options:
    """Inputs of one review run."""

    base: str | None
    staged: bool
    files: tuple[str, ...]
    rules: tuple[types.Rule, ...]
    client: Any
    model: str
    min_confidence: float
    max_findings: int
    repo: pathlib.Path


def review(  # noqa: PLR0913
    base: str | None = None,
    *,
    staged: bool = False,
    files: Sequence[str] = (),
    rules_dir: str | pathlib.Path | None = None,
    disabled: Sequence[str] = (),
    client: anthropic.Anthropic | None = None,
    model: str = types.DEFAULT_MODEL,
    min_confidence: float = 0.7,
    max_findings: int = 20,
    repo: str | pathlib.Path = ".",
) -> list[types.Finding]:
    """Reviews the changed Python lines of a git repo.

    Args:
        base: Ref to diff against (its merge base with HEAD).  None tries
            origin/main, then origin/dev.
        staged: Review the index instead of the working tree.
        files: Review these whole files instead of a diff.
        rules_dir: Directory of overlay rule files.
        disabled: Rule ids to drop.
        client: Anthropic client for soft rules; None runs mechanical
            rules only.
        model: Model name for the soft rules.
        min_confidence: LLM findings below this are dropped.
        max_findings: Cap on LLM findings per run.
        repo: Path inside the git repo.

    Returns:
        Findings sorted by path and line.
    """
    return run(
        Options(
            base=base,
            staged=staged,
            files=tuple(files),
            rules=tuple(rules.load(rules_dir, disabled)),
            client=client,
            model=model,
            min_confidence=min_confidence,
            max_findings=max_findings,
            repo=pathlib.Path(repo),
        )
    )


def run(opts: Options) -> list[types.Finding]:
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
) -> tuple[list[types.Finding], collections.Counter]:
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
) -> tuple[list[types.Finding], collections.Counter]:
    """One judge call per file with matching soft rules; failures skip.

    Skipped files are counted in usage["judge_errors"].
    """
    system = judge.system_prompt(opts.rules)
    found, usage = [], collections.Counter()
    for file in files:
        source = (root / file.path).read_text(encoding="utf-8")
        kinds = select.touched_kinds(source, file.lines)
        matched = select.soft_rules(opts.rules, file.path, kinds)
        if not matched:
            continue
        try:
            more, used = judge.judge(
                opts.client, opts.model, system, file, source, matched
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
    soft: list[types.Finding],
    mech: list[types.Finding],
    lines: dict[str, frozenset[int]],
) -> list[types.Finding]:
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
