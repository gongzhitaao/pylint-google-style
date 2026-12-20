"""Tests for the comprehension checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            pairs = [(x, y) for x in range(3) for y in range(3)]
        """,
        [("complex-comprehension", 1)],
    ),
    (
        """\
            evens = {x for x in range(9) if x % 2 if x > 2}
        """,
        [("complex-comprehension", 1)],
    ),
    (
        """\
            evens = [x for x in range(9) if x % 2 and x > 2]
            squares = {x: x * x for x in range(3)}
        """,
        [],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_comprehension(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert run_lint(source, "comprehension", "google-comprehension") == expected
