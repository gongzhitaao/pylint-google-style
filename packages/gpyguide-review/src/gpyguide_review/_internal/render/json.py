"""Renders findings as JSON for coding agents."""

from __future__ import annotations

import dataclasses
import json
from collections.abc import Sequence

import gpyguide_review


def render(findings: Sequence[gpyguide_review.Finding]) -> str:
    """Formats findings as a JSON list of objects.

    Args:
        findings: The findings.

    Returns:
        The JSON text.
    """
    return json.dumps([dataclasses.asdict(f) for f in findings], indent=2)
