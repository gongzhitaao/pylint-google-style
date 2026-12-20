---
id: PYG-3.8.3.1-override-docstring
source: https://google.github.io/styleguide/pyguide.html#3831-overridden-methods
kind: mechanical
check: C9036
scope: {nodes: [class]}
severity: nit
status: enabled
---
Statement: a method that overrides a base class method needs a docstring
unless it is decorated with @override.

Bad:
    """Example code for one style rule."""

    class Shape:
        """A plane figure."""

        def area(self) -> float:
            """Returns the area in square meters."""
            return 0.0


    class Square(Shape):
        """A square."""

        def __init__(self, side: float) -> None:
            """Creates a square whose sides are side meters long."""
            self.side = side

        def area(self) -> float:
            return self.side**2

Good:
    """Example code for one style rule."""

    from typing import override


    class Shape:
        """A plane figure."""

        def area(self) -> float:
            """Returns the area in square meters."""
            return 0.0


    class Square(Shape):
        """A square."""

        def __init__(self, side: float) -> None:
            """Creates a square whose sides are side meters long."""
            self.side = side

        @override
        def area(self) -> float:
            return self.side**2
