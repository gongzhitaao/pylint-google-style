---
id: PYG-2.8-default-iterators
source: https://google.github.io/styleguide/pyguide.html#284-decision
kind: mechanical
check: C9007
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: use the default iterators and operators of containers and files
(for key in adict, if key in adict, for line in afile) rather than methods
that return lists such as keys() or readlines().

Bad:
    """Example code for one style rule."""

    from collections.abc import Mapping


    def print_ages(ages: Mapping[str, int]) -> None:
        """Prints one line per person with their age."""
        for name in ages.keys():
            print(name, ages[name])

Good:
    """Example code for one style rule."""

    from collections.abc import Mapping


    def print_ages(ages: Mapping[str, int]) -> None:
        """Prints one line per person with their age."""
        for name, age in ages.items():
            print(name, age)
