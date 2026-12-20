---
id: PYG-2.2-absolute-imports
source: https://google.github.io/styleguide/pyguide.html#224-decision
kind: mechanical
check: C9002
scope: {nodes: [import]}
severity: should-fix
status: enabled
---
Statement: do not use relative names in imports; import every module by its
full package name, even in the same package.

Bad:
    from . import sibling

Good:
    from mypackage import sibling
