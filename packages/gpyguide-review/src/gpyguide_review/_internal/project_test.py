"""Tests for reading a project's own settings."""

import pytest

from gpyguide_review._internal import project


def test_defaults_to_google(tmp_path):
    assert project.line_length(tmp_path) == 80


@pytest.mark.parametrize(
    ("name", "text"),
    [
        ("pyproject.toml", "[tool.pylint.format]\nmax-line-length = 88\n"),
        ("pyproject.toml", "[tool.pylint.FORMAT]\nmax-line-length = 88\n"),
        (".pylintrc", "[FORMAT]\nmax-line-length=88\n"),
        ("pylintrc", "[format]\nmax-line-length = 88\n"),
        ("setup.cfg", "[pylint.format]\nmax-line-length = 88\n"),
        ("ruff.toml", "line-length = 88\n"),
        (".ruff.toml", "line-length = 88\n"),
        ("pyproject.toml", "[tool.ruff]\nline-length = 88\n"),
        ("pyproject.toml", "[tool.black]\nline-length = 88\n"),
    ],
)
def test_reads_each_source(tmp_path, name, text):
    (tmp_path / name).write_text(text)
    assert project.line_length(tmp_path) == 88


def test_pylint_wins_over_ruff(tmp_path):
    (tmp_path / "pyproject.toml").write_text("[tool.ruff]\nline-length = 100\n")
    (tmp_path / ".pylintrc").write_text("[FORMAT]\nmax-line-length=88\n")
    assert project.line_length(tmp_path) == 88


def test_ignores_broken_files(tmp_path):
    (tmp_path / "pyproject.toml").write_text("[tool.ruff\n")
    (tmp_path / ".pylintrc").write_text("not an ini file\n")
    assert project.line_length(tmp_path) == 80


@pytest.mark.parametrize(
    ("text", "version"),
    [
        ('[project]\nrequires-python = ">=3.11"\n', "3.11"),
        ('[project]\nrequires-python = ">= 3.12, <4"\n', "3.12"),
        ('[tool.pylint.main]\npy-version = "3.13"\n', "3.13"),
        ("[project]\n", None),
    ],
)
def test_min_python(tmp_path, text, version):
    (tmp_path / "pyproject.toml").write_text(text)
    assert project.min_python(tmp_path) == version
