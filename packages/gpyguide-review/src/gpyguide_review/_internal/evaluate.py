"""Scores the reviewer on cases built from each rule's Bad and Good code."""

from __future__ import annotations

import dataclasses
import hashlib
import itertools
import pathlib
import sys
import tempfile
import time
from collections.abc import Sequence
from typing import Any

from gpyguide_review import types
from gpyguide_review._internal import diff
from gpyguide_review._internal import judge
from gpyguide_review._internal import pipeline


@dataclasses.dataclass(frozen=True)
class Case:
    """One file to review and the rule it should (or should not) trip."""

    rule_id: str
    bad: bool
    code: str


def cases(rules: Sequence[types.Rule]) -> list[Case]:
    """Builds a bad and a good case per rule.

    Args:
        rules: The rules to build cases from.

    Returns:
        Two cases per rule.
    """
    pairs = (
        (Case(r.id, True, r.bad + "\n"), Case(r.id, False, r.good + "\n"))
        for r in rules
    )
    return list(itertools.chain.from_iterable(pairs))


def run(opts: pipeline.Options, rule_ids: Sequence[str] = ()) -> dict[str, Any]:
    """Reviews every case and scores each rule.

    Args:
        opts: Review options; rules, llm and min_confidence are
            used.  max_findings is not: a cap would hide findings.
        rule_ids: Only build cases for these rules (default: all live ones).

    Returns:
        A JSON-ready record: model, hashes, usage, latency and per-rule
        precision and recall.
    """
    live = [r for r in opts.rules if r.status != "retired"]
    if opts.llm is None:
        live = [r for r in live if r.kind == "mechanical"]
    if rule_ids:
        live = [r for r in live if r.id in rule_ids]
    all_cases = cases(live)
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        files = []
        for i, case in enumerate(all_cases):
            path = f"case_{i:03d}.py"
            (root / path).write_text(case.code, encoding="utf-8")
            files.append(diff.FileDiff(path, case.code, _all_lines(case.code)))
        start = time.monotonic()
        uncapped = dataclasses.replace(opts, max_findings=sys.maxsize)
        found, usage = pipeline.review_files(uncapped, root, files)
        seconds = time.monotonic() - start
    flagged = {(f.path, f.rule_id) for f in found}
    return {
        "model": opts.llm.model if opts.llm is not None else None,
        "prompt_hash": judge.PROMPT_HASH,
        "rule_hashes": {r.id: _hash(r.file) for r in live},
        "cases": len(all_cases),
        "usage": dict(usage),
        "seconds": round(seconds, 1),
        "rules": {r.id: _score(r.id, all_cases, files, flagged) for r in live},
    }


def _score(
    rule_id: str,
    all_cases: Sequence[Case],
    files: Sequence[diff.FileDiff],
    flagged: set[tuple[str, str]],
) -> dict[str, Any]:
    """Counts hits of rule_id: on its own Bad case (tp), elsewhere (fp).

    fp_cases names each false positive's case as <rule id>:bad|good.
    """
    tp = fn = 0
    fp_cases = []
    for case, file in zip(all_cases, files, strict=True):
        hit = (file.path, rule_id) in flagged
        expected = case.bad and case.rule_id == rule_id
        tp += hit and expected
        fn += expected and not hit
        if hit and not expected:
            kind = "bad" if case.bad else "good"
            fp_cases.append(f"{case.rule_id}:{kind}")
    fp = len(fp_cases)
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "fp_cases": fp_cases,
        "precision": tp / (tp + fp) if tp + fp else None,
        "recall": tp / (tp + fn) if tp + fn else None,
    }


def render(record: dict[str, Any]) -> str:
    """Formats an eval record as a table.

    Args:
        record: Output of run().

    Returns:
        The text.
    """
    head = ("model", "prompt_hash", "cases", "seconds", "usage")
    out = [" ".join(f"{k}={record[k]}" for k in head)]
    out.append("rule".ljust(37) + " prec   rec tp fp fn")
    for rule_id, score in record["rules"].items():
        cells = [_pct(score[k]) for k in ("precision", "recall")]
        cells += [f"{score[k]:>2}" for k in ("tp", "fp", "fn")]
        cells += score["fp_cases"]
        out.append(f"{rule_id:36} " + " ".join(cells))
    return "\n".join(out)


def _pct(value: float | None) -> str:
    return "  n/a" if value is None else f"{value:5.2f}"


def _all_lines(code: str) -> frozenset[int]:
    return frozenset(range(1, len(code.splitlines()) + 1))


def _hash(file: pathlib.Path) -> str:
    return hashlib.sha256(file.read_bytes()).hexdigest()[:12]
