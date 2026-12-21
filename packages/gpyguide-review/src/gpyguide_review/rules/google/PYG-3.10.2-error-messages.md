---
id: PYG-3.10.2-error-messages
source: https://google.github.io/styleguide/pyguide.html#3102-error-messages
kind: soft
check: llm
scope: {nodes: [raise]}
severity: should-fix
status: experimental
---
Statement: error messages precisely match the actual error condition, mark
interpolated values clearly, and are easy to grep.

Question: does the message say exactly what went wrong and which value
caused it?

Bad:
    """Example code for one style rule."""

    def check_probability(probability: float) -> None:
        """Raises ValueError unless probability is between 0 and 1."""
        if not 0 <= probability <= 1:
            raise ValueError("Something went wrong")

Good:
    """Example code for one style rule."""

    def check_probability(probability: float) -> None:
        """Raises ValueError unless probability is between 0 and 1."""
        if not 0 <= probability <= 1:
            raise ValueError(f"Not a probability: {probability=}")
