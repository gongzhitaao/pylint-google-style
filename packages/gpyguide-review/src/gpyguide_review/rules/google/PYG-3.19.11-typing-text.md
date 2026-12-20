---
id: PYG-3.19.11-typing-text
source: https://google.github.io/styleguide/pyguide.html#31911-string-types
kind: mechanical
check: C9021
scope: {nodes: [import]}
severity: nit
status: enabled
---
Statement: use str for text, not typing.Text.

Bad:
    """Example code for one style rule."""

    from typing import Text


    def shout(message: Text) -> Text:
        """Returns message in upper case."""
        return message.upper()

Good:
    """Example code for one style rule."""

    def shout(message: str) -> str:
        """Returns message in upper case."""
        return message.upper()
