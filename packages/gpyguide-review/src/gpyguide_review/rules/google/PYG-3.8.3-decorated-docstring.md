---
id: PYG-3.8.3-decorated-docstring
source: https://google.github.io/styleguide/pyguide.html#383-functions-and-methods
kind: soft
check: llm
scope: {nodes: [function, class]}
severity: nit
status: experimental
---
Statement: the docstring of a decorated function or class (one with an
@decorator line above its def or class) describes its behavior after the
decorator is applied, as callers see it.

Question: does a function or class with an @decorator line above it have a
docstring that describes the undecorated behavior where the decorator
changes what callers see?  A function with no @decorator line, including a
decorator function itself, is never a match.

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
