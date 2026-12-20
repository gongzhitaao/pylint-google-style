"""Properties and getters/setters that only read and write an attribute.

See: https://google.github.io/styleguide/pyguide.html#2134-decision and
https://google.github.io/styleguide/pyguide.html#315-getters-and-setters
"""

from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util


def _returned_attr(node: nodes.FunctionDef) -> str | None:
    """Returns x if self is the only arg and the body is 'return self.x'."""
    if len(node.args.args) != 1 or len(node.body) != 1:
        return None
    stmt = node.body[0]
    if (
        isinstance(stmt, nodes.Return)
        and isinstance(stmt.value, nodes.Attribute)
        and isinstance(stmt.value.expr, nodes.Name)
        and stmt.value.expr.name == node.args.args[0].name
    ):
        return stmt.value.attrname
    return None


def _assigned_attr(node: nodes.FunctionDef) -> str | None:
    """Returns x if the body is only 'self.x = value' of the one parameter."""
    args = node.args.args
    if len(args) != 2 or len(node.body) != 1:  # noqa: PLR2004
        return None
    stmt = node.body[0]
    if (
        isinstance(stmt, nodes.Assign)
        and len(stmt.targets) == 1
        and isinstance(stmt.targets[0], nodes.AssignAttr)
        and isinstance(stmt.targets[0].expr, nodes.Name)
        and stmt.targets[0].expr.name == args[0].name
        and isinstance(stmt.value, nodes.Name)
        and stmt.value.name == args[1].name
    ):
        return stmt.targets[0].attrname
    return None


class AccessorChecker(checkers.BaseChecker):
    """Flags property and get_/set_ pairs that only wrap an attribute."""

    name = "google-accessor"
    msgs = {
        "C9012": (
            "Property '%s' only gets and sets self.%s; make the attribute"
            " public instead",
            "trivial-property",
            "Using a property to simply both get and set an internal"
            " attribute isn't allowed: there is no computation occurring,"
            " so the property is unnecessary.",
        ),
        "C9013": (
            "get_%s/set_%s only read and write self.%s; make the attribute"
            " public instead",
            "trivial-accessors",
            "If a pair of getters/setters simply read and write an internal"
            " attribute, the internal attribute should be made public"
            " instead.",
        ),
    }

    def visit_classdef(self, node: nodes.ClassDef) -> None:
        """Checks the methods of a class for trivial accessor pairs.

        Args:
            node: The class.
        """
        getters, setters, props, prop_setters = {}, {}, {}, {}
        for method in node.body:
            if not isinstance(method, nodes.FunctionDef):
                continue
            names = _util.decorator_names(method)
            if names == ["property"]:
                props[method.name] = (_returned_attr(method), method)
            elif names == ["setter"]:
                prop_setters[method.name] = _assigned_attr(method)
            elif not names and method.name.startswith("get_"):
                getters[method.name[4:]] = (_returned_attr(method), method)
            elif not names and method.name.startswith("set_"):
                setters[method.name[4:]] = _assigned_attr(method)
        for name, (attr, method) in props.items():
            if attr and prop_setters.get(name) == attr:
                self.add_message(
                    "trivial-property", node=method, args=(name, attr)
                )
        for name, (attr, method) in getters.items():
            if attr and setters.get(name) == attr:
                self.add_message(
                    "trivial-accessors", node=method, args=(name, name, attr)
                )


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, AccessorChecker)
