---
id: PYG-3.8.3-decorated-docstring
source: https://google.github.io/styleguide/pyguide.html#383-functions-and-methods
kind: soft
check: llm
scope: {nodes: [function, class]}
severity: nit
status: experimental
---
Statement: the docstring of a decorated function or class describes its
behavior after the decorator is applied, as callers see it.

Question: does the docstring of a decorated function or class describe the
undecorated behavior where the decorator changes what callers see?

Bad:
    """Example code for one style rule."""

    import functools


    @functools.cache
    def exchange_rate(currency: str) -> float:
        """Downloads the current exchange rate of currency."""
        return download_rate(currency)

Good:
    """Example code for one style rule."""

    import functools


    @functools.cache
    def exchange_rate(currency: str) -> float:
        """Returns the rate of currency, downloaded once per process."""
        return download_rate(currency)
