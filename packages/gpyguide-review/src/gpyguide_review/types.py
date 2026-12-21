"""Public types and constants of gpyguide_review.

Kept apart from __init__ so that _internal modules can import them without
importing the package's re-exports.
"""

import dataclasses
import pathlib
from collections.abc import Callable
from typing import Any

DEFAULT_MODEL = "anthropic/claude-sonnet-5-5"


@dataclasses.dataclass(frozen=True)
class LLM:
    """The model that judges the soft rules, reached through LiteLLM.

    Attributes:
        model: A LiteLLM model string, e.g. anthropic/claude-sonnet-5-5,
            vertex_ai/claude-opus-5-5 or litellm_proxy/<model>.
        api_base: Endpoint override; None lets LiteLLM pick.
        api_key: Key override; None lets LiteLLM read the provider's
            usual environment variables.
        completion: Stands in for litellm.completion, e.g. in tests.
    """

    model: str = DEFAULT_MODEL
    api_base: str | None = None
    api_key: str | None = dataclasses.field(default=None, repr=False)
    completion: Callable[..., Any] | None = None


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
    kind: str = "mechanical"  # of the rule: mechanical (pylint) or soft (LLM)
