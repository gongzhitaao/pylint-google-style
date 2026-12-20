---
id: PYG-3.8.5-comment-spacing
source: https://google.github.io/styleguide/pyguide.html#385-block-and-inline-comments
kind: mechanical
check: C9039
scope: {nodes: [comment]}
severity: nit
status: enabled
---
Statement: an inline comment starts at least two spaces after the code, and
the # is followed by a space.

Bad:
    """Example code for one style rule."""

    def is_power_of_two(number: int) -> bool:
        """Returns whether number is a power of two."""
        return number & (number - 1) == 0 #One set bit, cleared by number - 1.

Good:
    """Example code for one style rule."""

    def is_power_of_two(number: int) -> bool:
        """Returns whether number is a power of two."""
        return number & (number - 1) == 0  # One set bit, cleared by number - 1.
