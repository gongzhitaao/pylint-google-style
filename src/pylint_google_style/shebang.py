"""Only executables start with a python3 shebang.

See: https://google.github.io/styleguide/pyguide.html#37-shebang-line
"""

from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util
from pylint_google_style import main_guard

_SHEBANGS = frozenset({"#!/usr/bin/env python3", "#!/usr/bin/python3"})


class ShebangChecker(checkers.BaseChecker):
    """Checks the #! line of a module."""

    name = "google-shebang"
    msgs = {
        "C9031": (
            "%s",
            "shebang",
            "Most .py files do not need to start with a #! line.  Start the"
            " main file of a program with #!/usr/bin/env python3 or"
            " #!/usr/bin/python3.",
        ),
    }

    def visit_module(self, node: nodes.Module) -> None:
        """Checks the first line of the module.

        Args:
            node: The module.
        """
        lines = _util.source_lines(node)
        first = lines[0].strip() if lines else ""
        if not first.startswith("#!"):
            return
        if first not in _SHEBANGS:
            why = "Use #!/usr/bin/env python3 or #!/usr/bin/python3"
        elif not any(main_guard.is_main_guard(s) for s in node.body):
            why = "Remove the #! line: the module has no __main__ guard"
        else:
            return
        self.add_message("shebang", node=node, line=1, args=(why,))


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, ShebangChecker)
