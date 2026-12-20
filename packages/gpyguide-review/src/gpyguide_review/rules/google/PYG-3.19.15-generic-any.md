---
id: PYG-3.19.15-generic-any
source: https://google.github.io/styleguide/pyguide.html#31915-generics
kind: soft
check: llm
scope: {nodes: [function]}
severity: nit
status: experimental
---
Statement: when a parameter and the return value share an element type,
relate them with a TypeVar instead of annotating both with Any.

Question: is Any used for type parameters that a TypeVar could tie together,
such as an argument's element type and the return type?

Bad:
    """Example code for one style rule."""

    from collections.abc import Sequence
    from typing import Any


    def last(items: Sequence[Any]) -> Any:
        """Returns the last of items."""
        return items[-1]

Good:
    """Example code for one style rule."""

    from collections.abc import Sequence
    from typing import TypeVar

    _T = TypeVar("_T")


    def last(items: Sequence[_T]) -> _T:
        """Returns the last of items."""
        return items[-1]
