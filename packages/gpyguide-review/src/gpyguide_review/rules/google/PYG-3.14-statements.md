---
id: PYG-3.14-statements
source: https://google.github.io/styleguide/pyguide.html#314-statements
kind: mechanical
check: C0321
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: put one statement per line; a test and its result may share a
line only for an if without else.

Bad:
    """Example code for one style rule."""

    def sign(number: float) -> str:
        """Returns "+" for numbers at or above zero and "-" otherwise."""
        if number >= 0: return "+"
        else: return "-"

Good:
    """Example code for one style rule."""

    def sign(number: float) -> str:
        """Returns "+" for numbers at or above zero and "-" otherwise."""
        if number >= 0:
            return "+"
        return "-"
