"""Reviews Python changes against the Google Python Style Guide.

Mechanical rules are decided by pylint and pylint-google-style; soft rules
are judged by an LLM.  Every finding cites a rule id from the catalog.
"""

import dataclasses
import pathlib
from collections.abc import Sequence

import anthropic

from gpyguide_review._internal import pipeline, rules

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


def review(  # noqa: PLR0913
    base: str | None = None,
    *,
    staged: bool = False,
    files: Sequence[str] = (),
    rules_dir: str | pathlib.Path | None = None,
    disabled: Sequence[str] = (),
    client: anthropic.Anthropic | None = None,
    model: str = DEFAULT_MODEL,
    min_confidence: float = 0.7,
    max_findings: int = 20,
    repo: str | pathlib.Path = ".",
) -> list[Finding]:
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
    return pipeline.review(
        pipeline.Options(
            base=base,
            staged=staged,
            files=tuple(files),
            rules=tuple(load_rules(rules_dir, disabled)),
            client=client,
            model=model,
            min_confidence=min_confidence,
            max_findings=max_findings,
            repo=pathlib.Path(repo),
        )
    )
