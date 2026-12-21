---
id: PYG-2.11-conditional-expressions
source: https://google.github.io/styleguide/pyguide.html#2114-decision
kind: mechanical
check: C9011
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: each part of a conditional expression (value, condition,
alternative) fits on one line, and a wrapped one breaks before "if" and
"else", never after; use an if statement for anything more complicated.

Bad:
    """Example code for one style rule."""

    def verdict(score: float) -> str:
        """Returns the review verdict for score."""
        label = ("pass" if score >= PASSING_SCORE else
                 "fail")
        return label

Good:
    """Example code for one style rule."""

    def verdict(score: float) -> str:
        """Returns the review verdict for score."""
        label = "pass" if score >= PASSING_SCORE else "fail"
        return label
