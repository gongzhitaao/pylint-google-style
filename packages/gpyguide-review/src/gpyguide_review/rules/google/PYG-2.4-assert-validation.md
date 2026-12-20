---
id: PYG-2.4-assert-validation
source: https://google.github.io/styleguide/pyguide.html#244-decision
kind: soft
check: llm
scope: {nodes: [function]}
severity: should-fix
status: experimental
---
Statement: do not use assert to validate arguments or for checks the program
logic depends on, since asserts can be compiled out; raise an exception
instead (asserts in pytest tests are fine).

Question: would removing an assert statement outside a test change what the
code does with bad input?

Bad:
    """Example code for one style rule."""

    def connect(minimum_port: int) -> int:
        """Connects to the first open port at or above minimum_port."""
        assert minimum_port >= 1024, f"Port below 1024: {minimum_port=}"
        return open_next_port(minimum_port)

Good:
    """Example code for one style rule."""

    def connect(minimum_port: int) -> int:
        """Connects to the first open port at or above minimum_port."""
        if minimum_port < 1024:
            raise ValueError(f"Port below 1024: {minimum_port=}")
        return open_next_port(minimum_port)
