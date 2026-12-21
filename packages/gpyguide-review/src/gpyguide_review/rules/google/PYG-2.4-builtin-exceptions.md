---
id: PYG-2.4-builtin-exceptions
source: https://google.github.io/styleguide/pyguide.html#244-decision
kind: soft
check: llm
scope: {nodes: [raise]}
severity: should-fix
status: experimental
---
Statement: raise a built-in exception class when one fits, such as
ValueError for a bad argument, instead of raising Exception itself.

Question: does a raise statement use the generic Exception class where a
built-in class such as ValueError, TypeError or KeyError fits?

Bad:
    """Example code for one style rule."""

    def zoom_level(factor: float) -> float:
        """Returns the zoom level for factor, which must be positive."""
        if factor <= 0:
            raise Exception(f"Not a positive factor: {factor=}")
        return factor * BASE_ZOOM

Good:
    """Example code for one style rule."""

    def zoom_level(factor: float) -> float:
        """Returns the zoom level for factor, which must be positive."""
        if factor <= 0:
            raise ValueError(f"Not a positive factor: {factor=}")
        return factor * BASE_ZOOM
