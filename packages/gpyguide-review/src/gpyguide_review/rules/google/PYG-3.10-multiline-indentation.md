---
id: PYG-3.10-multiline-indentation
source: https://google.github.io/styleguide/pyguide.html#310-strings
kind: soft
check: llm
scope: {nodes: [function]}
severity: nit
status: experimental
---
Statement: inside indented code, do not write a multi-line string whose
lines jump back to column 0; use textwrap.dedent() or implicitly
concatenated single-line strings.

Question: does a multi-line string inside an indented block continue at
column 0 instead of using textwrap.dedent() or concatenation?

Bad:
    """Example code for one style rule."""

    def usage() -> str:
        """Returns the help text of the backup command."""
        return """Usage: backup SOURCE DEST
    Copies SOURCE to DEST.
    """

Good:
    """Example code for one style rule."""

    import textwrap


    def usage() -> str:
        """Returns the help text of the backup command."""
        return textwrap.dedent("""\
            Usage: backup SOURCE DEST
            Copies SOURCE to DEST.
            """)
