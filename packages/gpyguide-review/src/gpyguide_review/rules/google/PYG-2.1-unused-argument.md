---
id: PYG-2.1-unused-argument
source: https://google.github.io/styleguide/pyguide.html#214-decision
kind: mechanical
check: W0613
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: an argument the function does not use is deleted at the top of
the body with del and a comment saying why, so that unused-argument warnings
stay meaningful.

Bad:
    """Example code for one style rule."""

    def viking_order(spam: str, beans: str) -> str:
        """Returns the order a viking places, given what is on the menu."""
        return spam + spam

Good:
    """Example code for one style rule."""

    def viking_order(spam: str, beans: str) -> str:
        """Returns the order a viking places, given what is on the menu."""
        del beans  # Unused by vikings.
        return spam + spam
