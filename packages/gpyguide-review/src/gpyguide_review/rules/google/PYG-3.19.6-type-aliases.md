---
id: PYG-3.19.6-type-aliases
source: https://google.github.io/styleguide/pyguide.html#3196-type-aliases
kind: mechanical
check: [C9018, C9019]
scope: {nodes: [module]}
severity: nit
status: enabled
---
Statement: declare a type alias with a type statement or TypeAlias, never as
a bare assignment, and do not alias a module member as a stand-in for
importing it.

Bad:
    """Example code for one style rule."""

    import math

    _Point = tuple[float, float]


    def distance(start: _Point, end: _Point) -> float:
        """Returns the straight-line distance from start to end."""
        return math.dist(start, end)

Good:
    """Example code for one style rule."""

    import math
    from typing import TypeAlias

    _Point: TypeAlias = tuple[float, float]


    def distance(start: _Point, end: _Point) -> float:
        """Returns the straight-line distance from start to end."""
        return math.dist(start, end)
