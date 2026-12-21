---
id: PYG-3.16.5-math-notation
source: https://google.github.io/styleguide/pyguide.html#3165-mathematical-notation
kind: soft
check: llm
scope: {nodes: [function]}
severity: nit
status: experimental
---
Statement: short names that follow a paper's or algorithm's notation are
fine only when a comment or docstring cites the source of the notation.

Question: does the code use single-letter mathematical names without citing
the paper or algorithm whose notation they follow?

Bad:
    """Example code for one style rule."""

    def kalman_gain(covariance: float, noise: float) -> float:
        """Returns the Kalman gain of one scalar measurement."""
        p = covariance
        r = noise
        return p / (p + r)

Good:
    """Example code for one style rule."""

    def kalman_gain(covariance: float, noise: float) -> float:
        """Returns the Kalman gain of one scalar measurement.

        Names follow https://en.wikipedia.org/wiki/Kalman_filter (P and R).
        """
        p = covariance
        r = noise
        return p / (p + r)
