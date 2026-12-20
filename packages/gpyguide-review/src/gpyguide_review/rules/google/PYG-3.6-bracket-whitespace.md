---
id: PYG-3.6-bracket-whitespace
source: https://google.github.io/styleguide/pyguide.html#36-whitespace
kind: mechanical
check: C9027
scope: {nodes: [module]}
severity: nit
status: enabled
---
Statement: no whitespace just inside parentheses, brackets or braces.

Bad:
    """Example code for one style rule."""

    from collections.abc import Sequence


    def serve(hams: Sequence[str]) -> Plate:
        """Serves the second ham with two eggs."""
        return plate( hams[ 1 ], { "eggs": 2 } )

Good:
    """Example code for one style rule."""

    from collections.abc import Sequence


    def serve(hams: Sequence[str]) -> Plate:
        """Serves the second ham with two eggs."""
        return plate(hams[1], {"eggs": 2})
