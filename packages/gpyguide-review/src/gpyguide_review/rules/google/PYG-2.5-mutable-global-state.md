---
id: PYG-2.5-mutable-global-state
source: https://google.github.io/styleguide/pyguide.html#254-decision
kind: soft
check: llm
scope: {nodes: [module]}
severity: should-fix
status: experimental
---
Statement: avoid mutable module-level state; where it is truly needed, give
it an internal name with a leading underscore and a comment explaining why
it exists.

Question: does the code mutate module-level state that is public or has no
comment explaining why it must be global?

Bad:
    """Example code for one style rule."""

    seen_users = set()


    def record_visit(user_id: str) -> bool:
        """Records a visit; returns whether user_id visited before."""
        visited = user_id in seen_users
        seen_users.add(user_id)
        return visited

Good:
    """Example code for one style rule."""

    # Visits are deduplicated per process only; the set is never persisted.
    _seen_users: set[str] = set()


    def record_visit(user_id: str) -> bool:
        """Records a visit; returns whether user_id visited before."""
        visited = user_id in _seen_users
        _seen_users.add(user_id)
        return visited
