"""Tests for the type_alias checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            _Pair = tuple[int, int]
            Number = int | float | None
        """,
        [("bare-type-alias", 1), ("bare-type-alias", 2)],
    ),
    (
        """\
            from typing import TypeAlias
            _Pair: TypeAlias = tuple[int, int]
            FLAGS = 1 | 2
            sizes = [1, 2]
        """,
        [],
    ),
    (
        """\
            import json
            import os
            dumps = json.dumps
            join = os.path.join
            _loads = json.loads
            sep = os.sep + 'x'
            reader = json.load
        """,
        [
            ("module-member-alias", 3),
            ("module-member-alias", 4),
            ("module-member-alias", 5),
        ],
    ),
    (
        """\
            from typing import TypeVar
            T = TypeVar('T')
            _T = TypeVar('_T')
            _N = TypeVar('_N', int, float)
            _F = TypeVar('_F', bound=int)
            Addable = TypeVar('Addable', int, str)
        """,
        [("typevar-name", 2), ("typevar-name", 4), ("typevar-name", 5)],
    ),
    (
        """\
            import typing
            from typing import Text
            def f(text: typing.Text) -> None:
                pass
        """,
        [("typing-text", 2), ("typing-text", 3)],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_type_alias(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert run_lint(source, "type_alias", "google-type-alias") == expected
