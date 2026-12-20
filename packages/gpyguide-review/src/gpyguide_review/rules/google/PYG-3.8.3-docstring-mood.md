---
id: PYG-3.8.3-docstring-mood
source: https://google.github.io/styleguide/pyguide.html#383-functions-and-methods
kind: soft
check: llm
scope: {nodes: [function]}
severity: nit
status: experimental
---
Statement: function docstrings in one file use one style throughout, either
descriptive ("Fetches rows.") or imperative ("Fetch rows.").

Question: do the function docstrings of this file mix descriptive
("Fetches") and imperative ("Fetch") summaries?

Bad:
    """Example code for one style rule."""

    def fetch_rows(table: str) -> list[Row]:
        """Fetches all rows of table."""
        return query(table, "SELECT")


    def delete_rows(table: str) -> None:
        """Delete all rows of table."""
        query(table, "DELETE")

Good:
    """Example code for one style rule."""

    def fetch_rows(table: str) -> list[Row]:
        """Fetches all rows of table."""
        return query(table, "SELECT")


    def delete_rows(table: str) -> None:
        """Deletes all rows of table."""
        query(table, "DELETE")
