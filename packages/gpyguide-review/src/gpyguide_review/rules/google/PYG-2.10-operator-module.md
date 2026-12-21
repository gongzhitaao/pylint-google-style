---
id: PYG-2.10-operator-module
source: https://google.github.io/styleguide/pyguide.html#2104-decision
kind: mechanical
check: C9009
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: for common operations like multiplication use the functions of
the operator module (operator.mul) instead of a lambda.

Bad:
    """Example code for one style rule."""

    from collections.abc import Iterable
    import functools


    def product(numbers: Iterable[int]) -> int:
        """Returns the product of numbers, or 1 if there are none."""
        return functools.reduce(lambda left, right: left * right, numbers, 1)

Good:
    """Example code for one style rule."""

    from collections.abc import Iterable
    import functools
    import operator


    def product(numbers: Iterable[int]) -> int:
        """Returns the product of numbers, or 1 if there are none."""
        return functools.reduce(operator.mul, numbers, 1)
