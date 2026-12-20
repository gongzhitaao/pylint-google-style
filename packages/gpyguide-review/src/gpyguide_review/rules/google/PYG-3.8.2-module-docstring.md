---
id: PYG-3.8.2-module-docstring
source: https://google.github.io/styleguide/pyguide.html#382-modules
kind: mechanical
check: C0114
scope: {nodes: [module]}
severity: nit
status: enabled
---
Statement: every module starts with a docstring describing its contents and
usage.

Bad:
    from os import path


    def home() -> str:
        """Returns the home directory of the current user."""
        return path.expanduser("~")

Good:
    """Locations of per-user files."""

    from os import path


    def home() -> str:
        """Returns the home directory of the current user."""
        return path.expanduser("~")
