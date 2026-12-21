---
id: PYG-3.16.1-names-to-avoid
source: https://google.github.io/styleguide/pyguide.html#3161-names-to-avoid
kind: soft
check: llm
scope: {nodes: [function, class, module]}
severity: nit
status: experimental
---
Statement: avoid names that needlessly include the variable's type (such as
id_to_name_dict), newly invented __double_underscore__ names, and offensive
terms.

Question: does a name repeat its variable's type, invent a dunder name or
use an offensive term?

Bad:
    """Example code for one style rule."""

    from collections.abc import Iterable


    def owner_lookup(pets: Iterable[Pet]) -> dict[str, str]:
        """Returns a mapping from each pet's name to its owner's name."""
        pet_to_owner_dict = {pet.name: pet.owner for pet in pets}
        return pet_to_owner_dict

Good:
    """Example code for one style rule."""

    from collections.abc import Iterable


    def owner_lookup(pets: Iterable[Pet]) -> dict[str, str]:
        """Returns a mapping from each pet's name to its owner's name."""
        owner_by_pet = {pet.name: pet.owner for pet in pets}
        return owner_by_pet
