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
    def check_probability(p):
        """Raises if p is not a probability."""
        if p < 0 or p > 1:
            raise ValueError("Something went wrong")

Good:
    def check_probability(p):
        """Raises if p is not a probability."""
        if not 0 <= p <= 1:
            raise ValueError(f"Not a probability: {p=}")
