---
id: PYG-3.19.12-builtin-generics
source: https://google.github.io/styleguide/pyguide.html#31912-imports-for-typing
kind: mechanical
check: W6001
scope: {nodes: [import]}
severity: nit
status: enabled
---
Statement: use the built-in generic types (list, dict, tuple) instead of
their typing aliases (List, Dict, Tuple).

Bad:
    """Example code for one style rule."""

    from typing import List


    def words(text: str) -> List[str]:
        """Returns the whitespace-separated words of text."""
        return text.split()

Good:
    """Example code for one style rule."""

    def words(text: str) -> list[str]:
        """Returns the whitespace-separated words of text."""
        return text.split()
