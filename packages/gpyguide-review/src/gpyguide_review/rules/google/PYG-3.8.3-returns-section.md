---
id: PYG-3.8.3-returns-section
source: https://google.github.io/styleguide/pyguide.html#383-functions-and-methods
kind: mechanical
check: C9033
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: a docstring with sections documents a returned value in a
Returns: section, unless its summary already starts with "Returns".

Bad:
    """Example code for one style rule."""

    def area(width: float, height: float) -> float:
        """Computes the area of a rectangle.

        Args:
            width: The width in meters.
            height: The height in meters.
        """
        return width * height

Good:
    """Example code for one style rule."""

    def area(width: float, height: float) -> float:
        """Computes the area of a rectangle.

        Args:
            width: The width in meters.
            height: The height in meters.

        Returns:
            The area in square meters.
        """
        return width * height
