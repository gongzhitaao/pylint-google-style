"""Tests for the release notes."""

import pytest
import release_notes

CHANGELOG = """\
# Changelog

<!-- towncrier release notes start -->

## [0.2.0] - 2026-12-21

### Added

- New checker. (#7)

## [0.1.2] - 2026-08-03

### Fixed

- A fix. (#1)
"""


def test_notes_newest():
    assert release_notes.notes(CHANGELOG, "0.2.0") == (
        "### Added\n\n- New checker. (#7)\n"
    )


def test_notes_last_section():
    assert release_notes.notes(CHANGELOG, "0.1.2") == (
        "### Fixed\n\n- A fix. (#1)\n"
    )


def test_notes_missing_version():
    with pytest.raises(ValueError, match="no CHANGELOG.md section for 0.2"):
        release_notes.notes(CHANGELOG, "0.2")


def test_pr_body():
    body = release_notes.pr_body("0.2.0", "### Added\n")
    assert body.splitlines()[0] == "<!-- claude-projects-attribution -->"
    assert "`v0.2.0`" in body
    assert body.endswith("\n\n### Added\n")
