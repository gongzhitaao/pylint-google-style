"""Each portion of a conditional expression fits on one line.

See: https://google.github.io/styleguide/pyguide.html#2114-decision
"""

from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util


def _breaks_after(
    lines: list[str], left: nodes.NodeNG, right: nodes.NodeNG
) -> bool:
    """Returns whether the line breaks after the keyword between two parts."""
    if left.end_lineno == right.lineno:
        return False
    rest = lines[left.end_lineno - 1][left.end_col_offset :]
    return bool(rest.split("#")[0].strip(" )"))


class ConditionalExpressionChecker(checkers.BaseChecker):
    """Flags conditional expressions whose portions do not fit one line."""

    name = "google-conditional-expression"
    msgs = {
        "C9011": (
            "Conditional expression %s; use an if statement or break before"
            " 'if' and 'else'",
            "conditional-expression-layout",
            "Each portion must fit on one line: true-expression,"
            " if-expression, else-expression.  Use a complete if statement"
            " when things get more complicated.",
        ),
    }

    def visit_ifexp(self, node: nodes.IfExp) -> None:
        """Checks the line layout of a conditional expression.

        Args:
            node: The conditional expression.
        """
        if any(
            part.lineno != part.end_lineno
            for part in (node.body, node.test, node.orelse)
        ):
            why = "has a portion that spans lines"
        else:
            lines = _util.source_lines(node)
            if not (
                _breaks_after(lines, node.body, node.test)
                or _breaks_after(lines, node.test, node.orelse)
            ):
                return
            why = "breaks the line after 'if' or 'else'"
        self.add_message(
            "conditional-expression-layout", node=node, args=(why,)
        )


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, ConditionalExpressionChecker)
