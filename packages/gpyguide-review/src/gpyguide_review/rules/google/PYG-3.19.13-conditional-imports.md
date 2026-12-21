---
id: PYG-3.19.13-conditional-imports
source: https://google.github.io/styleguide/pyguide.html#31913-conditional-imports
kind: soft
check: llm
scope: {nodes: [import]}
severity: should-fix
status: experimental
---
Statement: import under if TYPE_CHECKING only what annotations need, place
the block right after the other imports, and refer to those types as
strings; anything used at run time is imported normally.

Question: is a name imported under TYPE_CHECKING used at run time, or is the
TYPE_CHECKING block separated from the other imports?

Bad:
    """Example code for one style rule."""

    from typing import TYPE_CHECKING

    if TYPE_CHECKING:
        from sketch import shapes


    def area(shape: "shapes.Shape") -> float:
        """Returns the area of shape in square meters."""
        if isinstance(shape, shapes.Circle):
            return shape.radius**2 * 3.14159
        return shape.width * shape.height

Good:
    """Example code for one style rule."""

    from sketch import shapes


    def area(shape: shapes.Shape) -> float:
        """Returns the area of shape in square meters."""
        if isinstance(shape, shapes.Circle):
            return shape.radius**2 * 3.14159
        return shape.width * shape.height
