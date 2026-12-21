---
id: PYG-3.8.4-attributes-section
source: https://google.github.io/styleguide/pyguide.html#384-classes
kind: mechanical
check: C9037
scope: {nodes: [class]}
severity: nit
status: enabled
---
Statement: a class docstring's Attributes: section documents every public
attribute, in the format of an Args: section.

Bad:
    """Example code for one style rule."""

    class BreakfastOrder:
        """A breakfast order.

        Attributes:
            likes_spam: Whether the order includes spam.
        """

        def __init__(self, likes_spam: bool = False) -> None:
            """Creates an order, with spam if likes_spam."""
            self.likes_spam = likes_spam
            self.eggs = 0

Good:
    """Example code for one style rule."""

    class BreakfastOrder:
        """A breakfast order.

        Attributes:
            likes_spam: Whether the order includes spam.
            eggs: The number of eggs in the order.
        """

        def __init__(self, likes_spam: bool = False) -> None:
            """Creates an order, with spam if likes_spam."""
            self.likes_spam = likes_spam
            self.eggs = 0
