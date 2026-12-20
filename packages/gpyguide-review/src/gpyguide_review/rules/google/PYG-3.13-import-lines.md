---
id: PYG-3.13-import-lines
source: https://google.github.io/styleguide/pyguide.html#313-imports-formatting
kind: mechanical
check: [C0410, C9047]
scope: {nodes: [import]}
severity: nit
status: enabled
---
Statement: put each import on its own line; only typing and collections.abc
imports may name several symbols on one line.

Bad:
    """Example code for one style rule."""

    import os, sys


    def script_dir() -> str:
        """Returns the directory of the running script."""
        return os.path.dirname(sys.argv[0])

Good:
    """Example code for one style rule."""

    import os
    import sys


    def script_dir() -> str:
        """Returns the directory of the running script."""
        return os.path.dirname(sys.argv[0])
