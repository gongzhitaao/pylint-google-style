---
id: PYG-3.19.5-implicit-optional
source: https://google.github.io/styleguide/pyguide.html#3195-nonetype
kind: mechanical
check: C9017
scope: {nodes: [function]}
severity: should-fix
status: enabled
---
Statement: a parameter that can be None says so in its annotation (str |
None); a default of None does not make the type implicitly optional.

Bad:
    """Example code for one style rule."""

    def greet(name: str = None) -> str:
        """Returns a greeting for name, or for a stranger."""
        if name is None:
            return "Hello, stranger."
        return f"Hello, {name}."

Good:
    """Example code for one style rule."""

    def greet(name: str | None = None) -> str:
        """Returns a greeting for name, or for a stranger."""
        if name is None:
            return "Hello, stranger."
        return f"Hello, {name}."
