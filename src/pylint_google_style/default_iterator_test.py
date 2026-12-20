"""Tests for the default_iterator checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            def f(adict, afile):
                for key in adict.keys():
                    print(key)
                for line in afile.readlines():
                    print(line)
                return [k for k in adict.keys()]
        """,
        [
            ("non-default-iterator", 2),
            ("non-default-iterator", 4),
            ("non-default-iterator", 6),
        ],
    ),
    (
        """\
            def f(adict, key):
                return key in adict.keys()
        """,
        [("non-default-iterator", 2)],
    ),
    (
        """\
            def f(adict, afile):
                for key in adict:
                    print(key)
                for key in list(adict.keys()):
                    del adict[key]
                return afile.readlines(10), [k for k, v in adict.items()]
        """,
        [],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_default_iterator(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert (
        run_lint(source, "default_iterator", "google-default-iterator")
        == expected
    )
