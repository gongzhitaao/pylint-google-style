---
id: PYG-3.6-trailing-whitespace
source: https://google.github.io/styleguide/pyguide.html#36-whitespace
kind: mechanical
check: C0303
scope: {nodes: [module]}
severity: nit
status: enabled
---
Statement: no trailing whitespace at the end of a line.

Bad:
    """Example code for one style rule."""

    def cost(price: float, quantity: int) -> float:
        """Returns the cost of quantity items at price each."""
        total = price * quantity   
        return total

Good:
    """Example code for one style rule."""

    def cost(price: float, quantity: int) -> float:
        """Returns the cost of quantity items at price each."""
        total = price * quantity
        return total
