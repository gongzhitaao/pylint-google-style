---
id: PYG-3.10-quote-consistency
source: https://google.github.io/styleguide/pyguide.html#310-strings
kind: mechanical
check: W1405
scope: {nodes: [module]}
severity: nit
status: enabled
---
Statement: use one quote character for strings throughout a file, switching
only to avoid backslash-escaping a quote.

Bad:
    """Example code for one style rule."""

    def warning(user: str) -> str:
        """Returns the warning shown before user runs a command."""
        if user == 'root':
            return "Root may delete anything."
        return 'Be careful.'

Good:
    """Example code for one style rule."""

    def warning(user: str) -> str:
        """Returns the warning shown before user runs a command."""
        if user == "root":
            return "Root may delete anything."
        return "Be careful."
