---
id: PYG-3.16-naming-convention
source: https://google.github.io/styleguide/pyguide.html#3162-naming-conventions
kind: mechanical
check: C0103
scope: {nodes: [module]}
severity: nit
status: enabled
---
Statement: follow the naming conventions: module_name, ClassName,
function_name, CONSTANT_NAME, local_var_name.

Bad:
    """Example code for one style rule."""

    class http_client:
        """A client that sends HTTP requests."""

Good:
    """Example code for one style rule."""

    class HTTPClient:
        """A client that sends HTTP requests."""
