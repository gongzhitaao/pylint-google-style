"""Tests for the string_format checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            def f(first, second, name, n):
                x = first + ', ' + second
                y = 'name: ' + name + '; score: ' + str(n)
                return x, y, first + second, 'a' + 'b' + 'c'
        """,
        [("string-plus-format", 2), ("string-plus-format", 3)],
    ),
    (
        """\
            def f(rows):
                table = '<table>'
                for row in rows:
                    table += '<tr>%s</tr>' % row
                total = 0
                for row in rows:
                    total += row
                return table + '</table>', total
        """,
        [("string-accumulation-in-loop", 4)],
    ),
    (
        """\
            x = 'a'
            long = '''multi
            line'''
        """,
        [],
    ),
    (
        """\
            x = "a"
            long = '''multi
            line'''
        """,
        [("triple-single-quotes", 2)],
    ),
    (
        """\
            x = "a"
            source = '''def f():
                \"\"\"Holds a docstring.\"\"\"'''
        """,
        [],
    ),
    (
        """\
            def f():
                '''Docstring in the wrong quotes is C0198's job.'''
                return "a"
        """,
        [],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_string_format(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert (
        run_lint(
            source, "string_format", "google-string-format,google-triple-quote"
        )
        == expected
    )
