---
id: PYG-3.10-multiline-quotes
source: https://google.github.io/styleguide/pyguide.html#310-strings
kind: mechanical
check: C9044
scope: {nodes: [module]}
severity: nit
status: enabled
---
Statement: prefer """ to ''' for multi-line strings; ''' is allowed only in
a project that uses ' for regular strings.

Bad:
    """Example code for one style rule."""

    PROGRAM = "backup"
    USAGE = '''Usage: backup SOURCE DEST

    Copies SOURCE to DEST.
    '''

Good:
    """Example code for one style rule."""

    PROGRAM = "backup"
    USAGE = """Usage: backup SOURCE DEST

    Copies SOURCE to DEST.
    """
