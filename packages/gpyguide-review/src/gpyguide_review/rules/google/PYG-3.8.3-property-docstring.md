---
id: PYG-3.8.3-property-docstring
source: https://google.github.io/styleguide/pyguide.html#383-functions-and-methods
kind: mechanical
check: C9035
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: a property's docstring describes the attribute ("The Bigtable
path."), not the getter ("Returns the Bigtable path.").

Bad:
    """Example code for one style rule."""

    class Table:
        """A Bigtable table."""

        def __init__(self, path: str) -> None:
            """Opens the table at path."""
            self._path = path

        @property
        def path(self) -> str:
            """Returns the Bigtable path."""
            return self._path

Good:
    """Example code for one style rule."""

    class Table:
        """A Bigtable table."""

        def __init__(self, path: str) -> None:
            """Opens the table at path."""
            self._path = path

        @property
        def path(self) -> str:
            """The Bigtable path."""
            return self._path
