"""Asks an LLM which soft rules a changed file violates."""

from __future__ import annotations

import collections
import hashlib
import itertools
import json
from collections.abc import Sequence
from typing import Any

from gpyguide_review import types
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

# A forced tool call, not structured outputs (Anthropic output_config):
# some backends (e.g. Vertex AI under an org policy) reject the latter.
TOOL = {
    "type": "function",
    "function": {
        "name": "report_findings",
        "description": "Reports the rule violations found in the file.",
        "parameters": SCHEMA,
    },
}
_TOOL_NAME = TOOL["function"]["name"]

PROMPT_HASH = hashlib.sha256(
    (INSTRUCTIONS + json.dumps(TOOL, sort_keys=True)).encode()
).hexdigest()[:12]


def litellm() -> Any:
    """Imports and returns LiteLLM, with its stdout help banner off."""
    # Deferred: importing litellm takes seconds; runs without the LLM skip it.
    # pylint: disable-next=import-outside-toplevel
    import litellm as module  # noqa: PLC0415

    # LiteLLM prints a help banner to stdout on errors; stdout may be JSON.
    module.suppress_debug_info = True
    return module


class JudgeError(Exception):
    """The model returned no usable answer."""


def system_prompt(rules: Sequence[types.Rule]) -> str:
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


def judge(
    llm: types.LLM,
    system: str,
    file: diff.FileDiff,
    source: str,
    rules: Sequence[types.Rule],
) -> tuple[list[types.Finding], collections.Counter]:
    """Makes one LLM call for one file.

    Args:
        llm: The model and its endpoint.
        system: Output of system_prompt(), identical across calls.
        file: The changed file.
        source: Full text of the file.
        rules: The selected soft rules.

    Returns:
        The findings and the token usage.

    Raises:
        JudgeError: The API call failed, or the model ran out of tokens,
            skipped the tool call or broke the schema.
    """
    prompt = user_prompt(file, source, [r.id for r in rules])
    lib = litellm()
    completion = llm.completion or lib.completion
    try:
        response = completion(
            model=llm.model,
            api_base=llm.api_base,
            api_key=llm.api_key,
            max_tokens=16000,
            messages=[
                {
                    "role": "system",
                    "content": [
                        {
                            "type": "text",
                            "text": system,
                            "cache_control": {"type": "ephemeral"},
                        }
                    ],
                },
                {"role": "user", "content": prompt},
            ],
            tools=[TOOL],
            tool_choice={"type": "function", "function": {"name": _TOOL_NAME}},
        )
    except tuple(lib.exceptions.LITELLM_EXCEPTION_TYPES) as e:
        raise JudgeError(f"{file.path}: API error: {e}") from None
    usage = _usage(response)
    choice = response.choices[0]
    if choice.finish_reason in {"length", "content_filter"}:
        raise JudgeError(f"{file.path}: finish_reason {choice.finish_reason}")
    calls = [
        c
        for c in choice.message.tool_calls or ()
        if c.function.name == _TOOL_NAME
    ]
    if not calls:
        raise JudgeError(f"{file.path}: no tool call")
    try:
        answer = json.loads(calls[0].function.arguments)
    except (TypeError, ValueError) as e:
        raise JudgeError(f"{file.path}: bad tool arguments: {e}") from None
    return parse(answer, file.path, rules), usage


def _usage(response: Any) -> collections.Counter:
    """Token counts from a LiteLLM response; cache fields when reported."""
    usage = getattr(response, "usage", None)
    return collections.Counter(
        {
            k: getattr(usage, k, 0) or 0
            for k in (
                "prompt_tokens",
                "completion_tokens",
                "cache_creation_input_tokens",
                "cache_read_input_tokens",
            )
        }
    )


def parse(
    answer: Any, path: str, rules: Sequence[types.Rule]
) -> list[types.Finding]:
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
            types.Finding(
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
