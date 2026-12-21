---
id: PYG-2.14-singleton-comparison
source: https://google.github.io/styleguide/pyguide.html#2144-decision
kind: mechanical
check: C0121
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: compare with None using "is" or "is not", and never compare a
boolean to True or False with ==.

Bad:
    """Example code for one style rule."""

    def effective_timeout(timeout: float | None) -> float:
        """Returns timeout, or the default timeout when it is unset."""
        if timeout == None:
            return DEFAULT_TIMEOUT
        return timeout

Good:
    """Example code for one style rule."""

    def effective_timeout(timeout: float | None) -> float:
        """Returns timeout, or the default timeout when it is unset."""
        if timeout is None:
            return DEFAULT_TIMEOUT
        return timeout
