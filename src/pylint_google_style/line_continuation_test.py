"""Tests for the line_continuation checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            total = 1 + \\
                2
            with open('a') as f, \\
                    open('b') as g:
                pass
        """,
        [("backslash-continuation", 1), ("backslash-continuation", 3)],
    ),
    (
        """\
            total = (1 +
                     2)
            text = 'a \\
            b'
            doc = '''x
            y'''
        """,
        [],
    ),
    (
        """\
            golomb = [0, 1, 4,]
            call(1,)
            single = (1,)
            nested = ((1,),)
            items = {1, 2,}
        """,
        [
            ("trailing-comma-same-line", 1),
            ("trailing-comma-same-line", 2),
            ("trailing-comma-same-line", 5),
        ],
    ),
    (
        """\
            golomb = [
                0,
                1,
            ]
            pair = (1, 2)
        """,
        [],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_line_continuation(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert (
        run_lint(source, "line_continuation", "google-line-continuation")
        == expected
    )
