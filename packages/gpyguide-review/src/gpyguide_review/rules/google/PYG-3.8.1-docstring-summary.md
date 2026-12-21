---
id: PYG-3.8.1-docstring-summary
source: https://google.github.io/styleguide/pyguide.html#381-docstrings
kind: mechanical
check: [C0199, C9032]
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: a docstring starts with a one-line summary ending in a period,
question mark or exclamation point, followed by a blank line if more text
follows.

Bad:
    """Example code for one style rule."""

    def fetch_rows(table: str) -> list[str]:
        """Fetches the rows of table from the database
        and decodes them as strings.
        """
        return [row.decode() for row in query(table)]

Good:
    """Example code for one style rule."""

    def fetch_rows(table: str) -> list[str]:
        """Fetches the rows of table, decoded as strings.

        The rows come from the primary database, never from a replica.
        """
        return [row.decode() for row in query(table)]
