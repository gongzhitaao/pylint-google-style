---
id: PYG-2.12-mutable-default
source: https://google.github.io/styleguide/pyguide.html#2124-decision
kind: mechanical
check: W0102
scope: {nodes: [function]}
severity: should-fix
status: enabled
---
Statement: do not use mutable objects as default values in a function or
method definition.

Bad:
    """Example code for one style rule."""

    def add_item(item: str, items: list[str] = []) -> list[str]:
        """Appends item to items and returns items."""
        items.append(item)
        return items

Good:
    """Example code for one style rule."""

    def add_item(item: str, items: list[str] | None = None) -> list[str]:
        """Appends item to items and returns items."""
        if items is None:
            items = []
        items.append(item)
        return items
