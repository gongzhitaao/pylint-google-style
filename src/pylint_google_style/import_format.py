"""Imports name one module or package per line.

See: https://google.github.io/styleguide/pyguide.html#313-imports-formatting
"""

from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util
from pylint_google_style import import_module


class ImportFormatChecker(checkers.BaseChecker):
    """Checks the number of names per from-import."""

    name = "google-import-format"
    msgs = {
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


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, ImportFormatChecker)
