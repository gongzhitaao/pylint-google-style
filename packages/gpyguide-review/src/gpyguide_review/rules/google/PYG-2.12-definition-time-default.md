---
id: PYG-2.12-definition-time-default
source: https://google.github.io/styleguide/pyguide.html#2124-decision
kind: soft
check: llm
scope: {nodes: [function]}
severity: should-fix
status: experimental
---
Statement: a default value is not computed from time, flags, configuration
or other state when the function is defined; default to None and compute the
value in the body.

Question: is a default value an expression evaluated once at definition time
whose value the caller would expect to be fresh on each call?

Bad:
    """Example code for one style rule."""

    import time


    def log_event(name: str, timestamp: float = time.time()) -> None:
        """Records that name happened at timestamp, by default now."""
        write_event(name, timestamp)

Good:
    """Example code for one style rule."""

    import time


    def log_event(name: str, timestamp: float | None = None) -> None:
        """Records that name happened at timestamp, by default now."""
        if timestamp is None:
            timestamp = time.time()
        write_event(name, timestamp)
