"""Tests for the command line."""

import json

import litellm
import pytest

from gpyguide_review import cli, conftest


@pytest.fixture(autouse=True)
def _no_credentials(monkeypatch):
    """Keeps a developer's or CI's keys from reaching a real model."""
    for name in (
        "GPYGUIDE_MODEL",
        "ANTHROPIC_API_KEY",
        "ANTHROPIC_AUTH_TOKEN",
        "LITELLM_PROXY_API_BASE",
    ):
        monkeypatch.delenv(name, raising=False)


def test_no_key_runs_mechanical_only(repo, monkeypatch, capsys):
    monkeypatch.chdir(repo)
    (repo / "a.py").write_text(
        '"""A."""\n\nX = 1\n\n\ndef f(x=[]):\n    pass\n'
    )
    assert cli.main(["--base", "main", "--format", "json"]) == 0
    out, err = capsys.readouterr()
    assert "ANTHROPIC_API_KEY not set" in err
    assert "LLM layer skipped" in err
    ids = {f["rule_id"] for f in json.loads(out)}
    assert ids == {"PYG-2.12-mutable-default", "PYG-3.8.3-docstring-required"}
    assert cli.main(["--base", "main", "--strict"]) == 1


def test_config_and_overlay(repo, monkeypatch, capsys):
    monkeypatch.chdir(repo)
    (repo / ".gpyguide").mkdir()
    (repo / ".gpyguide" / "config.toml").write_text(
        'disable = ["PYG-3.8.3-docstring-required"]\n'
    )
    (repo / "a.py").write_text('"""A."""\n\nX = 1\n\n\ndef f():\n    pass\n')
    assert cli.main(["--base", "main", "--strict"]) == 0
    assert "0 finding(s)" in capsys.readouterr().out


def test_errors_exit_2(repo, monkeypatch, capsys):
    monkeypatch.chdir(repo)
    assert cli.main(["--base", "nope"]) == 2
    assert "no merge base" in capsys.readouterr().err


def test_eval_without_key(capsys):
    assert cli.main(["eval", "--no-llm"]) == 0
    assert "PYG-2.4-bare-except" in capsys.readouterr().out


def test_proxy_without_base_skips_llm(monkeypatch, capsys):
    monkeypatch.setenv("GPYGUIDE_MODEL", "litellm_proxy/m")
    assert cli.main(["eval", "--rules", "PYG-2.4-bare-except"]) == 0
    assert "LITELLM_PROXY_API_BASE not set" in capsys.readouterr().err


def test_llm_from_flags(monkeypatch, capsys):
    fake = conftest.FakeCompletion(lambda _: [])
    monkeypatch.setattr(litellm, "completion", fake)
    argv = ["eval", "--rules", "PYG-3.8.3-why", "--format", "json"]
    argv += ["--model", "litellm_proxy/m", "--api-base", "http://b"]
    assert cli.main([*argv, "--api-key", "k"]) == 0
    assert json.loads(capsys.readouterr().out)["model"] == "litellm_proxy/m"
    assert {(c["model"], c["api_base"], c["api_key"]) for c in fake.calls} == {
        ("litellm_proxy/m", "http://b", "k")
    }


def test_api_errors_keep_stdout_json(monkeypatch, capsys):
    def fail(**_):
        raise litellm.exceptions.InternalServerError(
            "Connection error.", llm_provider="p", model="m"
        )

    monkeypatch.setattr(litellm, "completion", fail)
    monkeypatch.setattr(litellm, "suppress_debug_info", False)
    argv = ["eval", "--rules", "PYG-3.8.3-why", "--format", "json"]
    assert cli.main([*argv, "--api-key", "k"]) == 0
    assert json.loads(capsys.readouterr().out)["usage"]["judge_errors"] == 2
    assert litellm.suppress_debug_info  # else its banner lands on stdout
