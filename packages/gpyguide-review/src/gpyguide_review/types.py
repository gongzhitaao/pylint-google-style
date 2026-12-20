"""Public types and constants of gpyguide_review.

Kept apart from __init__ so that _internal modules can import them without
importing the package's re-exports.
"""

import dataclasses
import pathlib

DEFAULT_MODEL = "claude-sonnet-5-5"


@dataclasses.dataclass(frozen=True)
class Rule:
    """One rule of the catalog, parsed from a markdown file."""

    id: str
    source: str
    kind: str
    check: tuple[str, ...]
    nodes: tuple[str, ...]
    paths: tuple[str, ...]
    severity: str
    status: str
    statement: str
    question: str
    bad: str
    good: str
    file: pathlib.Path


@dataclasses.dataclass(frozen=True)
class Finding:
    """One violation of a rule on a changed line."""

    rule_id: str
    path: str
    line: int
    message: str
    evidence: str = ""
    suggestion: str = ""
    confidence: float = 1.0
    url: str = ""
