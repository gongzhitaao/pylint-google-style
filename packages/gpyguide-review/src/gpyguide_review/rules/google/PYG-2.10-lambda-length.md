---
id: PYG-2.10-lambda-length
source: https://google.github.io/styleguide/pyguide.html#2104-decision
kind: mechanical
check: C9008
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: a lambda fits on one line; if its body spans lines, define a
regular function instead.

Bad:
    """Example code for one style rule."""

    from collections.abc import Iterable


    def by_activity(users: Iterable[User]) -> list[User]:
        """Returns users ordered by last login, then by name."""
        return sorted(
            users,
            key=lambda user: (
                user.last_login,
                user.name.lower(),
            ),
        )

Good:
    """Example code for one style rule."""

    from collections.abc import Iterable


    def _activity_key(user: User) -> tuple[float, str]:
        """Returns the sort key of user: last login, then name."""
        return user.last_login, user.name.lower()


    def by_activity(users: Iterable[User]) -> list[User]:
        """Returns users ordered by last login, then by name."""
        return sorted(users, key=_activity_key)
