---
id: PYG-3.16.1-single-char-names
source: https://google.github.io/styleguide/pyguide.html#3161-names-to-avoid
kind: mechanical
check: C9048
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: do not give functions, classes, parameters or module-level
variables single-character names; loop counters, e for exceptions and f for
files are the exceptions.

Bad:
    """Example code for one style rule."""

    from collections.abc import Sequence


    def mean(v: Sequence[float]) -> float:
        """Returns the arithmetic mean of v."""
        return sum(v) / len(v)

Good:
    """Example code for one style rule."""

    from collections.abc import Sequence


    def mean(values: Sequence[float]) -> float:
        """Returns the arithmetic mean of values."""
        return sum(values) / len(values)
