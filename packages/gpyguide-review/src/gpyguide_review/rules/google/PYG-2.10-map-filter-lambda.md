---
id: PYG-2.10-map-filter-lambda
source: https://google.github.io/styleguide/pyguide.html#210-lambda-functions
kind: mechanical
check: C9010
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: prefer a comprehension or generator expression over map() or
filter() with a lambda.

Bad:
    """Example code for one style rule."""

    from collections.abc import Iterable


    def shout(words: Iterable[str]) -> list[str]:
        """Returns words in upper case."""
        return list(map(lambda word: word.upper(), words))

Good:
    """Example code for one style rule."""

    from collections.abc import Iterable


    def shout(words: Iterable[str]) -> list[str]:
        """Returns words in upper case."""
        return [word.upper() for word in words]
