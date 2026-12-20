---
id: PYG-3.13-import-order
source: https://google.github.io/styleguide/pyguide.html#313-imports-formatting
kind: mechanical
check: [C0411, C0412, C9046]
scope: {nodes: [import]}
severity: nit
status: enabled
---
Statement: group imports from most to least generic (__future__, standard
library, third party, own code) and sort each group lexicographically by
full module path, ignoring case.

Bad:
    """Example code for one style rule."""

    import sys
    import collections


    def count_args() -> collections.Counter[str]:
        """Counts how often each command-line argument was given."""
        return collections.Counter(sys.argv[1:])

Good:
    """Example code for one style rule."""

    import collections
    import sys


    def count_args() -> collections.Counter[str]:
        """Counts how often each command-line argument was given."""
        return collections.Counter(sys.argv[1:])
