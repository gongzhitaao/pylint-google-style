---
id: PYG-3.5-blank-lines
source: https://google.github.io/styleguide/pyguide.html#35-blank-lines
kind: mechanical
check: C9026
scope: {nodes: [module]}
severity: nit
status: enabled
---
Statement: use two blank lines between top-level definitions, one between
methods and after a class docstring, and none right after a def line.

Bad:
    """Example code for one style rule."""

    def first_name(full_name: str) -> str:
        """Returns the first word of full_name."""
        return full_name.split()[0]

    def last_name(full_name: str) -> str:
        """Returns the last word of full_name."""
        return full_name.split()[-1]

Good:
    """Example code for one style rule."""

    def first_name(full_name: str) -> str:
        """Returns the first word of full_name."""
        return full_name.split()[0]


    def last_name(full_name: str) -> str:
        """Returns the last word of full_name."""
        return full_name.split()[-1]
