"""Blank lines between definitions and after def lines.

See: https://google.github.io/styleguide/pyguide.html#35-blank-lines
"""

from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util

_DEFS = (nodes.FunctionDef, nodes.ClassDef)


def _first_line(node: nodes.NodeNG) -> int:
    """Returns the first line of a statement, decorators included."""
    decorators = getattr(node, "decorators", None)
    return decorators.fromlineno if decorators else node.fromlineno


def _blank_lines(lines: list[str], after: int, before: int) -> int | None:
    """Counts blank lines strictly between two 1-based line numbers.

    Returns None when a comment sits in between: comments may be attached
    to either side, so the count is not judged.
    """
    gap = [line.strip() for line in lines[after : before - 1]]
    if any(line.startswith("#") for line in gap):
        return None
    return gap.count("")


def _is_stub(node: nodes.NodeNG) -> bool:
    """Returns whether node is a def whose body is only '...'."""
    return (
        isinstance(node, nodes.FunctionDef)
        and len(node.body) == 1
        and isinstance(node.body[0], nodes.Expr)
        and isinstance(node.body[0].value, nodes.Const)
        and node.body[0].value.value is Ellipsis
    )


class BlankLinesChecker(checkers.BaseChecker):
    """Counts blank lines around definitions."""

    name = "google-blank-lines"
    msgs = {
        "C9026": (
            "Expected %s blank line(s) %s, found %s",
            "blank-lines",
            "Two blank lines between top-level definitions, one blank line"
            " between method definitions and between the docstring of a"
            " class and the first method.  No blank line following a def"
            " line.",
        ),
    }

    def visit_module(self, node: nodes.Module) -> None:
        """Checks the blank lines between top-level definitions.

        Args:
            node: The module.
        """
        self._check_pairs(node.body, 2, "between top-level definitions")

    def visit_classdef(self, node: nodes.ClassDef) -> None:
        """Checks the blank lines between methods and after the docstring.

        Args:
            node: The class.
        """
        self._check_pairs(node.body, 1, "between methods")
        doc = node.doc_node
        if doc is not None and node.body and isinstance(node.body[0], _DEFS):
            lines = _util.source_lines(node)
            found = _blank_lines(lines, doc.tolineno, _first_line(node.body[0]))
            if found is not None and found != 1:
                self.add_message(
                    "blank-lines",
                    node=node.body[0],
                    args=(1, "after the class docstring", found),
                )

    def visit_functiondef(self, node: nodes.FunctionDef) -> None:
        """Checks that no blank line follows the def line.

        Args:
            node: The function.
        """
        first = node.doc_node or node.body[0]
        start = _first_line(first)
        if start == node.fromlineno:
            return
        lines = _util.source_lines(node)
        header = start - 1
        while header > node.fromlineno and (
            not lines[header - 1].strip()
            or lines[header - 1].strip().startswith("#")
        ):
            header -= 1
        if header < start - 1 and not lines[header].strip():
            self.add_message(
                "blank-lines",
                node=node,
                line=header + 1,
                args=(0, "after the def line", 1),
            )

    visit_asyncfunctiondef = visit_functiondef

    def _check_pairs(
        self, body: list[nodes.NodeNG], want: int, where: str
    ) -> None:
        """Flags consecutive definitions not separated by want blank lines."""
        pairs = [
            (prev, cur)
            for prev, cur in zip(body, body[1:])
            if isinstance(prev, _DEFS) and isinstance(cur, _DEFS)
        ]
        if not pairs:
            return
        lines = _util.source_lines(body[0])
        for prev, cur in pairs:
            found = _blank_lines(lines, prev.tolineno, _first_line(cur))
            if (
                found is None
                or found == want
                or (_is_stub(prev) and found == 0)
            ):
                continue
            self.add_message("blank-lines", node=cur, args=(want, where, found))


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, BlankLinesChecker)
