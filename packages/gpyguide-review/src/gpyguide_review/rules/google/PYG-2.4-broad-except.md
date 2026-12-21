---
id: PYG-2.4-broad-except
source: https://google.github.io/styleguide/pyguide.html#244-decision
kind: mechanical
check: W0718
scope: {nodes: [function]}
severity: should-fix
status: enabled
---
Statement: do not catch Exception unless the handler re-raises it or the
code is an isolation point that records and suppresses errors.

Bad:
    """Example code for one style rule."""

    def parse_ratio(text: str) -> float:
        """Returns text as a float, or 1.0 if it is not a number."""
        try:
            return float(text)
        except Exception:
            return 1.0

Good:
    """Example code for one style rule."""

    def parse_ratio(text: str) -> float:
        """Returns text as a float, or 1.0 if it is not a number."""
        try:
            return float(text)
        except ValueError:
            return 1.0
