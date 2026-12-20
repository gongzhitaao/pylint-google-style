---
id: PYG-3.2-line-length
source: https://google.github.io/styleguide/pyguide.html#32-line-length
kind: mechanical
check: C0301
scope: {nodes: [module]}
severity: nit
status: enabled
---
Statement: lines are at most 80 characters long, except long imports, URLs
in comments and pylint disable comments.

Bad:
    """Example code for one style rule."""

    def greeting(name: str) -> str:
        """Returns the greeting shown to name on the home page."""
        return f"Welcome back, {name}! Here is what changed since your last visit today."

Good:
    """Example code for one style rule."""

    def greeting(name: str) -> str:
        """Returns the greeting shown to name on the home page."""
        message = (
            f"Welcome back, {name}! Here is what changed since your last "
            "visit today."
        )
        return message
