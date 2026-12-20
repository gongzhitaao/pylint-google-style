---
id: PYG-3.12-todo-deadline
source: https://google.github.io/styleguide/pyguide.html#312-todo-comments
kind: soft
check: llm
scope: {nodes: [comment]}
severity: nit
status: experimental
---
Statement: a TODO that defers work names a specific date or a specific event
after which it is done, never a vague "later".

Question: does a TODO defer work to an unspecified "later" instead of a
specific date or event?

Bad:
    """Example code for one style rule."""

    import json


    def parse(body: bytes) -> dict[str, str]:
        """Parses a request body sent as JSON or, by old clients, as a form."""
        # TODO(b/42): Remove the form fallback eventually.
        if body.startswith(b"{"):
            return json.loads(body)
        return parse_form(body)

Good:
    """Example code for one style rule."""

    import json


    def parse(body: bytes) -> dict[str, str]:
        """Parses a request body sent as JSON or, by old clients, as a form."""
        # TODO(b/42): Remove the form fallback once all clients send JSON.
        if body.startswith(b"{"):
            return json.loads(body)
        return parse_form(body)
