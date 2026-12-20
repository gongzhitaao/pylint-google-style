"""Renders findings for a terminal."""

from __future__ import annotations

from collections.abc import Sequence

from gpyguide_review import types


def render(findings: Sequence[types.Finding]) -> str:
    """Formats findings as path:line lines with indented details.

    Args:
        findings: The findings.

    Returns:
        The text, ending in a summary line.
    """
    out = []
    for f in findings:
        out.append(f"{f.path}:{f.line}: [{f.rule_id}] {f.message}")
        if f.suggestion:
            out.append(f"    suggestion: {f.suggestion}")
        if f.url:
            out.append(f"    see: {f.url}")
    out.append(f"{len(findings)} finding(s)")
    return "\n".join(out)
