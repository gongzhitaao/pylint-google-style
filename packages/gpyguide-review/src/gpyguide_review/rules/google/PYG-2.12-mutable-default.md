---
id: PYG-2.12-mutable-default
source: https://google.github.io/styleguide/pyguide.html#212-default-argument-values
kind: mechanical
check: W0102
scope: {nodes: [function]}
severity: should-fix
status: enabled
---
Statement: do not use mutable objects as default values in a function or
method definition.

Bad:
    def append(item, items=[]):
        """Appends item to items."""
        items.append(item)
        return items

Good:
    def append(item, items=None):
        """Appends item to items."""
        items = [] if items is None else items
        items.append(item)
        return items
