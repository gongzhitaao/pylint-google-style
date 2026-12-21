"""Tests for the command line."""

import json
import subprocess
import sys

import litellm
import pytest

from gpyguide_review import cli
from gpyguide_review import conftest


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
        '"""A."""\n\nX = 1\n\n\n'
        "def run(items: list[int] = []) -> int:\n    return len(items)\n"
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
    (repo / "a.py").write_text(
        '"""A."""\n\nX = 1\n\n\ndef run() -> None:\n    pass\n'
    )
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


def test_no_llm_runs_never_import_litellm(repo):
    """Importing litellm takes seconds; only the LLM layer may pay for it."""
    (repo / "a.py").write_text('"""A."""\n')
    code = (
        "import sys\n"
        "import gpyguide_review\n"
        "from gpyguide_review import cli\n"
        "assert 'litellm' not in sys.modules\n"
        "cli.main(['--no-llm', '--files', 'a.py'])\n"
        "cli.main(['eval', '--no-llm'])\n"
        "assert 'litellm' not in sys.modules, 'litellm imported'\n"
    )
    subprocess.run([sys.executable, "-c", code], cwd=repo, check=True)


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
