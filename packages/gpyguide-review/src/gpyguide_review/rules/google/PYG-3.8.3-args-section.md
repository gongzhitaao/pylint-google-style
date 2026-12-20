---
id: PYG-3.8.3-args-section
source: https://google.github.io/styleguide/pyguide.html#383-functions-and-methods
kind: mechanical
check: [W9015, W9017]
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: an Args: section lists every parameter by its name, and only the
function's parameters.

Bad:
    """Example code for one style rule."""

    def scale(width: float, height: float, factor: float) -> tuple[float, float]:
        """Scales the size of a box.

        Args:
            width: The box width.
            height: The box height.
            ratio: How much to grow the box.

        Returns:
            The scaled width and height.
        """
        return width * factor, height * factor

Good:
    """Example code for one style rule."""

    def scale(width: float, height: float, factor: float) -> tuple[float, float]:
        """Scales the size of a box.

        Args:
            width: The box width.
            height: The box height.
            factor: How much to grow the box.

        Returns:
            The scaled width and height.
        """
        return width * factor, height * factor
