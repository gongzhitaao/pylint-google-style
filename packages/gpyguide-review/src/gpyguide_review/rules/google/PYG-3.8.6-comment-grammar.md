---
id: PYG-3.8.6-comment-grammar
source: https://google.github.io/styleguide/pyguide.html#386-punctuation-spelling-and-grammar
kind: soft
check: llm
scope: {nodes: [comment]}
severity: nit
status: experimental
---
Statement: comments read like narrative text, with proper capitalization,
punctuation and spelling.

Question: does a comment have spelling mistakes, missing capitalization or
missing punctuation that make it harder to read?

Bad:
    """Example code for one style rule."""

    def retry_delay(attempt: int) -> float:
        """Returns the seconds to wait before retry number attempt."""
        # dealy doubles every time so we dont hammer the server
        return 0.5 * 2**attempt

Good:
    """Example code for one style rule."""

    def retry_delay(attempt: int) -> float:
        """Returns the seconds to wait before retry number attempt."""
        # The delay doubles with each attempt so we do not overload the server.
        return 0.5 * 2**attempt
