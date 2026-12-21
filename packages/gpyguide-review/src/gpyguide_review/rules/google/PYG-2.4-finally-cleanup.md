---
id: PYG-2.4-finally-cleanup
source: https://google.github.io/styleguide/pyguide.html#244-decision
kind: soft
check: llm
scope: {nodes: [function]}
severity: should-fix
status: experimental
---
Statement: put cleanup that must run whether or not an exception is raised
in a finally clause (or a with statement), not copied onto each exit path.

Question: is cleanup code repeated on the normal and the exception path
instead of living in a finally clause or a with statement?

Bad:
    """Example code for one style rule."""

    def send(connection: Connection, payload: bytes) -> None:
        """Sends payload, then closes the connection."""
        try:
            connection.write(payload)
        except OSError:
            connection.close()
            raise
        connection.close()

Good:
    """Example code for one style rule."""

    def send(connection: Connection, payload: bytes) -> None:
        """Sends payload, then closes the connection."""
        try:
            connection.write(payload)
        finally:
            connection.close()
