---
id: PYG-2.9-yields-docstring
source: https://google.github.io/styleguide/pyguide.html#294-decision
kind: mechanical
check: C9034
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: a generator's docstring documents what next() returns in a
Yields: section, not a Returns: section.

Bad:
    """Example code for one style rule."""

    from collections.abc import Iterator


    def chunks(data: bytes, size: int) -> Iterator[bytes]:
        """Splits data into pieces.

        Args:
            data: The bytes to split.
            size: The length of every piece but the last.

        Returns:
            The next piece of data.
        """
        for start in range(0, len(data), size):
            yield data[start:start + size]

Good:
    """Example code for one style rule."""

    from collections.abc import Iterator


    def chunks(data: bytes, size: int) -> Iterator[bytes]:
        """Splits data into pieces.

        Args:
            data: The bytes to split.
            size: The length of every piece but the last.

        Yields:
            The next piece of data.
        """
        for start in range(0, len(data), size):
            yield data[start:start + size]
