---
id: PYG-3.19.15-generic-parameters
source: https://google.github.io/styleguide/pyguide.html#31915-generics
kind: mechanical
check: C9022
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: give generic types their type parameters in annotations
(Sequence[int], not Sequence); a missing parameter silently means Any.

Bad:
    """Example code for one style rule."""

    from collections.abc import Mapping, Sequence


    def names(employee_ids: Sequence) -> Mapping:
        """Returns a mapping from employee ID to employee name."""
        return {employee: lookup_name(employee) for employee in employee_ids}

Good:
    """Example code for one style rule."""

    from collections.abc import Mapping, Sequence


    def names(employee_ids: Sequence[int]) -> Mapping[int, str]:
        """Returns a mapping from employee ID to employee name."""
        return {employee: lookup_name(employee) for employee in employee_ids}
