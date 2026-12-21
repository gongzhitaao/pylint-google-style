---
id: PYG-3.10-string-formatting
source: https://google.github.io/styleguide/pyguide.html#310-strings
kind: mechanical
check: C9042
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: format strings with an f-string, % or format(), not by joining
pieces with +.

Bad:
    """Example code for one style rule."""

    def score_line(name: str, score: int) -> str:
        """Returns the scoreboard line of name."""
        return "name: " + name + "; score: " + str(score)

Good:
    """Example code for one style rule."""

    def score_line(name: str, score: int) -> str:
        """Returns the scoreboard line of name."""
        return f"name: {name}; score: {score}"
