"""Renders findings as GitLab merge request discussions and a summary note.

Each discussion carries a hidden fingerprint so that a re-run can tell which
findings it already posted.  Positions here hold the path and line only; the
diff SHAs are added at post time from the MR's latest diff version.
"""

from __future__ import annotations

import collections
import hashlib
import json
import pathlib
import re
from collections.abc import Sequence
from typing import Any

from gpyguide_review import types

SUMMARY_MARKER = "<!-- gpyguide:summary -->"
_FP_RE = re.compile(r"<!-- gpyguide:fp=([0-9a-f]+) -->")


def fingerprint(rule_id: str, path: str, line_text: str) -> str:
    """Identifies a finding independently of its line number.

    Args:
        rule_id: The finding's rule id.
        path: The file path, relative to the repo root.
        line_text: The text of the finding's line; whitespace is
            normalized, so reindenting the line keeps the fingerprint.

    Returns:
        A 16-digit hex digest.
    """
    text = " ".join(line_text.split())
    key = "\0".join((rule_id, path, text)).encode()
    return hashlib.sha256(key).hexdigest()[:16]


def parse_fingerprint(body: str) -> str | None:
    """Returns the fingerprint marker of a note body, or None."""
    match = _FP_RE.search(body)
    return match.group(1) if match else None


def discussions(
    findings: Sequence[types.Finding], root: pathlib.Path
) -> list[dict[str, Any]]:
    """Builds one discussion payload per distinct fingerprint.

    Args:
        findings: The findings, with paths relative to root.
        root: Directory the finding paths are relative to.

    Returns:
        Dicts with fingerprint, body and a position without SHAs.
    """
    lines: dict[str, list[str]] = {}
    out: dict[str, dict[str, Any]] = {}
    for f in findings:
        if f.path not in lines:
            text = (root / f.path).read_text(encoding="utf-8")
            lines[f.path] = text.splitlines()
        source = lines[f.path]
        line_text = source[f.line - 1] if 0 < f.line <= len(source) else ""
        fp = fingerprint(f.rule_id, f.path, line_text)
        out.setdefault(
            fp,
            {
                "fingerprint": fp,
                "finding": f,
                "body": _body(f, fp),
                "position": {
                    "position_type": "text",
                    "old_path": f.path,
                    "new_path": f.path,
                    "new_line": f.line,
                },
            },
        )
    return list(out.values())


def render(findings: Sequence[types.Finding], root: pathlib.Path) -> str:
    """Formats the discussion payloads as JSON, for a dry run.

    Args:
        findings: The findings, with paths relative to root.
        root: Directory the finding paths are relative to.

    Returns:
        The JSON text.
    """
    items = [
        {k: v for k, v in d.items() if k != "finding"}
        for d in discussions(findings, root)
    ]
    return json.dumps(items, indent=2)


def summary(
    findings: Sequence[types.Finding],
    unplaced: Sequence[types.Finding],
    model: str | None,
    head_sha: str,
    *,
    capped: Sequence[types.Finding] = (),
) -> str:
    """Formats the one summary note of an MR.

    Args:
        findings: All findings of the run.
        unplaced: Findings GitLab would not place on a diff line.
        model: The LLM that judged the soft rules; None if none did.
        head_sha: The commit the review ran on.
        capped: Findings not posted as line comments because of the cap.

    Returns:
        The note body, starting with the summary marker.
    """
    out = [
        SUMMARY_MARKER,
        f"**gpyguide-review**: {len(findings)} finding(s) on "
        f"`{head_sha[:8]}` (advisory, never blocks).",
    ]
    if findings:
        out += ["", "| Rule | Findings |", "|---|---|"]
        urls = {f.rule_id: f.url for f in findings}
        counts = collections.Counter(f.rule_id for f in findings)
        for rule_id, count in sorted(counts.items()):
            name = f"[{rule_id}]({urls[rule_id]})" if urls[rule_id] else rule_id
            out.append(f"| {name} | {count} |")
    if unplaced:
        out += ["", "Not on a diff line:", ""]
        out += [
            f"- `{f.path}:{f.line}` **[{f.rule_id}]** {f.message}"
            for f in unplaced
        ]
    if capped:
        out += ["", "Not posted (comment cap reached):", ""]
        out += [
            f"- `{f.path}:{f.line}` **[{f.rule_id}]** {f.message}"
            for f in capped
        ]
    out += ["", f"Model: `{model}`" if model else "Model: none (pylint only)"]
    return "\n".join(out)


def _body(finding: types.Finding, fp: str) -> str:
    out = [f"**[{finding.rule_id}]** {finding.message}"]
    if finding.suggestion:
        out += ["", f"Suggestion: {finding.suggestion}"]
    if finding.url:
        out += ["", f"See: [{finding.rule_id}]({finding.url})"]
    out += ["", f"<!-- gpyguide:fp={fp} -->"]
    return "\n".join(out)
