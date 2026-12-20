"""Tests for the naming checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            def f(x, _, *a, **kw):
                return x
            class C:
                pass
            n = 1
            _ = 2
        """,
        [
            ("single-char-name", 1),
            ("single-char-name", 1),
            ("single-char-name", 1),
            ("single-char-name", 3),
            ("single-char-name", 5),
        ],
    ),
    (
        """\
            from typing import TypeVar
            _T = TypeVar('_T')
            T = TypeVar('T')
            for i in range(3):
                pass
            doubled = [x * 2 for x in range(3)]
            key = lambda v: v
        """,
        [],
    ),
    (
        """\
            class Cell:
                __slots = ()

                def __init__(self):
                    self.__secret = 1
                    self.__secret = 2
                    self._fine = 3

                def __hidden(self):
                    pass

                def __repr__(self):
                    return ''
        """,
        [("name-mangling", 2), ("name-mangling", 5), ("name-mangling", 9)],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_naming(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert run_lint(source, "naming", "google-naming") == expected
