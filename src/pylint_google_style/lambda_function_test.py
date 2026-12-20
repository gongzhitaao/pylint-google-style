"""Tests for the lambda_function checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            import functools
            product = functools.reduce(lambda a, b: a * b, [1, 2])
        """,
        [("lambda-for-operator", 2)],
    ),
    (
        """\
            smaller = sorted([1], key=lambda a: a)
            less = lambda a, b: a < b
            swap = lambda a, b: b - a
        """,
        [("lambda-for-operator", 2)],
    ),
    (
        """\
            doubled = map(lambda a: a * 2, [1])
            odd = filter(lambda a: a % 2, [1])
        """,
        [("map-filter-lambda", 1), ("map-filter-lambda", 2)],
    ),
    (
        """\
            def map(func, items):
                return func, items
            mapped = map(lambda a: a, [1])
        """,
        [],
    ),
    (
        """\
            handler = lambda event: (
                event.name
            )
        """,
        [("multiline-lambda", 1)],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_lambda_function(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert (
        run_lint(source, "lambda_function", "google-lambda-function")
        == expected
    )
