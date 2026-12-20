---
id: PYG-2.14-none-check
source: https://google.github.io/styleguide/pyguide.html#2144-decision
kind: soft
check: llm
scope: {nodes: [function]}
severity: should-fix
status: experimental
---
Statement: when a value may be None (it is annotated "X | None" or
defaults to None), test it with "is None" / "is not None"; do not detect
None through truthiness ("x or default", "if not x"), which also catches
empty, zero or False.  Truthiness tests of values that cannot be None are
fine.

Question: does the code use "or" or "if not" on a value that may be None,
so that a valid empty, zero or False value is treated as missing?

Bad:
    """Example code for one style rule."""

    from collections.abc import Sequence


    def retag(record: Record, tags: Sequence[str] | None = None) -> None:
        """Sets the tags of record; None keeps its current tags."""
        tags = tags or record.tags
        record.set_tags(tags)

Good:
    """Example code for one style rule."""

    from collections.abc import Sequence


    def retag(record: Record, tags: Sequence[str] | None = None) -> None:
        """Sets the tags of record; None keeps its current tags."""
        if tags is None:
            tags = record.tags
        record.set_tags(tags)
