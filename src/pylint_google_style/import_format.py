"""Imports are sorted and import one name per line.

See: https://google.github.io/styleguide/pyguide.html#313-imports-formatting
"""

import sys

from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util
from pylint_google_style import import_module


def _category(node: nodes.Import | nodes.ImportFrom) -> str | None:
    """Returns future, stdlib or other; None for relative imports."""
    if isinstance(node, nodes.ImportFrom):
        if node.level:
            return None
        top = node.modname.split(".")[0]
    else:
        top = node.names[0][0].split(".")[0]
    if top == "__future__":
        return "future"
    return "stdlib" if top in sys.stdlib_module_names else "other"


def _path(node: nodes.Import | nodes.ImportFrom) -> str:
    """Returns the lower-cased module path an import sorts by."""
    if isinstance(node, nodes.ImportFrom):
        return node.modname.lower()
    return node.names[0][0].lower()


class ImportFormatChecker(checkers.BaseChecker):
    """Checks the order of imports and names per from-import."""

    name = "google-import-format"
    msgs = {
        "C9046": (
            "Import of '%s' should come before '%s' (sort imports by full"
            " module path, ignoring case)",
            "import-not-sorted",
            "Within each grouping, imports should be sorted"
            " lexicographically, ignoring case, according to each module's"
            " full package path.",
        ),
        "C9047": (
            "Import one name per line from '%s'",
            "multiple-names-in-from-import",
            "Imports should be on separate lines; there are exceptions for"
            " typing and collections.abc imports.",
        ),
    }

    def visit_importfrom(self, node: nodes.ImportFrom) -> None:
        """Checks a from-import for several names.

        Args:
            node: The import.
        """
        root = node.root()
        if root.file and root.file.endswith("__init__.py"):
            return
        if len(node.names) > 1 and node.modname not in (
            import_module.EXEMPT_MODULES
        ):
            self.add_message(
                "multiple-names-in-from-import",
                node=node,
                args=("." * (node.level or 0) + (node.modname or ""),),
            )

    def visit_module(self, node: nodes.Module) -> None:
        """Checks the order of each block of top-level imports.

        Args:
            node: The module.
        """
        lines = _util.source_lines(node)
        prev = None
        for stmt in node.body:
            if not isinstance(stmt, (nodes.Import, nodes.ImportFrom)):
                prev = None
                continue
            if (
                prev is not None
                and _category(prev) is not None
                and _category(prev) == _category(stmt)
                and all(
                    lines[i].strip()
                    for i in range(prev.tolineno, stmt.fromlineno - 1)
                )
                and _path(stmt) < _path(prev)
            ):
                self.add_message(
                    "import-not-sorted",
                    node=stmt,
                    args=(_path(stmt), _path(prev)),
                )
            prev = stmt


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, ImportFormatChecker)
