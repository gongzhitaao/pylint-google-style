"""Type aliases, type variables and typing.Text.

See: https://google.github.io/styleguide/pyguide.html#3196-type-aliases,
https://google.github.io/styleguide/pyguide.html#31910-type-variables and
https://google.github.io/styleguide/pyguide.html#31911-string-types
"""

import re

from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util
from pylint_google_style import type_annotation

_ALIAS_BASES = type_annotation.GENERICS | {
    "Annotated",
    "Literal",
    "Optional",
    "Union",
}
_UNION_LEAVES = frozenset(
    {"None", "bool", "bytes", "complex", "float", "int", "str"}
)
_TYPE_VARS = frozenset({"ParamSpec", "TypeVar", "TypeVarTuple"})
_SHORT_RE = re.compile(r"[A-Z][A-Z0-9]?")


def _name(node: nodes.NodeNG) -> str | None:
    """Returns the unqualified name of a Name or Attribute node."""
    if isinstance(node, nodes.Name):
        return node.name
    if isinstance(node, nodes.Attribute):
        return node.attrname
    return None


def _is_type_expr(node: nodes.NodeNG) -> bool:
    """Returns whether node can only be read as a type, e.g. tuple[int]."""
    if isinstance(node, nodes.Subscript):
        return _name(node.value) in _ALIAS_BASES
    if isinstance(node, nodes.BinOp) and node.op == "|":
        return all(
            _is_type_expr(side)
            or (isinstance(side, nodes.Const) and side.value is None)
            or _name(side) in _UNION_LEAVES
            for side in (node.left, node.right)
        )
    return False


def _is_module(node: nodes.NodeNG) -> bool:
    """Returns whether a dotted name starts with an imported name."""
    while isinstance(node, nodes.Attribute):
        node = node.expr
    if not isinstance(node, nodes.Name):
        return False
    _, assigns = node.lookup(node.name)
    return any(
        isinstance(a.statement(), (nodes.Import, nodes.ImportFrom))
        for a in assigns
    )


class TypeAliasChecker(checkers.BaseChecker):
    """Checks module-level aliases, type variables and typing.Text."""

    name = "google-type-alias"
    msgs = {
        "C9018": (
            "Declare type alias '%s' with a 'type' statement or TypeAlias",
            "bare-type-alias",
            "Declare aliases with a type statement (type _Name = ...) or"
            " typing.TypeAlias (_Name: TypeAlias = ...); bare assignments"
            " look like ordinary variables to readers and type checkers.",
        ),
        "C9019": (
            "'%s = %s' stands in for a from-import of a symbol; use the"
            " module name",
            "module-member-alias",
            "Do not use aliases as a substitute for the 'from module import"
            " symbol' idiom, which is not allowed.",
        ),
        "C9020": (
            "Type variable '%s' needs a descriptive name (short names are"
            " only for private, unconstrained type variables)",
            "typevar-name",
            "A type variable must have a descriptive name, unless it is not"
            " externally visible and not constrained.",
        ),
        "C9021": (
            "Use str instead of typing.Text",
            "typing-text",
            "Do not use typing.Text in new code; it's only for Python 2/3"
            " compatibility.",
        ),
    }

    def visit_assign(self, node: nodes.Assign) -> None:
        """Checks a module-level single-name assignment.

        Args:
            node: The assignment.
        """
        if (
            not isinstance(node.parent, nodes.Module)
            or len(node.targets) != 1
            or (node.root().file or "").endswith("__init__.py")
        ):
            return
        target, value = node.targets[0], node.value
        if not isinstance(target, nodes.AssignName):
            return
        if _is_type_expr(value):
            self.add_message("bare-type-alias", node=node, args=(target.name,))
        elif (
            isinstance(value, nodes.Attribute)
            and target.name.lstrip("_") == value.attrname.lstrip("_")
            and _is_module(value.expr)
        ):
            self.add_message(
                "module-member-alias",
                node=node,
                args=(target.name, value.as_string()),
            )
        elif isinstance(value, nodes.Call) and _name(value.func) in _TYPE_VARS:
            name = target.name
            constrained = len(value.args) > 1 or any(
                k.arg == "bound" for k in value.keywords or ()
            )
            if _SHORT_RE.fullmatch(name.lstrip("_")) and (
                not name.startswith("_") or constrained
            ):
                self.add_message("typevar-name", node=node, args=(name,))

    def visit_importfrom(self, node: nodes.ImportFrom) -> None:
        """Checks for importing Text from typing.

        Args:
            node: The import.
        """
        if node.modname in ("typing", "typing_extensions") and any(
            name == "Text" for name, _ in node.names
        ):
            self.add_message("typing-text", node=node)

    def visit_attribute(self, node: nodes.Attribute) -> None:
        """Checks for typing.Text.

        Args:
            node: The attribute access.
        """
        if (
            node.attrname == "Text"
            and isinstance(node.expr, nodes.Name)
            and node.expr.name == "typing"
        ):
            self.add_message("typing-text", node=node)


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, TypeAliasChecker)
