---
id: PYG-3.19.10-typevar-names
source: https://google.github.io/styleguide/pyguide.html#31910-type-variables
kind: mechanical
check: C9020
scope: {nodes: [module]}
severity: nit
status: enabled
---
Statement: a type variable has a descriptive name unless it is private and
unconstrained (_T = TypeVar("_T")).

Bad:
    """Example code for one style rule."""

    from collections.abc import Sequence
    from typing import TypeVar

    T = TypeVar("T")


    def first(items: Sequence[T]) -> T:
        """Returns the first of items."""
        return items[0]

Good:
    """Example code for one style rule."""

    from collections.abc import Sequence
    from typing import TypeVar

    _T = TypeVar("_T")


    def first(items: Sequence[_T]) -> _T:
        """Returns the first of items."""
        return items[0]
