"""Tests for the class_docstring checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        '''\
            class Base:
                def run(self):
                    """Runs."""


            class Child(Base):
                def run(self):
                    pass
        ''',
        [("override-missing-docstring", 7)],
    ),
    (
        '''\
            from typing import override
            class Base:
                def run(self):
                    """Runs."""


            class Child(Base):
                @override
                def run(self):
                    pass

                def _helper(self):
                    pass

                def __str__(self):
                    return ''
        ''',
        [],
    ),
    (
        '''\
            class Shop:
                """A shop.

                Attributes:
                    name: The name.
                """

                size: int

                def __init__(self, name):
                    self.name = name
                    self.owner = None
                    self._secret = 1
        ''',
        [("missing-attribute-doc", 1)],
    ),
    (
        '''\
            class Shop:
                """A shop.

                Attributes:
                    name: The name.
                    owner (str): The owner.
                """

                def __init__(self, name):
                    self.name = name
                    self.owner = None


            class Plain:
                """No attributes section."""

                def __init__(self):
                    self.value = 1
        ''',
        [],
    ),
    (
        '''\
            class CheeseShopAddress:
                """Class that describes the address."""


            class OutOfCheeseError(Exception):
                """Raised when no more cheese is available."""


            class Good(Exception):
                """No more cheese is available."""
        ''',
        [("class-docstring-summary", 1), ("class-docstring-summary", 5)],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_class_docstring(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert (
        run_lint(source, "class_docstring", "google-class-docstring")
        == expected
    )
