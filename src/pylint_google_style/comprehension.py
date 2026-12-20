"""Comprehensions have one for clause and at most one filter.

See: https://google.github.io/styleguide/pyguide.html#274-decision
"""

from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util


class ComprehensionChecker(checkers.BaseChecker):
    """Flags comprehensions with several for clauses or filters."""

    name = "google-comprehension"
    msgs = {
        "C9006": (
            "Comprehension has %s; use a loop",
            "complex-comprehension",
            "Comprehensions are allowed, however multiple for clauses or"
            " filter expressions are not permitted.",
        ),
    }

    def visit_listcomp(self, node: nodes.ListComp) -> None:
        """Checks the clauses of a comprehension.

        Args:
            node: The comprehension.
        """
        if len(node.generators) > 1:
            what = "several for clauses"
        elif any(len(g.ifs) > 1 for g in node.generators):
            what = "several filter expressions"
        else:
            return
        self.add_message("complex-comprehension", node=node, args=(what,))

    visit_setcomp = visit_listcomp
    visit_dictcomp = visit_listcomp
    visit_generatorexp = visit_listcomp


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, ComprehensionChecker)
