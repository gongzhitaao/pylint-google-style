---
id: PYG-3.8.3-docstring-required
source: https://google.github.io/styleguide/pyguide.html#383-functions-and-methods
kind: mechanical
check: C0116
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: a function must have a docstring if it is part of the public API,
is of nontrivial size, or has non-obvious logic.

Bad:
    """Example code for one style rule."""

    def area(width: float, height: float) -> float:
        return width * height

Good:
    """Example code for one style rule."""

    def area(width: float, height: float) -> float:
        """Returns the area of a width x height rectangle."""
        return width * height
