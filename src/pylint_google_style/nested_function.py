"""Nested functions and classes must close over a local value.

See: https://google.github.io/styleguide/pyguide.html#264-decision
"""

from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util


class NestedFunctionChecker(checkers.BaseChecker):
    """Flags functions and classes nested in a function for no closure."""

    name = "google-nested-function"
    msgs = {
        "C9005": (
            "Nested '%s' closes over no local value; define it at module"
            " level with a leading underscore",
            "nested-function-no-closure",
            "Avoid nested functions or classes except when closing over a"
            " local value other than self or cls.  Do not nest a function"
            " just to hide it from users of a module.",
        ),
    }

    def visit_functiondef(self, node: nodes.FunctionDef) -> None:
        """Checks a function for being nested without a closure.

        Args:
            node: The function.
        """
        outer = node.parent.scope() if node.parent else None
        if not isinstance(outer, nodes.FunctionDef) or _util.is_test_module(
            node
        ):
            return
        enclosing = set()
        while isinstance(outer, nodes.FunctionDef):
            enclosing.add(outer)
            outer = outer.parent.scope() if outer.parent else None
        if any(node.nodes_of_class(nodes.Nonlocal)):
            return
        for name in node.nodes_of_class(nodes.Name):
            if name.name not in ("self", "cls"):
                scope, _ = name.lookup(name.name)
                if scope in enclosing:
                    return
        self.add_message(
            "nested-function-no-closure", node=node, args=(node.name,)
        )

    visit_asyncfunctiondef = visit_functiondef
    visit_classdef = visit_functiondef


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, NestedFunctionChecker)
