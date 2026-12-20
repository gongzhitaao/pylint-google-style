"""Tests for the docstring checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        '''\
            """Module summary that
            wraps."""
        ''',
        [("docstring-summary", 1)],
    ),
    (
        '''\
            def f():
                """No period"""


            def g():
                """Fine?

                More.
                """
        ''',
        [("docstring-summary", 2)],
    ),
    (
        '''\
            def f(a):
                """Does f.

                Args:
                    a: An a.
                """
                return a
        ''',
        [("docstring-missing-returns", 1)],
    ),
    (
        '''\
            def f(a):
                """Returns a.

                Args:
                    a: An a.
                """
                return a


            def g(a):
                """Does g.

                Args:
                    a: An a.
                """
                print(a)
                return None


            def h(a):
                """Does h."""
                return a
        ''',
        [],
    ),
    (
        '''\
            def gen(a):
                """Generates.

                Args:
                    a: An a.

                Returns:
                    Numbers.
                """
                yield a
        ''',
        [("docstring-generator-returns", 1)],
    ),
    (
        '''\
            import contextlib
            @contextlib.contextmanager
            def opened(a):
                """Opens.

                Args:
                    a: An a.

                Returns:
                    A context manager.
                """
                yield a


            def gen(a):
                """Generates.

                Args:
                    a: An a.

                Yields:
                    Numbers.
                """
                yield a
        ''',
        [],
    ),
    (
        '''\
            class C:
                """C."""

                @property
                def path(self):
                    """Returns the path."""
                    return 1

                @property
                def name(self):
                    """The name."""
                    return 2
        ''',
        [("property-docstring-style", 5)],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_docstring(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert run_lint(source, "docstring", "google-docstring") == expected
