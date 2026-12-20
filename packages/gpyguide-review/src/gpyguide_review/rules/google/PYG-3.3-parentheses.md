---
id: PYG-3.3-parentheses
source: https://google.github.io/styleguide/pyguide.html#33-parentheses
kind: mechanical
check: C0325
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: use parentheses sparingly: not around the condition of if or
while, and not around a return value, unless for line continuation or a
tuple.

Bad:
    """Example code for one style rule."""

    def start(server: Server, ready: bool) -> None:
        """Starts server once it reports ready."""
        if (ready):
            server.start()

Good:
    """Example code for one style rule."""

    def start(server: Server, ready: bool) -> None:
        """Starts server once it reports ready."""
        if ready:
            server.start()
