---
id: PYG-2.6-nested-functions
source: https://google.github.io/styleguide/pyguide.html#264-decision
kind: mechanical
check: C9005
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: nest a function or class only to close over a local value other
than self or cls; otherwise define it at module level with a leading
underscore.

Bad:
    """Example code for one style rule."""

    from collections.abc import Iterable


    def total_price(prices: Iterable[float]) -> float:
        """Returns the sum of prices, tax included."""
        def with_tax(price: float) -> float:
            """Returns price plus 20% tax."""
            return price * 1.2

        return sum(with_tax(price) for price in prices)

Good:
    """Example code for one style rule."""

    from collections.abc import Iterable


    def _with_tax(price: float) -> float:
        """Returns price plus 20% tax."""
        return price * 1.2


    def total_price(prices: Iterable[float]) -> float:
        """Returns the sum of prices, tax included."""
        return sum(_with_tax(price) for price in prices)
