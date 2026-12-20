---
id: PYG-3.2-backslash-continuation
source: https://google.github.io/styleguide/pyguide.html#32-line-length
kind: mechanical
check: C9024
scope: {nodes: [module]}
severity: nit
status: enabled
---
Statement: do not use a backslash for explicit line continuation; use
implicit line joining inside parentheses, brackets or braces.

Bad:
    """Example code for one style rule."""

    def is_blank(width: int, height: int, color: str) -> bool:
        """Returns whether a box has no area and no color."""
        blank = width == 0 and height == 0 and \
            color == "none"
        return blank

Good:
    """Example code for one style rule."""

    def is_blank(width: int, height: int, color: str) -> bool:
        """Returns whether a box has no area and no color."""
        blank = (width == 0 and height == 0 and
                 color == "none")
        return blank
