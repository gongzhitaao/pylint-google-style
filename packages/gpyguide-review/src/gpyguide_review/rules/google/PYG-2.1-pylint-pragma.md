---
id: PYG-2.1-pylint-pragma
source: https://google.github.io/styleguide/pyguide.html#214-decision
kind: mechanical
check: I0022
scope: {nodes: [comment]}
severity: nit
status: enabled
---
Statement: suppress pylint warnings with "pylint: disable", not the
deprecated "pylint: disable-msg" form.

Bad:
    """Example code for one style rule."""

    class Handler:
        """Handles WSGI requests."""

        def do_PUT(self) -> None:  # WSGI name, so pylint: disable-msg=invalid-name
            """Stores the request body."""
            self.store(self.body)

Good:
    """Example code for one style rule."""

    class Handler:
        """Handles WSGI requests."""

        def do_PUT(self) -> None:  # WSGI name, so pylint: disable=invalid-name
            """Stores the request body."""
            self.store(self.body)
