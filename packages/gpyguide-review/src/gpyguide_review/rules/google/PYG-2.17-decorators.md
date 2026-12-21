---
id: PYG-2.17-decorators
source: https://google.github.io/styleguide/pyguide.html#2174-decision
kind: soft
check: llm
scope: {nodes: [function]}
severity: should-fix
status: experimental
---
Statement: a decorator's docstring says that it is a decorator, and the
decorator itself does no I/O or other work that can fail when it runs at
import time.

Question: does a decorator do I/O or other fallible work when applied, or
does its docstring fail to say that it is a decorator?

Bad:
    """Example code for one style rule."""

    from collections.abc import Callable


    def registered(handler: Callable[[], None]) -> Callable[[], None]:
        """Appends the name of handler to the registry file."""
        with open(REGISTRY_PATH, "a", encoding="utf-8") as registry:
            registry.write(f"{handler.__name__}\n")
        return handler

Good:
    """Example code for one style rule."""

    from collections.abc import Callable

    from myapp import registry


    def registered(handler: Callable[[], None]) -> Callable[[], None]:
        """Decorator that adds handler to the in-memory handler registry."""
        registry.add(handler)
        return handler
