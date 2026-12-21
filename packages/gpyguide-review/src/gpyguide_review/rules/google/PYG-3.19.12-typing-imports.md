---
id: PYG-3.19.12-typing-imports
source: https://google.github.io/styleguide/pyguide.html#31912-imports-for-typing
kind: soft
check: llm
scope: {nodes: [import, function]}
severity: nit
status: experimental
---
Statement: import typing and collections.abc symbols themselves (from typing
import Any) instead of spelling typing.Any in annotations, and never define
names that shadow them; "import typing" for typing.TYPE_CHECKING is fine.
Only the module-prefixed spelling is in scope: a "from typing import X"
line is what this rule asks for, even when X is a deprecated alias such
as List (another rule covers those).

Question: does an annotation spell a typing or collections.abc symbol
through its module (typing.Any, abc.Sequence), or does the code define a
name that shadows one of them?

Bad:
    """Example code for one style rule."""

    import typing


    def describe(value: typing.Any) -> str:
        """Returns a debugging representation of value."""
        return repr(value)

Good:
    """Example code for one style rule."""

    from typing import Any


    def describe(value: Any) -> str:
        """Returns a debugging representation of value."""
        return repr(value)
