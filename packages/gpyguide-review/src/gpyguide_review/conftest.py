"""Shared fixtures: a fake Anthropic client and a throwaway git repo."""

from __future__ import annotations

import pathlib
import subprocess
import types

import pytest


class FakeMessages:
    """Stands in for client.messages; answers with a callback."""

    def __init__(self, answer):
        self.answer = answer
        self.calls = []

    def create(self, **kwargs):
        """Records the request and returns a canned response."""
        self.calls.append(kwargs)
        findings = self.answer(kwargs["messages"][0]["content"])
        return types.SimpleNamespace(
            stop_reason="tool_use",
            content=[
                types.SimpleNamespace(
                    type="tool_use",
                    name="report_findings",
                    input={"findings": findings},
                )
            ],
            usage=types.SimpleNamespace(
                input_tokens=100,
                output_tokens=10,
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
def fake_client():
    """Returns a factory: fake_client(answer) -> client-like object."""
    return lambda answer: types.SimpleNamespace(messages=FakeMessages(answer))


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
