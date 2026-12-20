---
id: PYG-3.4.1-trailing-commas
source: https://google.github.io/styleguide/pyguide.html#341-trailing-commas-in-sequences-of-items
kind: mechanical
check: C9025
scope: {nodes: [module]}
severity: nit
status: enabled
---
Statement: put a trailing comma after the last item only when the closing
bracket is on a later line, or in a one-element tuple.

Bad:
    """Example code for one style rule."""

    GOLOMB_RULER = (
        0,
        1,
        4,
        6,)

Good:
    """Example code for one style rule."""

    GOLOMB_RULER = (
        0,
        1,
        4,
        6,
    )
