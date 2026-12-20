"""Default iterators and operators instead of keys() and readlines().

See: https://google.github.io/styleguide/pyguide.html#284-decision
"""

from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util


def _list_method(node: nodes.NodeNG) -> str | None:
    """Returns keys or readlines if node calls one of them with no args."""
    if (
        isinstance(node, nodes.Call)
        and isinstance(node.func, nodes.Attribute)
        and node.func.attrname in ("keys", "readlines")
        and not node.args
        and not node.keywords
    ):
        return node.func.attrname
    return None


class DefaultIteratorChecker(checkers.BaseChecker):
    """Flags iteration and membership tests through keys() or readlines()."""

    name = "google-default-iterator"
    msgs = {
        "C9007": (
            "Use the default iterator or operator instead of .%s()",
            "non-default-iterator",
            "Use default iterators and operators for types that support"
            " them: 'for key in adict', 'if key in adict', 'for line in"
            " afile'.",
        ),
    }

    def visit_for(self, node: nodes.For | nodes.Comprehension) -> None:
        """Checks what a loop or comprehension iterates over.

        Args:
            node: The for loop or comprehension clause.
        """
        method = _list_method(node.iter)
        if method:
            self.add_message("non-default-iterator", node=node, args=(method,))

    visit_asyncfor = visit_for
    visit_comprehension = visit_for

    def visit_compare(self, node: nodes.Compare) -> None:
        """Checks membership tests against keys().

        Args:
            node: The comparison.
        """
        for op, right in node.ops:
            if op in ("in", "not in") and _list_method(right) == "keys":
                self.add_message(
                    "non-default-iterator", node=node, args=("keys",)
                )


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, DefaultIteratorChecker)
