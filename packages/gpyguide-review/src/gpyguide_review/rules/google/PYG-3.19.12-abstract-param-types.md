---
id: PYG-3.19.12-abstract-param-types
source: https://google.github.io/styleguide/pyguide.html#31912-imports-for-typing
kind: soft
check: llm
scope: {nodes: [function]}
severity: nit
status: experimental
---
Statement: annotate parameters with abstract container types (Sequence,
Mapping, Iterable) unless the function needs a concrete type's operations.

Question: does a parameter annotation demand a concrete list, dict or set
when the function only reads or iterates over it?

Bad:
    """Example code for one style rule."""

    def total(prices: list[float]) -> float:
        """Returns the sum of prices."""
        return sum(prices)

Good:
    """Example code for one style rule."""

    from collections.abc import Iterable


    def total(prices: Iterable[float]) -> float:
        """Returns the sum of prices."""
        return sum(prices)
