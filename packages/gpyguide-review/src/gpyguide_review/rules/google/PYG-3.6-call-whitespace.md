---
id: PYG-3.6-call-whitespace
source: https://google.github.io/styleguide/pyguide.html#36-whitespace
kind: mechanical
check: C9029
scope: {nodes: [module]}
severity: nit
status: enabled
---
Statement: no whitespace before the parenthesis or bracket that starts an
argument list, an index or a slice.

Bad:
    """Example code for one style rule."""

    from collections.abc import Sequence


    def first_price(prices: Sequence[float]) -> float:
        """Returns the price of the first item, rounded to cents."""
        return round (prices [0], 2)

Good:
    """Example code for one style rule."""

    from collections.abc import Sequence


    def first_price(prices: Sequence[float]) -> float:
        """Returns the price of the first item, rounded to cents."""
        return round(prices[0], 2)
