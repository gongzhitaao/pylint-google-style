---
id: PYG-3.13-import-position
source: https://google.github.io/styleguide/pyguide.html#313-imports-formatting
kind: mechanical
check: C0413
scope: {nodes: [import]}
severity: nit
status: enabled
---
Statement: put imports at the top of the file, after the module docstring
and before module globals and constants.

Bad:
    """Example code for one style rule."""

    DEFAULT_ENCODING = "utf-8"

    import locale


    def encoding() -> str:
        """Returns the preferred encoding of this machine, or the default."""
        return locale.getpreferredencoding() or DEFAULT_ENCODING

Good:
    """Example code for one style rule."""

    import locale

    DEFAULT_ENCODING = "utf-8"


    def encoding() -> str:
        """Returns the preferred encoding of this machine, or the default."""
        return locale.getpreferredencoding() or DEFAULT_ENCODING
