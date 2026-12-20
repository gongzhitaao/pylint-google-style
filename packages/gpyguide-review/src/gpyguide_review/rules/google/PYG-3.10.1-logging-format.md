---
id: PYG-3.10.1-logging-format
source: https://google.github.io/styleguide/pyguide.html#3101-logging
kind: mechanical
check: [W1201, W1202, W1203]
scope: {nodes: [function]}
severity: should-fix
status: enabled
---
Statement: call logging functions with a string literal pattern and the
values as separate arguments, never with an f-string, % or format() result.

Bad:
    """Example code for one style rule."""

    import logging
    import os


    def log_pager() -> None:
        """Logs which pager the user configured."""
        pager = os.getenv("PAGER", default="")
        logging.info(f"Current $PAGER is: {pager}")

Good:
    """Example code for one style rule."""

    import logging
    import os


    def log_pager() -> None:
        """Logs which pager the user configured."""
        pager = os.getenv("PAGER", default="")
        logging.info("Current $PAGER is: %s", pager)
