---
id: PYG-2.4-exception-names
source: https://google.github.io/styleguide/pyguide.html#244-decision
kind: mechanical
check: C9004
scope: {nodes: [class]}
severity: nit
status: enabled
---
Statement: a custom exception class inherits from an existing exception
class and its name ends in Error.

Bad:
    """Example code for one style rule."""

    class StorageFailure(Exception):
        """A write to the storage backend did not complete."""

Good:
    """Example code for one style rule."""

    class StorageError(Exception):
        """A write to the storage backend did not complete."""
