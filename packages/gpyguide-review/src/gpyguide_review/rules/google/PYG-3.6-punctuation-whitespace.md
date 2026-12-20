---
id: PYG-3.6-punctuation-whitespace
source: https://google.github.io/styleguide/pyguide.html#36-whitespace
kind: mechanical
check: C9028
scope: {nodes: [module]}
severity: nit
status: enabled
---
Statement: no whitespace before a comma, semicolon or colon, and one space
after it except at the end of a line.

Bad:
    """Example code for one style rule."""

    def swap(first: int, second: int) -> tuple[int, int]:
        """Returns the two numbers in the opposite order."""
        return second , first

Good:
    """Example code for one style rule."""

    def swap(first: int, second: int) -> tuple[int, int]:
        """Returns the two numbers in the opposite order."""
        return second, first
