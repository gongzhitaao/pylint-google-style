---
id: PYG-3.8.3-why
source: https://google.github.io/styleguide/pyguide.html#383-functions-and-methods
kind: soft
check: llm
scope: {nodes: [function]}
severity: nit
status: experimental
---
Statement: a docstring says what the function does and any non-obvious why,
not a step-by-step restatement of the code.

Question: could a reader learn something from the docstring that the
signature and body do not already say?

Bad:
    """Example code for one style rule."""

    def fetch(url: str, retries: int) -> bytes:
        """Loops retries times, calls get on url, returns the result."""
        for _ in range(retries):
            try:
                return get(url)
            except TransientError:
                pass
        return get(url)

Good:
    """Example code for one style rule."""

    def fetch(url: str, retries: int) -> bytes:
        """Fetches url, retrying transient errors; get is idempotent."""
        for _ in range(retries):
            try:
                return get(url)
            except TransientError:
                pass
        return get(url)
