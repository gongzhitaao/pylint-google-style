---
id: PYG-3.8.4-class-docstring
source: https://google.github.io/styleguide/pyguide.html#384-classes
kind: mechanical
check: C0115
scope: {nodes: [class]}
severity: nit
status: enabled
---
Statement: every class has a docstring below the class line describing what
an instance represents.

Bad:
    """Example code for one style rule."""

    class Point:
        def __init__(self, east: float, north: float) -> None:
            """Creates the point east and north meters from the origin."""
            self.east = east
            self.north = north

Good:
    """Example code for one style rule."""

    class Point:
        """A point on a map.

        Attributes:
            east: Meters east of the origin.
            north: Meters north of the origin.
        """

        def __init__(self, east: float, north: float) -> None:
            """Creates the point east and north meters from the origin."""
            self.east = east
            self.north = north
