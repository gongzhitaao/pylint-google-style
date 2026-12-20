"""Reviews Python changes against the Google Python Style Guide.

Mechanical rules are decided by pylint and pylint-google-style; soft rules
are judged by an LLM.  Every finding cites a rule id from the catalog.
"""

import dataclasses
import pathlib
from collections.abc import Sequence

from gpyguide_review._internal import rules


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


def load_rules(
    rules_dir: str | pathlib.Path | None = None,
    disabled: Sequence[str] = (),
) -> list[Rule]:
    """Loads the Google rules plus an optional project overlay.

    Args:
        rules_dir: Directory of overlay rule files, same schema.
        disabled: Rule ids to drop.

    Returns:
        The rules sorted by id.

    Raises:
        ValueError: A rule file is malformed, an id is duplicated or a
            disabled id is unknown.
    """
    return rules.load(rules_dir, disabled)
