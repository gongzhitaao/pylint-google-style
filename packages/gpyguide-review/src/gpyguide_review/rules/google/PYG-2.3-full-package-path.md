---
id: PYG-2.3-full-package-path
source: https://google.github.io/styleguide/pyguide.html#233-decision
kind: soft
check: llm
scope: {nodes: [import]}
severity: should-fix
status: experimental
---
Statement: import each module of the project by its full package path; a
bare "import x" of a module that sits next to this file depends on sys.path.

Question: does an import name a module of this project without its full
package path, relying on the script's directory being on sys.path?

Bad:
    """Companion lookups; this file lives in doctor/who/ next to jodie.py."""

    import jodie


    def companion() -> str:
        """Returns the name of the current companion."""
        return jodie.NAME

Good:
    """Companion lookups; this file lives in doctor/who/ next to jodie.py."""

    from doctor.who import jodie


    def companion() -> str:
        """Returns the name of the current companion."""
        return jodie.NAME
