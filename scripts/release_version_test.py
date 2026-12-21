"""Tests for the released version."""

import release_version


def _toml(version: str) -> str:
    return f'[project]\nname = "x"\nversion = "{version}"\n'


def test_changed_version_bumped():
    assert release_version.changed_version(_toml("0.1.2"), _toml("0.2.0")) == (
        "0.2.0"
    )


def test_changed_version_same():
    assert (
        release_version.changed_version(_toml("0.1.2"), _toml("0.1.2")) is None
    )


def test_changed_version_no_parent():
    assert release_version.changed_version(None, _toml("0.1.2")) is None


def test_changed_version_parent_without_version():
    assert release_version.changed_version("", _toml("0.1.2")) == "0.1.2"
