"""Tests for the command line."""

import json
import subprocess
import sys
import urllib.request

import litellm
import pytest

from gpyguide_review import cli
from gpyguide_review import conftest
from gpyguide_review._internal import gitlab_test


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


_MR_ENV = {
    "CI_MERGE_REQUEST_DIFF_BASE_SHA": "main",
    "CI_API_V4_URL": "https://gl/api/v4",
    "CI_PROJECT_ID": "g/p",
    "CI_MERGE_REQUEST_IID": "3",
    "GPYGUIDE_GITLAB_TOKEN": "tok",
}


@pytest.fixture
def mr_repo(repo, monkeypatch):
    """A feature branch with two findings and the CI variables of an MR."""
    monkeypatch.chdir(repo)
    for name in (*_MR_ENV, "CI_MERGE_REQUEST_TARGET_BRANCH_SHA"):
        monkeypatch.delenv(name, raising=False)
    (repo / "a.py").write_text(
        '"""A."""\n\nX = 1\n\n\n'
        "def run(items: list[int] = []) -> int:\n    return len(items)\n"
    )
    return repo


@pytest.mark.usefixtures("mr_repo")
def test_mr_base_from_ci(monkeypatch, capsys):
    assert cli.main(["--mr", "--no-llm"]) == 2
    assert "CI_MERGE_REQUEST_DIFF_BASE_SHA" in capsys.readouterr().err
    monkeypatch.setenv("CI_MERGE_REQUEST_TARGET_BRANCH_SHA", "main")
    assert cli.main(["--mr", "--no-llm"]) == 0
    assert "2 finding(s)" in capsys.readouterr().out
    monkeypatch.setenv("CI_MERGE_REQUEST_DIFF_BASE_SHA", "nope")
    assert cli.main(["--mr", "--no-llm"]) == 2
    assert cli.main(["--mr", "--no-llm", "--base", "main", "--strict"]) == 1


@pytest.mark.usefixtures("mr_repo")
def test_format_gitlab_is_a_dry_run(monkeypatch, capsys):
    monkeypatch.setenv("CI_MERGE_REQUEST_DIFF_BASE_SHA", "main")
    monkeypatch.setattr(urllib.request, "urlopen", None)
    assert cli.main(["--mr", "--no-llm", "--format", "gitlab"]) == 0
    items = json.loads(capsys.readouterr().out)
    assert {i["position"]["new_line"] for i in items} == {6}
    assert all("<!-- gpyguide:fp=" in i["body"] for i in items)


@pytest.mark.usefixtures("mr_repo")
def test_post_needs_mr_and_token(capsys):
    assert cli.main(["--no-llm", "--base", "main", "--post"]) == 2
    err = capsys.readouterr().err
    assert "--gitlab-url, --project, --mr-iid, $GPYGUIDE_GITLAB_TOKEN" in err


@pytest.mark.usefixtures("mr_repo")
def test_post_from_ci_env(monkeypatch, capsys):
    for name, value in _MR_ENV.items():
        monkeypatch.setenv(name, value)
    fake = gitlab_test.FakeGitLab({"a.py": {6}})
    monkeypatch.setattr(urllib.request, "urlopen", fake)
    assert cli.main(["--mr", "--no-llm", "--post"]) == 0
    assert "posted=2" in capsys.readouterr().err
    argv = ["--mr", "--no-llm", "--post", "--project", "other"]
    assert cli.main(argv) == 0
    assert "posted=0, kept=2" in capsys.readouterr().err
    assert fake.requests[-1][1].startswith("/projects/other/")
