"""Asks an LLM which soft rules a changed file violates."""

from __future__ import annotations

import collections
import hashlib
import itertools
import json
from collections.abc import Sequence
from typing import Any

import anthropic

import gpyguide_review
from gpyguide_review._internal import diff

INSTRUCTIONS = """\
You are a Google Python Style Guide readability reviewer.  You review one
changed Python file against the rules below and report only clear
violations on changed lines.  Precision matters more than recall: when in
doubt, report nothing.  Each finding names exactly one rule id from the
list the user gives, the changed line it is on, the offending code
(evidence), a one-sentence message, a concrete suggestion and your
confidence between 0 and 1.  Answer by calling the report_findings tool,
with an empty list when nothing is clearly wrong.

Rules:
"""

SCHEMA = {
    "type": "object",
    "properties": {
        "findings": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "rule_id": {"type": "string"},
                    "line": {"type": "integer"},
                    "evidence": {"type": "string"},
                    "message": {"type": "string"},
                    "suggestion": {"type": "string"},
                    "confidence": {"type": "number"},
                },
                "required": [
                    "rule_id",
                    "line",
                    "evidence",
                    "message",
                    "suggestion",
                    "confidence",
                ],
                "additionalProperties": False,
            },
        }
    },
    "required": ["findings"],
    "additionalProperties": False,
}

# A forced tool call, not output_config structured outputs: some Anthropic
# backends (e.g. Vertex AI under an org policy) reject the latter.
TOOL = {
    "name": "report_findings",
    "description": "Reports the rule violations found in the file.",
    "input_schema": SCHEMA,
}

PROMPT_HASH = hashlib.sha256(
    (INSTRUCTIONS + json.dumps(TOOL, sort_keys=True)).encode()
).hexdigest()[:12]


class JudgeError(Exception):
    """The model returned no usable answer."""


def system_prompt(rules: Sequence[gpyguide_review.Rule]) -> str:
    """Renders the instructions plus every soft rule, a stable prefix.

    Args:
        rules: All rules; only soft, non-retired ones are rendered.

    Returns:
        The system prompt text.
    """
    blocks = [
        f"## {r.id}\nStatement: {r.statement}\nQuestion: {r.question}\n"
        f"Bad:\n{r.bad}\nGood:\n{r.good}\n"
        for r in sorted(rules, key=lambda r: r.id)
        if r.kind == "soft" and r.status != "retired"
    ]
    return INSTRUCTIONS + "\n".join(blocks)


def user_prompt(
    file: diff.FileDiff, source: str, rule_ids: Sequence[str]
) -> str:
    """Renders the per-file request.

    Args:
        file: The changed file.
        source: Full text of the file.
        rule_ids: Ids of the rules to check.

    Returns:
        The user message text.
    """
    numbered = "\n".join(
        f"{i:>5}  {line}" for i, line in enumerate(source.splitlines(), 1)
    )
    ids = ", ".join(rule_ids)
    parts = [
        f"Check only these rules: {ids}",
        f"File: {file.path}",
        f"Changed lines: {_ranges(file.lines)}",
        f"<file>\n{numbered}\n</file>",
    ]
    if file.hunks != source:
        parts.append(f"<diff>\n{file.hunks}</diff>")
    return "\n\n".join(parts)


def judge(  # noqa: PLR0913, PLR0917
    client: Any,
    model: str,
    system: str,
    file: diff.FileDiff,
    source: str,
    rules: Sequence[gpyguide_review.Rule],
) -> tuple[list[gpyguide_review.Finding], collections.Counter]:
    """Makes one LLM call for one file.

    Args:
        client: An anthropic.Anthropic (or a fake with messages.create).
        model: Model name.
        system: Output of system_prompt(), identical across calls.
        file: The changed file.
        source: Full text of the file.
        rules: The selected soft rules.

    Returns:
        The findings and the token usage.

    Raises:
        JudgeError: The API call failed, or the model refused, ran out of
            tokens or broke the schema.
    """
    prompt = user_prompt(file, source, [r.id for r in rules])
    try:
        response = client.messages.create(
            model=model,
            max_tokens=16000,
            system=[
                {
                    "type": "text",
                    "text": system,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            messages=[
                {"role": "user", "content": prompt},
            ],
            tools=[TOOL],
            tool_choice={"type": "tool", "name": TOOL["name"]},
        )
    except anthropic.APIError as e:
        raise JudgeError(f"{file.path}: API error: {e}") from None
    usage = collections.Counter(
        {
            k: getattr(response.usage, k, 0) or 0
            for k in (
                "input_tokens",
                "output_tokens",
                "cache_creation_input_tokens",
                "cache_read_input_tokens",
            )
        }
    )
    if response.stop_reason != "tool_use":
        raise JudgeError(f"{file.path}: stop_reason {response.stop_reason}")
    answers = [
        b.input
        for b in response.content
        if b.type == "tool_use" and b.name == TOOL["name"]
    ]
    if not answers:
        raise JudgeError(f"{file.path}: no tool call")
    return parse(answers[0], file.path, rules), usage


def parse(
    answer: Any, path: str, rules: Sequence[gpyguide_review.Rule]
) -> list[gpyguide_review.Finding]:
    """Reads the model's tool input, dropping items that cite other rules.

    Args:
        answer: The report_findings tool input, decoded JSON.
        path: File path for the findings.
        rules: The selected rules.

    Returns:
        The findings.

    Raises:
        JudgeError: The answer does not match the schema.
    """
    by_id = {r.id: r for r in rules}
    try:
        items = answer["findings"]
        return [
            gpyguide_review.Finding(
                rule_id=item["rule_id"],
                path=path,
                line=int(item["line"]),
                message=item["message"],
                evidence=item["evidence"],
                suggestion=item["suggestion"],
                confidence=float(item["confidence"]),
                url=by_id[item["rule_id"]].source,
            )
            for item in items
            if item["rule_id"] in by_id
        ]
    except (ValueError, KeyError, TypeError) as e:
        raise JudgeError(f"{path}: bad model output: {e}") from None


def _ranges(lines: frozenset[int]) -> str:
    runs = [
        [n for _, n in group]
        for _, group in itertools.groupby(
            enumerate(sorted(lines)), lambda p: p[1] - p[0]
        )
    ]
    return ", ".join(
        str(r[0]) if len(r) == 1 else f"{r[0]}-{r[-1]}" for r in runs
    )
