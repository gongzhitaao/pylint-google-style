---
id: PYG-3.16.2-name-mangling
source: https://google.github.io/styleguide/pyguide.html#3162-naming-conventions
kind: mechanical
check: C9049
scope: {nodes: [class]}
severity: nit
status: enabled
---
Statement: mark internal attributes and methods with a single leading
underscore, not a double one that triggers name mangling.

Bad:
    """Example code for one style rule."""

    class EventCounter:
        """Counts events."""

        def __init__(self) -> None:
            """Starts counting at zero."""
            self.__count = 0

        def increment(self) -> int:
            """Counts one more event and returns the new total."""
            self.__count += 1
            return self.__count

Good:
    """Example code for one style rule."""

    class EventCounter:
        """Counts events."""

        def __init__(self) -> None:
            """Starts counting at zero."""
            self._count = 0

        def increment(self) -> int:
            """Counts one more event and returns the new total."""
            self._count += 1
            return self._count
