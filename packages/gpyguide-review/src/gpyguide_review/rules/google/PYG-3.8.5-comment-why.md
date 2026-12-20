---
id: PYG-3.8.5-comment-why
source: https://google.github.io/styleguide/pyguide.html#385-block-and-inline-comments
kind: soft
check: llm
scope: {nodes: [comment]}
severity: nit
status: experimental
---
Statement: comments explain tricky or non-obvious code; they never describe
what the code plainly does.

Question: does the comment tell a reader who knows Python something the code
itself does not?

Bad:
    """Example code for one style rule."""

    def is_power_of_two(number: int) -> bool:
        """Returns whether number is a power of two."""
        # Check if number and number minus one is zero.
        return number & (number - 1) == 0

Good:
    """Example code for one style rule."""

    def is_power_of_two(number: int) -> bool:
        """Returns whether number is a power of two."""
        # A power of two has one set bit, which number - 1 clears.
        return number & (number - 1) == 0
