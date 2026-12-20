"""Tests for the exception_name checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            class Timeout(Exception):
                pass
        """,
        [("exception-name-suffix", 1)],
    ),
    (
        """\
            class TimeoutError_(ValueError):
                pass
            class BadInputError(ValueError):
                pass
        """,
        [("exception-name-suffix", 1)],
    ),
    (
        """\
            class DeprecatedWarning(UserWarning):
                pass
            class Plain:
                pass
        """,
        [],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_exception_name(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert (
        run_lint(source, "exception_name", "google-exception-name") == expected
    )
