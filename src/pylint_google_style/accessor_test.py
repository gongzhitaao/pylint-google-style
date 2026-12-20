"""Tests for the accessor checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            class Box:
                @property
                def size(self):
                    return self._size
                @size.setter
                def size(self, value):
                    self._size = value
        """,
        [("trivial-property", 3)],
    ),
    (
        """\
            class Box:
                @property
                def size(self):
                    return self._size
        """,
        [],
    ),
    (
        """\
            class Box:
                @property
                def size(self):
                    return self._size
                @size.setter
                def size(self, value):
                    self._size = max(0, value)
        """,
        [],
    ),
    (
        """\
            class Box:
                def get_size(self):
                    return self._size
                def set_size(self, value):
                    self._size = value
        """,
        [("trivial-accessors", 2)],
    ),
    (
        """\
            class Box:
                def get_size(self):
                    return self._size
                def set_size(self, value):
                    self._size = value
                    self._cache = None
        """,
        [],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_accessor(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert run_lint(source, "accessor", "google-accessor") == expected
