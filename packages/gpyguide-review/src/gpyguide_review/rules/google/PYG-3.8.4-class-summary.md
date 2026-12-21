---
id: PYG-3.8.4-class-summary
source: https://google.github.io/styleguide/pyguide.html#384-classes
kind: mechanical
check: C9038
scope: {nodes: [class]}
severity: nit
status: enabled
---
Statement: a class docstring's summary says what an instance represents,
without "Class that ..." for classes or "Raised when ..." for exceptions.

Bad:
    """Example code for one style rule."""

    class CheeseShopAddress:
        """Class that describes the address of a cheese shop."""

Good:
    """Example code for one style rule."""

    class CheeseShopAddress:
        """The address of a cheese shop."""
