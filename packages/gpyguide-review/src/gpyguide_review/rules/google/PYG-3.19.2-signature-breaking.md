---
id: PYG-3.19.2-signature-breaking
source: https://google.github.io/styleguide/pyguide.html#3192-line-breaking
kind: soft
check: llm
scope: {nodes: [function]}
severity: nit
status: experimental
---
Statement: when a signature does not fit on one line, put each parameter on
its own line indented 4 spaces and the closing parenthesis with the return
type on a line aligned with def.

Question: is a wrapped signature broken other than one parameter per line
with the closing parenthesis aligned with def?

Bad:
    """Example code for one style rule."""

    def fetch_users(user_service_url: str,
                    results_per_page: int,
                    include_inactive: bool,
                   ) -> list[User]:
        """Returns the first page of users from the user service."""
        return get_users(user_service_url, results_per_page, include_inactive)

Good:
    """Example code for one style rule."""

    def fetch_users(
        user_service_url: str,
        results_per_page: int,
        include_inactive: bool,
    ) -> list[User]:
        """Returns the first page of users from the user service."""
        return get_users(user_service_url, results_per_page, include_inactive)
