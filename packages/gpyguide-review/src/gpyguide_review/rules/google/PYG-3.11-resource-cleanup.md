---
id: PYG-3.11-resource-cleanup
source: https://google.github.io/styleguide/pyguide.html#311-files-sockets-and-similar-stateful-resources
kind: mechanical
check: C9045
scope: {nodes: [function]}
severity: should-fix
status: enabled
---
Statement: close files explicitly when done with them, preferably with a
with statement.

Bad:
    """Example code for one style rule."""

    def read_config(path: str) -> str:
        """Returns the text of the config file at path."""
        return open(path, encoding="utf-8").read()

Good:
    """Example code for one style rule."""

    def read_config(path: str) -> str:
        """Returns the text of the config file at path."""
        with open(path, encoding="utf-8") as config:
            return config.read()
