"""Tests for the changelog fragment check."""

import changelog_check
import pytest

_BASE_TOML = """\
[project]
name = "x"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = ["pylint>=3.0.0"]
"""


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("src/pylint_google_style/naming.py", True),
        ("src/pylint_google_style/__init__.py", True),
        ("src/pylint_google_style/naming_test.py", False),
        ("src/pylint_google_style/conftest.py", False),
        ("README.md", False),
        ("packages/gpyguide-review/src/gpyguide_review/cli.py", False),
    ],
)
def test_is_package_code(path, expected):
    assert changelog_check.is_package_code(path) is expected


@pytest.mark.parametrize(
    ("new_toml", "expected"),
    [
        (_BASE_TOML.replace("0.1.0", "0.2.0"), False),
        (_BASE_TOML + "\n[tool.ruff]\nline-length = 80\n", False),
        (_BASE_TOML.replace("3.0.0", "4.0.0"), True),
        (_BASE_TOML.replace("3.11", "3.12"), True),
    ],
)
def test_runtime_changed(new_toml, expected):
    assert changelog_check.runtime_changed(_BASE_TOML, new_toml) is expected


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("changelog.d/12.fixed.md", True),
        ("changelog.d/+a1b2.added.md", True),
        ("changelog.d/.gitkeep", False),
        ("changelog.d/README.md", False),
        ("CHANGELOG.md", False),
    ],
)
def test_is_fragment(path, expected):
    assert changelog_check.is_fragment(path) is expected
