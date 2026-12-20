---
id: PYG-3.4-indentation
source: https://google.github.io/styleguide/pyguide.html#34-indentation
kind: mechanical
check: W0311
scope: {nodes: [module]}
severity: nit
status: enabled
---
Statement: indent code blocks with 4 spaces, never tabs.

Bad:
    """Example code for one style rule."""

    def double(number: int) -> int:
      """Returns twice number."""
      return number * 2

Good:
    """Example code for one style rule."""

    def double(number: int) -> int:
        """Returns twice number."""
        return number * 2
