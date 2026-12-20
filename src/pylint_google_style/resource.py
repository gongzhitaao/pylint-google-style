"""Files are opened in a with statement or closed explicitly.

See:
https://google.github.io/styleguide/pyguide.html#311-files-sockets-and-similar-stateful-resources
"""

from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util

# Calls that take ownership of a resource and close it.
_OWNERS = frozenset({"closing", "enter_async_context", "enter_context"})


def _is_open(node: nodes.Call) -> bool:
    func = node.func
    if isinstance(func, nodes.Name):
        return func.name == "open" and _util.is_builtin(func)
    return (
        isinstance(func, nodes.Attribute)
        and func.attrname == "open"
        and isinstance(func.expr, nodes.Name)
        and func.expr.name == "io"
    )


def _closed_later(scope: nodes.NodeNG, name: str) -> bool:
    """Returns whether scope calls name.close()."""
    return any(
        isinstance(call.func, nodes.Attribute)
        and call.func.attrname == "close"
        and isinstance(call.func.expr, nodes.Name)
        and call.func.expr.name == name
        for call in scope.nodes_of_class(nodes.Call)
    )


class ResourceChecker(checkers.BaseChecker):
    """Flags open() whose file is neither managed nor closed."""

    name = "google-resource"
    msgs = {
        "C9045": (
            "Open the file in a with statement",
            "unmanaged-open",
            "Explicitly close files and sockets when done with them; the"
            " preferred way to manage files is the with statement, or"
            " contextlib.closing() for file-like objects that do not"
            " support it.",
        ),
    }

    def visit_call(self, node: nodes.Call) -> None:
        """Checks what happens to the file an open() call returns.

        Args:
            node: The call.
        """
        if not _is_open(node):
            return
        parent = node.parent
        if isinstance(parent, nodes.With) and any(
            item is node for item, _ in parent.items
        ):
            return
        if isinstance(parent, nodes.Return):
            return
        if (
            isinstance(parent, nodes.Call)
            and isinstance(parent.func, (nodes.Name, nodes.Attribute))
            and (getattr(parent.func, "name", None) or parent.func.attrname)
            in _OWNERS
        ):
            return
        targets = getattr(parent, "targets", None) or [
            getattr(parent, "target", None)
        ]
        if (
            isinstance(parent, (nodes.Assign, nodes.AnnAssign))
            and len(targets) == 1
        ):
            target = targets[0]
            if isinstance(target, nodes.AssignAttr) or (
                isinstance(target, nodes.AssignName)
                and _closed_later(node.scope(), target.name)
            ):
                return
        self.add_message("unmanaged-open", node=node)


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, ResourceChecker)
