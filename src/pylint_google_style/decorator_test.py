"""Tests for the decorator checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            class Thing:
                @staticmethod
                def make():
                    return 1
                @classmethod
                def build(cls):
                    return cls()
        """,
        [("staticmethod-used", 3)],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_decorator(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert run_lint(source, "decorator", "google-decorator") == expected
