---
id: PYG-3.16.2-acronyms
source: https://google.github.io/styleguide/pyguide.html#3162-naming-conventions
kind: soft
check: llm
scope: {nodes: [class]}
severity: nit
status: experimental
---
Statement: write acronyms in CapWords names in capitals: HTTPServerError,
not HttpServerError.

Question: does a CapWords name write an acronym such as HTTP, URL or ID in
mixed case?

Bad:
    """Example code for one style rule."""

    class HttpServerError(Exception):
        """The HTTP server answered with an error status."""

Good:
    """Example code for one style rule."""

    class HTTPServerError(Exception):
        """The HTTP server answered with an error status."""
