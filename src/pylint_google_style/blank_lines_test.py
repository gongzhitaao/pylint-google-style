"""Tests for the blank_lines checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            def a():
                pass

            def b():
                pass
        """,
        [("blank-lines", 4)],
    ),
    (
        """\
            def a():
                pass


            # About b.
            def b():
                pass


            @decorate
            class C:
                pass
        """,
        [],
    ),
    (
        '''\
            class C:
                """Doc."""
                def a(self):
                    pass


                def b(self):
                    pass
        ''',
        [("blank-lines", 3), ("blank-lines", 7)],
    ),
    (
        '''\
            class C:
                """Doc."""

                def a(self):
                    pass

                def b(self):
                    pass
        ''',
        [],
    ),
    (
        """\
            def a():

                return 1
        """,
        [("blank-lines", 2)],
    ),
    (
        """\
            def a(
                x,
            ):
                # Comment first.
                return x
        """,
        [],
    ),
    (
        '''\
            from typing import overload
            class C:
                """Doc."""

                @overload
                def f(self, x: int) -> int: ...
                @overload
                def f(self, x: str) -> str: ...
        ''',
        [],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_blank_lines(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert run_lint(source, "blank_lines", "google-blank-lines") == expected
