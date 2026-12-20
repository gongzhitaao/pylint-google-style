"""Tests for the conditional_expression checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            def f(value):
                return ('yes' if value else
                        'no')
        """,
        [("conditional-expression-layout", 2)],
    ),
    (
        """\
            def f(value):
                return ('yes'
                        if str(
                            value)
                        else 'no')
        """,
        [("conditional-expression-layout", 2)],
    ),
    (
        """\
            def f(value):
                one = 'yes' if value else 'no'
                two = ('yes' if value
                       else 'no')
                three = (
                    'yes'
                    if value
                    else 'no'
                )
                return one, two, three
        """,
        [],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_conditional_expression(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert (
        run_lint(
            source, "conditional_expression", "google-conditional-expression"
        )
        == expected
    )
