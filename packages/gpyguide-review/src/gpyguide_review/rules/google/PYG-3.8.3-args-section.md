---
id: PYG-3.8.3-args-section
source: https://google.github.io/styleguide/pyguide.html#383-functions-and-methods
kind: mechanical
check: [W9015, W9017]
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: an Args: section lists every parameter by its name, and only the
function's parameters.

Bad:
    """Example code for one style rule."""

    def connect(host: str, port: int, timeout: float) -> Connection:
        """Opens a connection to a server.

        Args:
            host: The server name.
            port: The TCP port.
            retries: How often to retry.

        Returns:
            The open connection.
        """
        return open_connection(host, port, timeout)

Good:
    """Example code for one style rule."""

    def connect(host: str, port: int, timeout: float) -> Connection:
        """Opens a connection to a server.

        Args:
            host: The server name.
            port: The TCP port.
            timeout: Seconds to wait for the server to answer.

        Returns:
            The open connection.
        """
        return open_connection(host, port, timeout)
