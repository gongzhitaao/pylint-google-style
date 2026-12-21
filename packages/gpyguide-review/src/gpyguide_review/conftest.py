"""Shared fixtures: a fake LLM and a throwaway git repo."""

from __future__ import annotations

import json
import pathlib
import subprocess
import types

import pytest

import gpyguide_review


class FakeCompletion:
    """Stands in for litellm.completion; answers with a callback."""

    def __init__(self, answer):
        self.answer = answer
        self.calls = []

    def __call__(self, **kwargs):
        """Records the request and returns a canned response."""
        self.calls.append(kwargs)
        findings = self.answer(kwargs["messages"][-1]["content"])
        return response(json.dumps({"findings": findings}))


def response(arguments, finish_reason="tool_calls", name="report_findings"):
    """Returns a LiteLLM-shaped response with one tool call."""
    call = types.SimpleNamespace(
        function=types.SimpleNamespace(name=name, arguments=arguments)
    )
    return types.SimpleNamespace(
        choices=[
            types.SimpleNamespace(
                finish_reason=finish_reason,
                message=types.SimpleNamespace(tool_calls=[call]),
            )
        ],
        usage=types.SimpleNamespace(
            prompt_tokens=100,
            completion_tokens=10,
            cache_creation_input_tokens=0,
            cache_read_input_tokens=50,
        ),
    )


def finding(rule_id, line, confidence=0.9):
    """Returns one finding as the model would emit it."""
    return {
        "rule_id": rule_id,
        "line": line,
        "evidence": "code",
        "message": "msg",
        "suggestion": "fix",
        "confidence": confidence,
    }


@pytest.fixture
def fake_llm():
    """Returns a factory: fake_llm(answer) -> LLM with a fake completion."""

    def make(answer):
        return gpyguide_review.LLM(model="m", completion=FakeCompletion(answer))

    return make


def git(cwd: pathlib.Path, *args: str) -> str:
    """Runs git in cwd."""
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
    ).stdout


@pytest.fixture
def repo(tmp_path: pathlib.Path) -> pathlib.Path:
    """Returns a git repo whose main branch has one committed file."""
    git(tmp_path, "init", "-q", "-b", "main")
    (tmp_path / "a.py").write_text('"""A."""\n\nX = 1\n')
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "init")
    git(tmp_path, "switch", "-q", "-c", "feature")
    return tmp_path
