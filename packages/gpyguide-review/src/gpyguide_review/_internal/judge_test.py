"""Tests for the LLM judge, with a fake completion."""

import types

import litellm
import pytest

import gpyguide_review
from gpyguide_review import conftest
from gpyguide_review._internal import diff, judge

_SOURCE = "def f():\n    pass\n"
_FILE = diff.FileDiff("a.py", "@@ -0,0 +1,2 @@\n+x\n+y\n", frozenset({1, 2}))


def _soft():
    return [r for r in gpyguide_review.load_rules() if r.kind == "soft"]


def test_system_prompt_lists_soft_rules_only():
    text = judge.system_prompt(gpyguide_review.load_rules())
    assert "## PYG-3.8.3-why" in text
    assert "PYG-2.4-bare-except" not in text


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


def _judge(completion):
    llm = gpyguide_review.LLM(model="m", completion=completion)
    return judge.judge(llm, "SYS", _FILE, _SOURCE, _soft())


def test_judge_calls_with_cache_and_forced_tool(fake_llm):
    llm = fake_llm(
        lambda _: [
            conftest.finding("PYG-3.8.3-why", 1),
            conftest.finding("PYG-2.4-bare-except", 2),
        ]
    )
    found, usage = judge.judge(llm, "SYS", _FILE, _SOURCE, _soft())
    assert [(f.rule_id, f.line, f.path) for f in found] == [
        ("PYG-3.8.3-why", 1, "a.py")
    ]
    assert usage["cache_read_input_tokens"] == 50
    (call,) = llm.completion.calls
    assert call["model"] == "m"
    system = call["messages"][0]
    assert system["role"] == "system"
    assert system["content"][0]["cache_control"] == {"type": "ephemeral"}
    assert call["tools"][0]["function"]["parameters"] == judge.SCHEMA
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
