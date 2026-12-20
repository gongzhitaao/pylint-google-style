"""Sequences are tested with their implicit truth value, not len().

See: https://google.github.io/styleguide/pyguide.html#2144-decision
"""

from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util

# (operator, constant) pairs that test len(seq) for emptiness, as written
# with len() on the left; the mirrored forms are derived below.
_EMPTY_TESTS = frozenset({("==", 0), ("!=", 0), (">", 0), (">=", 1), ("<", 1)})
_MIRROR = {"==": "==", "!=": "!=", ">": "<", ">=": "<=", "<": ">"}


def _is_len(node: nodes.NodeNG) -> bool:
    """Returns whether node is a call of the builtin len() on one value."""
    return (
        isinstance(node, nodes.Call)
        and isinstance(node.func, nodes.Name)
        and node.func.name == "len"
        and len(node.args) == 1
        and not node.keywords
        and _util.is_builtin(node.func)
    )


def _is_const(node: nodes.NodeNG, value: int) -> bool:
    """Returns whether node is the integer constant value."""
    return (
        isinstance(node, nodes.Const)
        and isinstance(node.value, int)
        and not isinstance(node.value, bool)
        and node.value == value
    )


class ImplicitFalseChecker(checkers.BaseChecker):
    """Flags len(seq) used as a condition or compared with 0 or 1."""

    name = "google-implicit-false"
    msgs = {
        "C9014": (
            "Use the sequence itself ('if seq:' / 'if not seq:') instead of"
            " len()",
            "len-for-emptiness",
            "For sequences, use the fact that empty sequences are false, so"
            " 'if seq:' and 'if not seq:' are preferable to 'if len(seq):'"
            " and 'if not len(seq):'.",
        ),
    }

    def visit_if(self, node: nodes.If | nodes.While | nodes.IfExp) -> None:
        """Checks the test of a conditional for a bare len() call.

        Args:
            node: The if, while, conditional expression or assert.
        """
        self._check_test(node.test)

    visit_while = visit_if
    visit_ifexp = visit_if
    visit_assert = visit_if

    def _check_test(self, test: nodes.NodeNG) -> None:
        if isinstance(test, nodes.UnaryOp) and test.op == "not":
            test = test.operand
        if isinstance(test, nodes.BoolOp):
            for value in test.values:
                self._check_test(value)
        elif _is_len(test):
            self.add_message("len-for-emptiness", node=test)

    def visit_compare(self, node: nodes.Compare) -> None:
        """Checks comparisons of len() with 0 or 1.

        Args:
            node: The comparison.
        """
        if len(node.ops) != 1:
            return
        op, right = node.ops[0]
        tests = [(op, node.left, right)]
        if op in _MIRROR:
            tests.append((_MIRROR[op], right, node.left))
        for test_op, left, value in tests:
            if _is_len(left) and any(
                test_op == o and _is_const(value, c) for o, c in _EMPTY_TESTS
            ):
                self.add_message("len-for-emptiness", node=node)
                return


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, ImplicitFalseChecker)
