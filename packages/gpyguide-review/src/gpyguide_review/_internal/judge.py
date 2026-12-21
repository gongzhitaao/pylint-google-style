"""Asks an LLM which soft rules a changed file violates."""

from __future__ import annotations

import collections
import copy
import dataclasses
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

MECHANICAL = """
# Checked by linters: do not report

Linters already check the rules below.  Do not report their violations,
and never report such an issue under one of the rules above.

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
# prefix() restricts rule_id to the soft rule ids.
TOOL = {
    "type": "function",
    "function": {
        "name": "report_findings",
        "description": "Reports the rule violations found in the file.",
        "parameters": SCHEMA,
    },
}

PROMPT_HASH = hashlib.sha256(
    (INSTRUCTIONS + MECHANICAL + json.dumps(TOOL, sort_keys=True)).encode()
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


@dataclasses.dataclass(frozen=True)
class Prefix:
    """The cached part of every call: system prompt and tool."""

    system: str
    tool: dict[str, Any]


def prefix(rules: Sequence[types.Rule]) -> Prefix:
    """Renders the instructions and every live rule, a stable prefix.

    Soft rules are rendered in full; mechanical ones by id and statement,
    so that the model does not file their violations under a soft rule.

    Args:
        rules: All rules; retired ones are skipped.

    Returns:
        The system prompt and the tool, whose rule_id allows only the
        soft rule ids.
    """
    live = sorted(
        (r for r in rules if r.status != "retired"), key=lambda r: r.id
    )
    soft = [r for r in live if r.kind == "soft"]
    blocks = [
        f"## {r.id}\nStatement: {r.statement}\nQuestion: {r.question}\n"
        f"Bad:\n{r.bad}\nGood:\n{r.good}\n"
        for r in soft
    ]
    checked = [
        f"- {r.id}: {r.statement}\n" for r in live if r.kind == "mechanical"
    ]
    tool = copy.deepcopy(TOOL)
    item = tool["function"]["parameters"]["properties"]["findings"]["items"]
    item["properties"]["rule_id"]["enum"] = [r.id for r in soft]
    return Prefix(
        INSTRUCTIONS + "\n".join(blocks) + MECHANICAL + "".join(checked),
        tool,
    )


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
    cached: Prefix,
    file: diff.FileDiff,
    source: str,
    rules: Sequence[types.Rule],
) -> tuple[list[types.Finding], collections.Counter]:
    """Makes one LLM call for one file.

    Args:
        llm: The model and its endpoint.
        cached: Output of prefix(), identical across calls.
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
    answer, usage = _call(llm, cached.system, prompt, cached.tool, file.path)
    return parse(answer, file.path, rules), usage


CONFIRM_INSTRUCTIONS = """\
pylint reported the lines below under a Google Python Style Guide rule, but
its check is known to misfire there.  For each line decide whether the code
truly violates the rule as stated, exceptions included, for the Python
versions the project supports.  Answer by calling
the confirm_findings tool with one verdict per line; violates is true only
for a clear violation.

"""

CONFIRM_TOOL = {
    "type": "function",
    "function": {
        "name": "confirm_findings",
        "description": "Says which reported lines truly violate the rule.",
        "parameters": {
            "type": "object",
            "properties": {
                "verdicts": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "line": {"type": "integer"},
                            "violates": {"type": "boolean"},
                            "reason": {"type": "string"},
                        },
                        "required": ["line", "violates", "reason"],
                        "additionalProperties": False,
                    },
                }
            },
            "required": ["verdicts"],
            "additionalProperties": False,
        },
    },
}


def confirm(
    llm: types.LLM,
    rule: types.Rule,
    source: str,
    findings: Sequence[types.Finding],
    python: str | None = None,
) -> tuple[list[types.Finding], collections.Counter]:
    """Asks the LLM which suspect mechanical findings of one file are real.

    Args:
        llm: The model and its endpoint.
        rule: The rule the findings cite.
        source: Full text of their file.
        findings: Suspect findings of one rule in one file.
        python: The oldest Python the project supports, if known; what is
            legal syntax, and so what "needed" means, depends on it.

    Returns:
        The confirmed findings and the token usage.

    Raises:
        JudgeError: As judge() does.
    """
    path = findings[0].path
    numbered = "\n".join(
        f"{i:>5}  {line}" for i, line in enumerate(source.splitlines(), 1)
    )
    system = (
        f"{CONFIRM_INSTRUCTIONS}## {rule.id}\nStatement: {rule.statement}\n"
        f"Bad:\n{rule.bad}\nGood:\n{rule.good}\n"
    )
    reported = "\n".join(f"- line {f.line}: {f.message}" for f in findings)
    version = f"Python {python} or later" if python else "unknown"
    prompt = (
        f"File: {path}\nThe project supports: {version}\n\n"
        f"Reported:\n{reported}\n\n<file>\n{numbered}\n</file>"
    )
    answer, usage = _call(llm, system, prompt, CONFIRM_TOOL, path)
    try:
        real = {int(v["line"]) for v in answer["verdicts"] if v["violates"]}
    except (ValueError, KeyError, TypeError) as e:
        raise JudgeError(f"{path}: bad model output: {e}") from None
    return [f for f in findings if f.line in real], usage


def _call(
    llm: types.LLM,
    system: str,
    prompt: str,
    tool: dict[str, Any],
    path: str,
) -> tuple[Any, collections.Counter]:
    """Makes one forced tool call; returns its decoded input and usage."""
    name = tool["function"]["name"]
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
            tools=[tool],
            tool_choice={"type": "function", "function": {"name": name}},
        )
    except tuple(lib.exceptions.LITELLM_EXCEPTION_TYPES) as e:
        raise JudgeError(f"{path}: API error: {e}") from None
    usage = _usage(response)
    choice = response.choices[0]
    if choice.finish_reason in {"length", "content_filter"}:
        raise JudgeError(f"{path}: finish_reason {choice.finish_reason}")
    calls = [
        c for c in choice.message.tool_calls or () if c.function.name == name
    ]
    if not calls:
        raise JudgeError(f"{path}: no tool call")
    try:
        return json.loads(calls[0].function.arguments), usage
    except (TypeError, ValueError) as e:
        raise JudgeError(f"{path}: bad tool arguments: {e}") from None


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

    Mechanical and unknown rule ids are dropped too, whatever the schema
    allowed.

    Args:
        answer: The report_findings tool input, decoded JSON.
        path: File path for the findings.
        rules: The selected rules.

    Returns:
        The findings.

    Raises:
        JudgeError: The answer does not match the schema.
    """
    by_id = {r.id: r for r in rules if r.kind == "soft"}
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
                kind="soft",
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
