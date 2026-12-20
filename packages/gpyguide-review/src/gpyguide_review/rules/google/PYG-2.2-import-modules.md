---
id: PYG-2.2-import-modules
source: https://google.github.io/styleguide/pyguide.html#22-imports
kind: mechanical
check: [C9001, C9003]
scope: {nodes: [import]}
severity: should-fix
status: enabled
---
Statement: use import statements for packages and modules only, not for
individual types, classes, or functions (typing modules are exempt).

Bad:
    from os.path import join

Good:
    from os import path
