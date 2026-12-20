"""Executables keep their program in main() behind a __main__ guard.

See: https://google.github.io/styleguide/pyguide.html#317-main
"""

from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util


def is_main_guard(node: nodes.NodeNG) -> bool:
    """Returns whether node is ``if __name__ == '__main__':``.

    Args:
        node: A statement.
    """
    if not isinstance(node, nodes.If) or not isinstance(
        node.test, nodes.Compare
    ):
        return False
    test = node.test
    if len(test.ops) != 1 or test.ops[0][0] != "==":
        return False
    sides = {test.left.as_string(), test.ops[0][1].as_string()}
    return sides in ({"__name__", "'__main__'"}, {"__name__", '"__main__"'})


def _is_call(stmt: nodes.NodeNG) -> bool:
    """Returns whether stmt only calls something (or raises a call)."""
    if isinstance(stmt, nodes.Expr):
        return isinstance(stmt.value, nodes.Call)
    return isinstance(stmt, nodes.Raise) and isinstance(stmt.exc, nodes.Call)


class MainGuardChecker(checkers.BaseChecker):
    """Flags unguarded main() calls and logic inside the __main__ guard."""

    name = "google-main-guard"
    msgs = {
        "C9050": (
            "%s",
            "main-guard",
            "If a file is meant to be used as an executable, its main"
            " functionality should be in a main() function, and the code"
            " should check if __name__ == '__main__' before executing it.",
        ),
    }

    def visit_module(self, node: nodes.Module) -> None:
        """Checks the module's top-level statements.

        Args:
            node: The module.
        """
        for stmt in node.body:
            if (
                isinstance(stmt, nodes.Expr)
                and isinstance(stmt.value, nodes.Call)
                and isinstance(stmt.value.func, nodes.Name)
                and stmt.value.func.name == "main"
            ):
                self.add_message(
                    "main-guard",
                    node=stmt,
                    args=("Call main() under if __name__ == '__main__':",),
                )
            elif is_main_guard(stmt) and not all(map(_is_call, stmt.body)):
                self.add_message(
                    "main-guard",
                    node=stmt,
                    args=(
                        "Move the program into main(); the __main__ guard"
                        " should only call it",
                    ),
                )


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, MainGuardChecker)
