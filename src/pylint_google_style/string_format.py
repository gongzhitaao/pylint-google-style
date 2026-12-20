"""String formatting, accumulation and multi-line quotes.

See: https://google.github.io/styleguide/pyguide.html#310-strings
"""

import re
import tokenize

from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util

_PREFIX_RE = re.compile(r"^[rRbBuUfFtT]*")
_FSTRING_START = frozenset(
    getattr(tokenize, n)
    for n in ("FSTRING_START", "TSTRING_START")
    if hasattr(tokenize, n)
)
_STATEMENT_EDGES = frozenset(
    {
        tokenize.NEWLINE,
        tokenize.NL,
        tokenize.INDENT,
        tokenize.DEDENT,
        tokenize.ENCODING,
    }
)
_MIN_PLUS_OPERANDS = 3


def _is_literal(node: nodes.NodeNG) -> bool:
    """Returns whether node is a str literal or an f-string."""
    return isinstance(node, nodes.JoinedStr) or (
        isinstance(node, nodes.Const) and isinstance(node.value, str)
    )


def _plus_operands(node: nodes.NodeNG) -> list[nodes.NodeNG]:
    """Returns the operands of a chain of + operations."""
    if isinstance(node, nodes.BinOp) and node.op == "+":
        return _plus_operands(node.left) + _plus_operands(node.right)
    return [node]


def _is_string(node: nodes.NodeNG) -> bool:
    """Returns whether node evidently builds a string."""
    if _is_literal(node):
        return True
    if isinstance(node, nodes.BinOp):
        if node.op == "%":
            return _is_literal(node.left)
        return node.op == "+" and any(map(_is_literal, _plus_operands(node)))
    return (
        isinstance(node, nodes.Call)
        and isinstance(node.func, nodes.Attribute)
        and node.func.attrname == "format"
        and _is_literal(node.func.expr)
    )


def _in_loop(node: nodes.NodeNG) -> bool:
    """Returns whether node runs in a loop of its own scope."""
    child, parent = node, node.parent
    while parent is not None and not isinstance(
        parent, (nodes.FunctionDef, nodes.ClassDef, nodes.Module, nodes.Lambda)
    ):
        if (
            isinstance(parent, (nodes.For, nodes.While))
            and child in parent.body
        ):
            return True
        child, parent = parent, parent.parent
    return False


class StringFormatChecker(checkers.BaseChecker):
    """Flags + formatting and += accumulation in loops."""

    name = "google-string-format"
    msgs = {
        "C9042": (
            "Format the string with an f-string, % or format() instead of +",
            "string-plus-format",
            "Use an f-string, the % operator, or the format method for"
            " formatting strings.  A single join with + is okay but do not"
            " format with +.",
        ),
        "C9043": (
            "Accumulate the pieces in a list and ''.join() them instead of"
            " += in a loop",
            "string-accumulation-in-loop",
            "Avoid using the + and += operators to accumulate a string"
            " within a loop; it can take quadratic time.",
        ),
    }

    def visit_binop(self, node: nodes.BinOp) -> None:
        """Checks a + chain that mixes string literals and values.

        Args:
            node: The binary operation.
        """
        parent = node.parent
        if node.op != "+" or (
            isinstance(parent, nodes.BinOp) and parent.op == "+"
        ):
            return
        operands = _plus_operands(node)
        literals = sum(map(_is_literal, operands))
        if len(operands) >= _MIN_PLUS_OPERANDS and 0 < literals < len(operands):
            self.add_message("string-plus-format", node=node)

    def visit_augassign(self, node: nodes.AugAssign) -> None:
        """Checks += of a string inside a loop.

        Args:
            node: The augmented assignment.
        """
        if node.op == "+=" and _is_string(node.value) and _in_loop(node):
            self.add_message("string-accumulation-in-loop", node=node)


class TripleQuoteChecker(checkers.BaseTokenChecker):
    """Flags triple single quoted strings in files that use double quotes."""

    name = "google-triple-quote"
    msgs = {
        "C9044": (
            "Use \"\"\" for multi-line strings rather than '''",
            "triple-single-quotes",
            "Prefer \"\"\" for multi-line strings rather than '''.  Projects"
            " may use ''' for non-docstring multi-line strings if and only"
            " if they also use ' for regular strings.",
        ),
    }

    def process_tokens(self, tokens: list[tokenize.TokenInfo]) -> None:
        """Checks ''' strings against the file's quote style.

        Args:
            tokens: The module's tokens.
        """
        triple, single, double = [], 0, 0
        for i, tok in enumerate(tokens):
            if tok.type != tokenize.STRING and tok.type not in _FSTRING_START:
                continue
            body = _PREFIX_RE.sub("", tok.string)
            if body.startswith("'''"):
                standalone = (
                    i == 0 or tokens[i - 1].type in _STATEMENT_EDGES
                ) and (
                    i + 1 < len(tokens)
                    and tokens[i + 1].type == tokenize.NEWLINE
                )
                # ''' is the only way to hold a """ without escapes.
                if not standalone and '"""' not in body:
                    triple.append(tok)
            elif body.startswith('"""'):
                continue
            elif body.startswith("'"):
                single += 1
            else:
                double += 1
        if single <= double:
            for tok in triple:
                self.add_message("triple-single-quotes", line=tok.start[0])


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, StringFormatChecker)
    _util.register_once(linter, TripleQuoteChecker)
