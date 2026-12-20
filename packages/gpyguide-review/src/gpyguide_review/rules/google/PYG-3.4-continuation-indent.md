---
id: PYG-3.4-continuation-indent
source: https://google.github.io/styleguide/pyguide.html#34-indentation
kind: soft
check: llm
scope: {nodes: [function, module]}
severity: nit
status: experimental
---
Statement: align wrapped elements with the opening bracket, or use a 4-space
hanging indent with nothing after the opening bracket; a closing bracket on
its own line lines up with the line that opened it.

Question: are continuation lines neither aligned with the opening delimiter
nor indented 4 spaces with nothing after the open bracket?

Bad:
    """Example code for one style rule."""

    def breakfast(spam: str, beans: str, eggs: str) -> Menu:
        """Returns the breakfast menu offering the given dishes."""
        return make_menu(spam, beans,
            eggs)

Good:
    """Example code for one style rule."""

    def breakfast(spam: str, beans: str, eggs: str) -> Menu:
        """Returns the breakfast menu offering the given dishes."""
        return make_menu(spam, beans,
                         eggs)
