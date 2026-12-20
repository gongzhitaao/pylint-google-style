"""Tests for the nested_function checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            def outer(items):
                def helper(x):
                    return x * 2
                return [helper(i) for i in items]
        """,
        [("nested-function-no-closure", 2)],
    ),
    (
        """\
            def outer(factor):
                def scale(x):
                    return x * factor
                return scale
        """,
        [],
    ),
    (
        """\
            def decorator(func):
                def wrapper(*args):
                    return func(*args)
                return wrapper
        """,
        [],
    ),
    (
        """\
            class Thing:
                def method(self):
                    def helper():
                        return self
                    return helper
        """,
        [("nested-function-no-closure", 3)],
    ),
    (
        """\
            def outer():
                class Local:
                    pass
                return Local
        """,
        [("nested-function-no-closure", 2)],
    ),
    (
        """\
            def outer():
                count = 0
                def bump():
                    nonlocal count
                    count += 1
                return bump
        """,
        [],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_nested_function(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert (
        run_lint(source, "nested_function", "google-nested-function")
        == expected
    )
