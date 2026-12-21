---
id: PYG-2.4-minimal-try
source: https://google.github.io/styleguide/pyguide.html#244-decision
kind: soft
check: llm
scope: {nodes: [function]}
severity: should-fix
status: experimental
---
Statement: keep a try block to the statements that can raise the handled
exception; flag a try body that also holds unrelated statements (setup,
logging, follow-up work) that could move before or after the try without
changing what the handler is meant to catch.  A try body of one or two
statements that all belong to the risky operation is fine.

Question: could some statement in the try body move out of it without
changing which failure the except clause is written for?

Bad:
    """Example code for one style rule."""

    from collections.abc import Sequence


    def port_from(fields: Sequence[str]) -> int:
        """Returns the port in the second field, or 8080 if it is invalid."""
        try:
            host = fields[0].strip().lower()
            register_host(host)
            port = int(fields[1])
            log_port(host, port)
        except ValueError:
            return 8080
        return port

Good:
    """Example code for one style rule."""

    from collections.abc import Sequence


    def port_from(fields: Sequence[str]) -> int:
        """Returns the port in the second field, or 8080 if it is invalid."""
        host = fields[0].strip().lower()
        register_host(host)
        try:
            port = int(fields[1])
        except ValueError:
            return 8080
        log_port(host, port)
        return port
