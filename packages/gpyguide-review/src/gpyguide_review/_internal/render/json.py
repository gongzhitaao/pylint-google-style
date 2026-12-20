"""Renders findings as JSON for coding agents."""

from __future__ import annotations

import dataclasses
import json
from collections.abc import Sequence

from gpyguide_review import types


def render(findings: Sequence[types.Finding]) -> str:
    """Formats findings as a JSON list of objects.

    Args:
        findings: The findings.

    Returns:
        The JSON text.
    """
    return json.dumps([dataclasses.asdict(f) for f in findings], indent=2)
