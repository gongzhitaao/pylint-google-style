---
id: PYG-2.13-trivial-property
source: https://google.github.io/styleguide/pyguide.html#2134-decision
kind: mechanical
check: C9012
scope: {nodes: [class]}
severity: nit
status: enabled
---
Statement: do not wrap an internal attribute in a property and setter that
only get and set it; make the attribute public instead.

Bad:
    """Example code for one style rule."""

    class Account:
        """A bank account."""

        def __init__(self, owner: str) -> None:
            """Opens an account for owner."""
            self._owner = owner

        @property
        def owner(self) -> str:
            """The name of the account holder."""
            return self._owner

        @owner.setter
        def owner(self, value: str) -> None:
            """Sets the name of the account holder."""
            self._owner = value

Good:
    """Example code for one style rule."""

    class Account:
        """A bank account.

        Attributes:
            owner: The name of the account holder.
        """

        def __init__(self, owner: str) -> None:
            """Opens an account for owner."""
            self.owner = owner
