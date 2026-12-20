"""Tests for the command line."""

import json

from gpyguide_review import cli


def test_no_key_runs_mechanical_only(repo, monkeypatch, capsys):
    monkeypatch.chdir(repo)
    (repo / "a.py").write_text(
        '"""A."""\n\nX = 1\n\n\ndef f(x=[]):\n    pass\n'
    )
    assert cli.main(["--base", "main", "--format", "json"], env={}) == 0
    out, err = capsys.readouterr()
    assert "LLM layer skipped" in err
    ids = {f["rule_id"] for f in json.loads(out)}
    assert ids == {"PYG-2.12-mutable-default", "PYG-3.8.3-docstring-required"}
    assert cli.main(["--base", "main", "--strict"], env={}) == 1


def test_config_and_overlay(repo, monkeypatch, capsys):
    monkeypatch.chdir(repo)
    (repo / ".gpyguide").mkdir()
    (repo / ".gpyguide" / "config.toml").write_text(
        'disable = ["PYG-3.8.3-docstring-required"]\n'
    )
    (repo / "a.py").write_text('"""A."""\n\nX = 1\n\n\ndef f():\n    pass\n')
    assert cli.main(["--base", "main", "--strict"], env={}) == 0
    assert "0 finding(s)" in capsys.readouterr().out


def test_errors_exit_2(repo, monkeypatch, capsys):
    monkeypatch.chdir(repo)
    assert cli.main(["--base", "nope"], env={}) == 2
    assert "no merge base" in capsys.readouterr().err


def test_eval_without_key(capsys):
    assert cli.main(["eval", "--no-llm"], env={}) == 0
    assert "PYG-2.4-bare-except" in capsys.readouterr().out
