---
id: PYG-3.12-todo-format
source: https://google.github.io/styleguide/pyguide.html#312-todo-comments
kind: mechanical
check: C9040
scope: {nodes: [comment]}
severity: nit
status: enabled
---
Statement: a TODO comment is written TODO(link): explanation, with a link to
an issue rather than a person as the context.

Bad:
    """Example code for one style rule."""

    def connect(host: str) -> Connection:
        """Opens a new connection to host."""
        # TODO: Reuse connections from a pool.
        return Connection(host)

Good:
    """Example code for one style rule."""

    def connect(host: str) -> Connection:
        """Opens a new connection to host."""
        # TODO(b/4521): Reuse connections from a pool.
        return Connection(host)
