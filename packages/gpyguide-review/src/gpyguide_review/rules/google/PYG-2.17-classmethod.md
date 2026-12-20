---
id: PYG-2.17-classmethod
source: https://google.github.io/styleguide/pyguide.html#2174-decision
kind: soft
check: llm
scope: {nodes: [class, function]}
severity: nit
status: experimental
---
Statement: use classmethod only for a named constructor or a class-specific
routine that modifies necessary global state; otherwise write a module-level
function or an instance method.

Question: is a classmethod neither a named constructor nor a routine that
must modify class-wide state?

Bad:
    """Example code for one style rule."""

    class Temperature:
        """A temperature in degrees Celsius."""

        def __init__(self, celsius: float) -> None:
            """Creates a temperature of celsius degrees."""
            self.celsius = celsius

        @classmethod
        def is_freezing(cls, celsius: float) -> bool:
            """Returns whether water freezes at celsius degrees."""
            return celsius <= 0

Good:
    """Example code for one style rule."""

    class Temperature:
        """A temperature in degrees Celsius."""

        def __init__(self, celsius: float) -> None:
            """Creates a temperature of celsius degrees."""
            self.celsius = celsius


    def is_freezing(celsius: float) -> bool:
        """Returns whether water freezes at celsius degrees."""
        return celsius <= 0
