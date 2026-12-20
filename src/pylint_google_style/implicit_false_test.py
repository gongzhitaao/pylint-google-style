"""Tests for the implicit_false checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            def f(users):
                if len(users) == 0:
                    return 1
                if not len(users):
                    return 2
                while len(users):
                    users.pop()
                return 0 < len(users)
        """,
        [
            ("len-for-emptiness", 2),
            ("len-for-emptiness", 4),
            ("len-for-emptiness", 6),
            ("len-for-emptiness", 8),
        ],
    ),
    (
        """\
            def f(users, count):
                if not users:
                    return 1
                if count == 0:
                    return 2
                return len(users) == 2 or len(users) > 1
        """,
        [],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_implicit_false(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert (
        run_lint(source, "implicit_false", "google-implicit-false") == expected
    )
