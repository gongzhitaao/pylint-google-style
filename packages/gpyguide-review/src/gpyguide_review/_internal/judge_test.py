"""Tests for the LLM judge, with a fake completion."""

import json
import types

import litellm
import pytest

import gpyguide_review
from gpyguide_review import conftest
from gpyguide_review._internal import diff
from gpyguide_review._internal import judge

_SOURCE = "def f():\n    pass\n"
_FILE = diff.FileDiff("a.py", "@@ -0,0 +1,2 @@\n+x\n+y\n", frozenset({1, 2}))


def _soft():
    return [r for r in gpyguide_review.load_rules() if r.kind == "soft"]


def test_prefix_renders_soft_rules_and_lists_mechanical_ids():
    rules = gpyguide_review.load_rules()
    cached = judge.prefix(rules)
    assert "## PYG-3.8.3-why" in cached.system
    assert "## PYG-2.4-bare-except" not in cached.system
    assert "- PYG-2.4-bare-except: " in cached.system
    assert "- PYG-3.8.3-args-section: " in cached.system
    soft, checked = cached.system.split(judge.MECHANICAL)
    assert "PYG-2.4-bare-except" not in soft
    assert "Bad:" not in checked
    assert cached == judge.prefix(list(reversed(rules)))
    item = cached.tool["function"]["parameters"]["properties"]["findings"]
    assert item["items"]["properties"]["rule_id"]["enum"] == sorted(
        r.id for r in _soft()
    )
    assert "enum" not in str(judge.TOOL)


def test_user_prompt_has_ranges_file_and_diff():
    text = judge.user_prompt(_FILE, _SOURCE, ["R1", "R2"])
    assert "Check only these rules: R1, R2" in text
    assert "Changed lines: 1-2" in text
    assert "    1  def f():" in text
    assert "<diff>" in text
    whole = diff.FileDiff("a.py", _SOURCE, frozenset({1, 2, 5}))
    text = judge.user_prompt(whole, _SOURCE, ["R1"])
    assert "Changed lines: 1-2, 5" in text
    assert "<diff>" not in text


_PREFIX = judge.Prefix("SYS", judge.TOOL)


def _judge(completion):
    llm = gpyguide_review.LLM(model="m", completion=completion)
    return judge.judge(llm, _PREFIX, _FILE, _SOURCE, _soft())


def test_judge_calls_with_cache_and_forced_tool(fake_llm):
    answer = [
        conftest.finding("PYG-3.8.3-why", 1),
        conftest.finding("PYG-2.4-bare-except", 2),
        conftest.finding("PYG-3.8.3-args-section", 2),
        conftest.finding("PYG-9.9-unknown", 2),
    ]
    llm = fake_llm(lambda _: answer)
    rules = gpyguide_review.load_rules()
    cached = judge.prefix(rules)
    found, usage = judge.judge(llm, cached, _FILE, _SOURCE, rules)
    assert [(f.rule_id, f.line, f.path) for f in found] == [
        ("PYG-3.8.3-why", 1, "a.py")
    ]
    assert usage["cache_read_input_tokens"] == 50
    (call,) = llm.completion.calls
    assert call["model"] == "m"
    system = call["messages"][0]
    assert system["role"] == "system"
    assert system["content"][0] == {
        "type": "text",
        "text": cached.system,
        "cache_control": {"type": "ephemeral"},
    }
    assert call["tools"] == [cached.tool]
    assert call["tool_choice"] == {
        "type": "function",
        "function": {"name": "report_findings"},
    }


@pytest.mark.parametrize("reason", ["length", "content_filter"])
def test_judge_raises_on_bad_finish(reason):
    with pytest.raises(judge.JudgeError, match=reason):
        _judge(lambda **_: conftest.response("{}", reason))


def test_judge_raises_without_tool_call():
    response = conftest.response("{}", "stop")
    response.choices[0].message.tool_calls = None
    with pytest.raises(judge.JudgeError, match="no tool call"):
        _judge(lambda **_: response)
    with pytest.raises(judge.JudgeError, match="no tool call"):
        _judge(lambda **_: conftest.response("{}", name="other"))


def test_judge_raises_on_bad_json():
    with pytest.raises(judge.JudgeError, match="bad tool arguments"):
        _judge(lambda **_: conftest.response("{not json"))


def test_judge_wraps_api_errors():
    def fail(**_):
        raise litellm.exceptions.APIConnectionError(
            "feature not allowed", llm_provider="p", model="m"
        )

    with pytest.raises(judge.JudgeError, match="API error"):
        _judge(fail)


@pytest.mark.parametrize("answer", ["text", {"x": []}, {"findings": [1]}])
def test_parse_rejects_bad_output(answer):
    with pytest.raises(judge.JudgeError, match="bad model output"):
        judge.parse(answer, "a.py", _soft())


def test_usage_tolerates_missing_fields():
    response = conftest.response('{"findings": []}')
    response.usage = types.SimpleNamespace(prompt_tokens=5)
    _, usage = _judge(lambda **_: response)
    assert (usage["prompt_tokens"], usage["cache_read_input_tokens"]) == (5, 0)


def test_confirm_keeps_only_confirmed_lines():
    calls = []

    def completion(**kwargs):
        calls.append(kwargs)
        verdicts = [
            {"line": 2, "violates": False, "reason": "inside an f-string"},
            {"line": 3, "violates": True, "reason": "mixed quotes"},
        ]
        return conftest.response(
            json.dumps({"verdicts": verdicts}), name="confirm_findings"
        )

    (rule,) = [
        r
        for r in gpyguide_review.load_rules()
        if r.id == "PYG-3.10-quote-consistency"
    ]
    findings = [
        gpyguide_review.Finding(rule.id, "a.py", line, "W1405")
        for line in (2, 3)
    ]
    llm = gpyguide_review.LLM(model="m", completion=completion)
    kept, usage = judge.confirm(llm, rule, "a\nb\nc\n", findings)
    assert [f.line for f in kept] == [3]
    assert usage["prompt_tokens"] == 100
    call = calls[-1]
    assert len(calls) == 1
    assert call["tool_choice"]["function"]["name"] == "confirm_findings"
    assert rule.statement in call["messages"][0]["content"][0]["text"]
    assert "- line 2: W1405" in call["messages"][1]["content"]
