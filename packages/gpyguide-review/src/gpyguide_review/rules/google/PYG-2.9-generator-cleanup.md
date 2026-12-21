---
id: PYG-2.9-generator-cleanup
source: https://google.github.io/styleguide/pyguide.html#294-decision
kind: soft
check: llm
scope: {nodes: [function]}
severity: should-fix
status: experimental
---
Statement: a generator that acquires an expensive resource (file,
connection, lock) releases it even when the caller stops iterating early,
e.g. with a with statement or try/finally around the yields.

Question: if the caller stops iterating early, is every resource the
generator acquired still released?

Bad:
    """Example code for one style rule."""

    from collections.abc import Iterator
    import sqlite3


    def user_rows(database: str) -> Iterator[tuple[str, ...]]:
        """Yields the rows of the users table."""
        connection = sqlite3.connect(database)
        for row in connection.execute("SELECT * FROM users"):
            yield row
        connection.close()

Good:
    """Example code for one style rule."""

    from collections.abc import Iterator
    import contextlib
    import sqlite3


    def user_rows(database: str) -> Iterator[tuple[str, ...]]:
        """Yields the rows of the users table."""
        with contextlib.closing(sqlite3.connect(database)) as connection:
            yield from connection.execute("SELECT * FROM users")
