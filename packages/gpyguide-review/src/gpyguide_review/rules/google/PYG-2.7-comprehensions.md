---
id: PYG-2.7-comprehensions
source: https://google.github.io/styleguide/pyguide.html#274-decision
kind: mechanical
check: C9006
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: a comprehension or generator expression has at most one for
clause and at most one filter expression; write a loop for anything more.

Bad:
    """Example code for one style rule."""

    def off_diagonal(size: int) -> list[tuple[int, int]]:
        """Returns the cells of a size x size grid that are off the diagonal."""
        return [(x, y) for x in range(size) for y in range(size) if x != y]

Good:
    """Example code for one style rule."""

    def off_diagonal(size: int) -> list[tuple[int, int]]:
        """Returns the cells of a size x size grid that are off the diagonal."""
        cells = []
        for x in range(size):
            for y in range(size):
                if x != y:
                    cells.append((x, y))
        return cells
