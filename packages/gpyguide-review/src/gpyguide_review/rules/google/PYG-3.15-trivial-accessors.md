---
id: PYG-3.15-trivial-accessors
source: https://google.github.io/styleguide/pyguide.html#315-getters-and-setters
kind: mechanical
check: C9013
scope: {nodes: [class]}
severity: nit
status: enabled
---
Statement: do not write getter and setter methods that only read and write
an internal attribute; make the attribute public instead.

Bad:
    """Example code for one style rule."""

    class Player:
        """A player in the game."""

        def __init__(self, name: str) -> None:
            """Creates a player called name."""
            self._name = name

        def get_name(self) -> str:
            """Returns the name of the player."""
            return self._name

        def set_name(self, name: str) -> None:
            """Renames the player."""
            self._name = name

Good:
    """Example code for one style rule."""

    class Player:
        """A player in the game.

        Attributes:
            name: The name shown to other players.
        """

        def __init__(self, name: str) -> None:
            """Creates a player called name."""
            self.name = name
