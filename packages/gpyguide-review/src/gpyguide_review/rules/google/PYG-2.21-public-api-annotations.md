---
id: PYG-2.21-public-api-annotations
source: https://google.github.io/styleguide/pyguide.html#2214-decision
kind: mechanical
check: C9016
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: annotate the parameters and return type of public functions and
methods (self, cls and the return of __init__ need none).

Bad:
    """Example code for one style rule."""

    def scale(values, factor):
        """Returns values multiplied by factor."""
        return [value * factor for value in values]

Good:
    """Example code for one style rule."""

    from collections.abc import Iterable


    def scale(values: Iterable[float], factor: float) -> list[float]:
        """Returns values multiplied by factor."""
        return [value * factor for value in values]
