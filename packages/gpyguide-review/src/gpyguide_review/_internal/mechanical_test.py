"""Tests for running pylint and mapping messages to rule ids."""

import pathlib
import sys

import pytest

import gpyguide_review
from gpyguide_review._internal import mechanical


def test_maps_messages_to_rule_ids(tmp_path):
    (tmp_path / "a.py").write_text(
        '"""A."""\nfrom os.path import join\n\n\n'
        "def build(parts: list[str] = []) -> str:\n    return join(*parts)\n"
    )
    found = mechanical.check(tmp_path, ["a.py"], gpyguide_review.load_rules())
    assert sorted((f.rule_id, f.line) for f in found) == [
        ("PYG-2.12-mutable-default", 5),
        ("PYG-2.2-import-modules", 2),
        ("PYG-3.8.3-docstring-required", 5),
    ]
    assert all(f.url.startswith("https://") for f in found)


def test_skips_without_files_or_mechanical_rules(tmp_path):
    soft = [r for r in gpyguide_review.load_rules() if r.kind == "soft"]
    assert mechanical.check(tmp_path, ["a.py"], soft) == []
    assert mechanical.check(tmp_path, [], gpyguide_review.load_rules()) == []


def test_to_finding_makes_paths_relative(tmp_path):
    (rule,) = [r for r in gpyguide_review.load_rules() if "W0702" in r.check]
    msg = {
        "path": str(tmp_path / "pkg" / "a.py"),
        "line": 3,
        "message": "No exception type(s) specified",
        "symbol": "bare-except",
    }
    finding = mechanical.to_finding(msg, rule, tmp_path)
    assert pathlib.Path(finding.path) == pathlib.Path("pkg/a.py")
    assert finding.message.endswith("(bare-except)")


def test_line_length_comes_from_the_project(tmp_path):
    long_name = "x" * 75
    (tmp_path / "a.py").write_text(f'"""A."""\n\nNAME = "{long_name}"\n')
    rules = gpyguide_review.load_rules()
    found = mechanical.check(tmp_path, ["a.py"], rules)
    assert [f.rule_id for f in found] == ["PYG-3.2-line-length"]
    (tmp_path / "pyproject.toml").write_text("[tool.ruff]\nline-length = 88\n")
    assert mechanical.check(tmp_path, ["a.py"], rules) == []


@pytest.mark.skipif(sys.version_info < (3, 12), reason="PEP 701 tokens")
def test_py_version_comes_from_the_project(tmp_path):
    (tmp_path / "a.py").write_text(
        '"""A."""\n\nNAME = "x"\nKIND = "y"\n'
        "LABEL = f\"{' '.join([NAME, KIND])}\"\n"
    )
    rules = gpyguide_review.load_rules()
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nrequires-python = ">=3.12"\n'
    )
    found = mechanical.check(tmp_path, ["a.py"], rules)
    assert [(f.rule_id, f.line) for f in found] == [
        ("PYG-3.10-quote-consistency", 5)
    ]
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nrequires-python = ">=3.11"\n'
    )
    assert mechanical.check(tmp_path, ["a.py"], rules) == []
