---
id: PYG-3.19.8-type-comments
source: https://google.github.io/styleguide/pyguide.html#3198-typing-variables
kind: mechanical
check: C9041
scope: {nodes: [comment]}
severity: nit
status: enabled
---
Statement: annotate variables with an annotated assignment, not a "# type:"
comment.

Bad:
    """Example code for one style rule."""

    def wait_for_server() -> None:
        """Waits until the server answers or the configured timeout passes."""
        timeout = load_timeout()  # type: float
        poll_server(timeout)

Good:
    """Example code for one style rule."""

    def wait_for_server() -> None:
        """Waits until the server answers or the configured timeout passes."""
        timeout: float = load_timeout()
        poll_server(timeout)
