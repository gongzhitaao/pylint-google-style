---
id: PYG-2.4-bare-except
source: https://google.github.io/styleguide/pyguide.html#244-decision
kind: mechanical
check: W0702
scope: {nodes: [function]}
severity: should-fix
status: enabled
---
Statement: never use catch-all except: statements; catch the specific
exceptions the code can handle.

Bad:
    def parse_port(text):
        """Returns text as a port number, or 0."""
        try:
            return int(text)
        except:
            return 0

Good:
    def parse_port(text):
        """Returns text as a port number, or 0."""
        try:
            return int(text)
        except ValueError:
            return 0
