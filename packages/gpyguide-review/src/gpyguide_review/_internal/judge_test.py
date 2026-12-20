"""Tests for the LLM judge, with a fake client."""

import types

import anthropic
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


def test_judge_calls_with_cache_and_forced_tool(fake_client):
    client = fake_client(
        lambda _: [
            conftest.finding("PYG-3.8.3-why", 1),
            conftest.finding("PYG-2.4-bare-except", 2),
        ]
    )
    found, usage = judge.judge(client, "m", "SYS", _FILE, _SOURCE, _soft())
    assert [(f.rule_id, f.line, f.path) for f in found] == [
        ("PYG-3.8.3-why", 1, "a.py")
    ]
    assert usage["cache_read_input_tokens"] == 50
    (call,) = client.messages.calls
    assert call["system"][0]["cache_control"] == {"type": "ephemeral"}
    assert call["tools"][0]["input_schema"] == judge.SCHEMA
    assert call["tool_choice"] == {"type": "tool", "name": "report_findings"}


def test_judge_raises_on_refusal(fake_client):
    client = fake_client(lambda _: [])
    response = client.messages.create(messages=[{"content": ""}])
    response.stop_reason = "refusal"
    client.messages.create = lambda **_: response
    with pytest.raises(judge.JudgeError, match="refusal"):
        judge.judge(client, "m", "SYS", _FILE, _SOURCE, _soft())


def test_judge_raises_without_tool_call(fake_client):
    client = fake_client(lambda _: [])
    response = client.messages.create(messages=[{"content": ""}])
    response.content = [types.SimpleNamespace(type="text", text="{}")]
    client.messages.create = lambda **_: response
    with pytest.raises(judge.JudgeError, match="no tool call"):
        judge.judge(client, "m", "SYS", _FILE, _SOURCE, _soft())


def test_judge_wraps_api_errors(fake_client):
    client = fake_client(lambda _: [])

    def fail(**_):
        raise anthropic.APIError("feature not allowed", request=None, body=None)

    client.messages.create = fail
    with pytest.raises(judge.JudgeError, match="API error"):
        judge.judge(client, "m", "SYS", _FILE, _SOURCE, _soft())


@pytest.mark.parametrize("answer", ["text", {"x": []}, {"findings": [1]}])
def test_parse_rejects_bad_output(answer):
    with pytest.raises(judge.JudgeError, match="bad model output"):
        judge.parse(answer, "a.py", _soft())


def test_usage_tolerates_missing_fields(fake_client):
    client = fake_client(lambda _: [])
    response = client.messages.create(messages=[{"content": ""}])
    response.usage = types.SimpleNamespace(input_tokens=5, output_tokens=1)
    client.messages.create = lambda **_: response
    _, usage = judge.judge(client, "m", "SYS", _FILE, _SOURCE, _soft())
    assert usage["cache_read_input_tokens"] == 0
