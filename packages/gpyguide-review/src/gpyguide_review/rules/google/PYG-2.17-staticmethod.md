---
id: PYG-2.17-staticmethod
source: https://google.github.io/styleguide/pyguide.html#2174-decision
kind: mechanical
check: C9015
scope: {nodes: [class]}
severity: should-fix
status: enabled
---
Statement: never use staticmethod unless an existing library API forces it;
write a module-level function instead.

Bad:
    """Example code for one style rule."""

    class Invoice:
        """An invoice for one customer order."""

        @staticmethod
        def parse_total(text: str) -> float:
            """Returns the amount written in text, such as "$12.50"."""
            return float(text.removeprefix("$"))

Good:
    """Example code for one style rule."""

    class Invoice:
        """An invoice for one customer order."""


    def parse_total(text: str) -> float:
        """Returns the amount written in text, such as "$12.50"."""
        return float(text.removeprefix("$"))
