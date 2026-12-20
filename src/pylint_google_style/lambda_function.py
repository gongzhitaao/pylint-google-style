"""Lambdas stay one-liners and do not stand in for operator or genexps.

See: https://google.github.io/styleguide/pyguide.html#2104-decision
"""

from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util


def _operator(node: nodes.Lambda) -> str | None:
    """Returns the operator a two-argument lambda merely applies, if any."""
    args = node.args
    if (
        len(args.args) != 2  # noqa: PLR2004
        or args.posonlyargs
        or args.kwonlyargs
        or args.vararg
        or args.kwarg
        or args.defaults
    ):
        return None
    first, second = (a.name for a in args.args)
    body = node.body
    if isinstance(body, nodes.BinOp):
        operands, op = (body.left, body.right), body.op
    elif isinstance(body, nodes.Compare) and len(body.ops) == 1:
        operands, op = (body.left, body.ops[0][1]), body.ops[0][0]
    else:
        return None
    names = tuple(
        o.name if isinstance(o, nodes.Name) else None for o in operands
    )
    return op if names == (first, second) else None


class LambdaChecker(checkers.BaseChecker):
    """Flags multi-line lambdas, operator lambdas and map/filter lambdas."""

    name = "google-lambda-function"
    msgs = {
        "C9008": (
            "Lambda spans several lines; define a nested function instead",
            "multiline-lambda",
            "Lambdas are for one-liners.  If the code inside spans multiple"
            " lines, define it as a regular nested function.",
        ),
        "C9009": (
            "Lambda only applies '%s'; use the operator module",
            "lambda-for-operator",
            "For common operations like multiplication, use the functions"
            " from the operator module instead of lambda functions.",
        ),
        "C9010": (
            "%s() with a lambda; use a generator expression",
            "map-filter-lambda",
            "Prefer generator expressions over map() or filter() with a"
            " lambda.",
        ),
    }

    def visit_lambda(self, node: nodes.Lambda) -> None:
        """Checks the size and body of a lambda.

        Args:
            node: The lambda.
        """
        if node.lineno != node.end_lineno:
            self.add_message("multiline-lambda", node=node)
        op = _operator(node)
        if op:
            self.add_message("lambda-for-operator", node=node, args=(op,))

    def visit_call(self, node: nodes.Call) -> None:
        """Checks map() and filter() calls for a lambda.

        Args:
            node: The call.
        """
        func = node.func
        if (
            isinstance(func, nodes.Name)
            and func.name in ("map", "filter")
            and node.args
            and isinstance(node.args[0], nodes.Lambda)
            and _util.is_builtin(func)
        ):
            self.add_message("map-filter-lambda", node=node, args=(func.name,))


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, LambdaChecker)
