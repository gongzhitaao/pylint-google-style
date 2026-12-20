"""Tests for the import_format checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            import sys
            import collections
        """,
        [("import-not-sorted", 2)],
    ),
    (
        """\
            from collections import abc
            import os
            import sys

            from absl import app
            from absl import flags
            import bs4

            from myproject.backend import huxley
            from myproject.backend.hgwells import time_machine
        """,
        [],
    ),
    (
        """\
            import sys

            import absl
        """,
        [],
    ),
    (
        """\
            import os
            from .sibling import thing
            import abc
        """,
        [],
    ),
    (
        """\
            from collections.abc import Mapping, Set
            from os import path, sep
            from typing import Any, Sequence
        """,
        [("multiple-names-in-from-import", 2)],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_import_format(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert run_lint(source, "import_format", "google-import-format") == expected
