---
id: PYG-2.14-implicit-false
source: https://google.github.io/styleguide/pyguide.html#2144-decision
kind: mechanical
check: [C1803, C9014]
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: test sequences for emptiness with their implicit truth value (if
seq, if not seq), not with len() or a comparison to an empty literal.

Bad:
    """Example code for one style rule."""

    from collections.abc import Sequence


    def greet(users: Sequence[str]) -> str:
        """Returns a greeting for everyone in users."""
        if len(users) == 0:
            return "Nobody is here."
        names = ", ".join(users)
        return f"Hello, {names}."

Good:
    """Example code for one style rule."""

    from collections.abc import Sequence


    def greet(users: Sequence[str]) -> str:
        """Returns a greeting for everyone in users."""
        if not users:
            return "Nobody is here."
        names = ", ".join(users)
        return f"Hello, {names}."
