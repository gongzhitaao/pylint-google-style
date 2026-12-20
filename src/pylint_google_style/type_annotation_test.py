"""Tests for the type_annotation checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            def area(width, height: int):
                return width * height
        """,
        [("missing-public-annotation", 1)],
    ),
    (
        """\
            class Shape:
                def __init__(self, sides: int):
                    self.sides = sides
                def area(self, *args: int, **kwargs) -> int:
                    return 0
                @classmethod
                def make(cls) -> 'Shape':
                    return cls(3)
        """,
        [("missing-public-annotation", 4)],
    ),
    (
        """\
            def _private(x):
                return x
            def outer() -> None:
                def inner(y):
                    return y
            class _Hidden:
                def method(self, z):
                    return z
        """,
        [],
    ),
    (
        """\
            def f(
                name: str = None,
                size: int | None = None,
                items: list[int] = None,
            ) -> None:
                pass
        """,
        [("implicit-optional", 2), ("implicit-optional", 4)],
    ),
    (
        """\
            from typing import Any, Optional
            def f(
                a: Optional[str] = None, b: Any = None, c: 'str | None' = None
            ) -> None:
                pass
        """,
        [],
    ),
    (
        """\
            from collections.abc import Sequence
            def f(ids: Sequence, more: list[dict]) -> dict:
                return {}
        """,
        [
            ("bare-generic-annotation", 2),
            ("bare-generic-annotation", 2),
            ("bare-generic-annotation", 2),
        ],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_type_annotation(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert (
        run_lint(
            source,
            "type_annotation",
            "google-type-annotation",
            filename="api.py",
        )
        == expected
    )
