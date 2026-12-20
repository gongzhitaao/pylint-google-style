"""Tests for the whitespace checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            spam(ham[1], {'eggs': 2}, [])
        """,
        [],
    ),
    (
        """\
            spam( ham[ 1 ], { 'eggs': 2 }, [ ] )
        """,
        [
            ("whitespace-in-brackets", 1),
            ("whitespace-in-brackets", 1),
            ("whitespace-in-brackets", 1),
            ("whitespace-in-brackets", 1),
            ("whitespace-in-brackets", 1),
            ("whitespace-in-brackets", 1),
            ("whitespace-in-brackets", 1),
            ("whitespace-in-brackets", 1),
        ],
    ),
    (
        """\
            if x == 4 :
                print(x , y)
            x , y = y , x
        """,
        [
            ("whitespace-around-punctuation", 1),
            ("whitespace-around-punctuation", 2),
            ("whitespace-around-punctuation", 3),
            ("whitespace-around-punctuation", 3),
        ],
    ),
    (
        """\
            print(x,y)
            d = {'a':1}
            items = x[1:2], x[a : b], x[:, 1]
            def f(a:int) -> None: ...
        """,
        [
            ("whitespace-around-punctuation", 1),
            ("whitespace-around-punctuation", 2),
            ("whitespace-around-punctuation", 4),
        ],
    ),
    (
        """\
            spam (1)
            dict ['key'] = list [index]
            if (x): pass
            return_value = not (x)
        """,
        [
            ("whitespace-before-bracket", 1),
            ("whitespace-before-bracket", 2),
            ("whitespace-before-bracket", 2),
        ],
    ),
    (
        """\
            x<1
            foo       = 1000
            y  += 1
        """,
        [
            ("operator-spacing", 1),
            ("operator-spacing", 2),
            ("operator-spacing", 3),
        ],
    ),
    (
        """\
            def complex(real, imag = 0.0): return Magic(r = real)
            def f(real, imag: float=0.0): return g(i=imag)
        """,
        [
            ("operator-spacing", 1),
            ("operator-spacing", 1),
            ("operator-spacing", 2),
        ],
    ),
    (
        """\
            def complex(
                real, imag=0.0, *, kind: str = 'x', size: dict[str, int] = None
            ) -> None:
                key = lambda a=1: a
                return g(r=real, key=lambda b=2: b)
            msg = f'{x=} {y:>10} {z!r}'
        """,
        [],
    ),
    (
        """\
            value = (
                1
                == 2
            )
            x = [
                1,  # comment
            ]
        """,
        [],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_whitespace(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert run_lint(source, "whitespace", "google-whitespace") == expected
