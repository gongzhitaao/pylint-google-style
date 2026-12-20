"""Module-level functions instead of staticmethod.

See: https://google.github.io/styleguide/pyguide.html#2174-decision
"""

from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util


class DecoratorChecker(checkers.BaseChecker):
    """Flags staticmethod."""

    name = "google-decorator"
    msgs = {
        "C9015": (
            "Use a module-level function instead of staticmethod '%s'",
            "staticmethod-used",
            "Never use staticmethod unless forced to in order to integrate"
            " with an API defined in an existing library.  Write a"
            " module-level function instead.",
        ),
    }

    def visit_functiondef(self, node: nodes.FunctionDef) -> None:
        """Checks a function's decorators for staticmethod.

        Args:
            node: The function.
        """
        if "staticmethod" in _util.decorator_names(node):
            self.add_message("staticmethod-used", node=node, args=(node.name,))

    visit_asyncfunctiondef = visit_functiondef


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, DecoratorChecker)
