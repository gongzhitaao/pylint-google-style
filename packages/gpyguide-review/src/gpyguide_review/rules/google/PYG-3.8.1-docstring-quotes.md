---
id: PYG-3.8.1-docstring-quotes
source: https://google.github.io/styleguide/pyguide.html#381-docstrings
kind: mechanical
check: C0198
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: always write docstrings with three double quotes.

Bad:
    """Example code for one style rule."""

    def area(width: float, height: float) -> float:
        '''Returns the area of a width x height rectangle.'''
        return width * height

Good:
    """Example code for one style rule."""

    def area(width: float, height: float) -> float:
        """Returns the area of a width x height rectangle."""
        return width * height
