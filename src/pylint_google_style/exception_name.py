"""Exception classes are named with an Error suffix.

See: https://google.github.io/styleguide/pyguide.html#244-decision
"""

from astroid import exceptions
from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util


class ExceptionNameChecker(checkers.BaseChecker):
    """Flags Exception subclasses whose name does not end in Error."""

    name = "google-exception-name"
    msgs = {
        "C9004": (
            "Exception class '%s' should be named with an 'Error' suffix",
            "exception-name-suffix",
            "Libraries may define their own exceptions; their names should"
            " end in Error and inherit from an existing exception class.",
        ),
    }

    def visit_classdef(self, node: nodes.ClassDef) -> None:
        """Checks the name of a class that derives from Exception.

        Args:
            node: The class.
        """
        if node.name.endswith("Error"):
            return
        try:
            ancestors = {a.qname() for a in node.ancestors()}
        except exceptions.InferenceError:
            return
        if "builtins.Exception" in ancestors and (
            "builtins.Warning" not in ancestors
        ):
            self.add_message(
                "exception-name-suffix", node=node, args=(node.name,)
            )


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, ExceptionNameChecker)
