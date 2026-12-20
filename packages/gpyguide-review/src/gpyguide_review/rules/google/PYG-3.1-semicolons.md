---
id: PYG-3.1-semicolons
source: https://google.github.io/styleguide/pyguide.html#31-semicolons
kind: mechanical
check: W0301
scope: {nodes: [module]}
severity: nit
status: enabled
---
Statement: do not terminate lines with semicolons.

Bad:
    """Example code for one style rule."""

    def reset(counter: Counter) -> None:
        """Sets counter back to zero."""
        counter.value = 0;

Good:
    """Example code for one style rule."""

    def reset(counter: Counter) -> None:
        """Sets counter back to zero."""
        counter.value = 0
