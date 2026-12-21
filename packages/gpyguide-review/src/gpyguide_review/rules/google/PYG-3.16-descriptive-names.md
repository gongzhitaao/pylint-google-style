---
id: PYG-3.16-descriptive-names
source: https://google.github.io/styleguide/pyguide.html#316-naming
kind: soft
check: llm
scope: {nodes: [function, class, module]}
severity: nit
status: experimental
---
Statement: names are descriptive: they say what a value is or what a
function does, and avoid abbreviations that are ambiguous or unfamiliar to
readers outside the project (short names that follow cited mathematical
notation are fine).

Question: would a reader new to this project know what the name refers to
without reading its definition?

Bad:
    """Example code for one style rule."""

    from collections.abc import Iterable


    def proc(tm: str, lst: Iterable[User]) -> list[User]:
        """Returns the users in lst whose team is tm."""
        return [usr for usr in lst if usr.team == tm]

Good:
    """Example code for one style rule."""

    from collections.abc import Iterable


    def members_of(team: str, users: Iterable[User]) -> list[User]:
        """Returns the users that belong to team."""
        return [user for user in users if user.team == team]
