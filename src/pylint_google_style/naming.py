"""Single-character names and name-mangled attributes.

See: https://google.github.io/styleguide/pyguide.html#3161-names-to-avoid and
https://google.github.io/styleguide/pyguide.html#3162-naming-conventions
"""

from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util

_TYPE_VARS = frozenset({"ParamSpec", "TypeVar", "TypeVarTuple"})


def _is_mangled(name: str) -> bool:
    """Returns whether name is private through name mangling."""
    return name.startswith("__") and not name.endswith("__")


def _is_type_var(value: nodes.NodeNG) -> bool:
    """Returns whether value calls TypeVar, ParamSpec or TypeVarTuple."""
    func = value.func if isinstance(value, nodes.Call) else None
    return (isinstance(func, nodes.Name) and func.name in _TYPE_VARS) or (
        isinstance(func, nodes.Attribute) and func.attrname in _TYPE_VARS
    )


class NamingChecker(checkers.BaseChecker):
    """Flags single-character definitions and __private names."""

    name = "google-naming"
    msgs = {
        "C9048": (
            "Single-character name '%s' for a %s; use a descriptive name",
            "single-char-name",
            "Avoid single character names, except for counters or"
            " iterators, e as an exception identifier, f as a file handle"
            " in with statements and private type variables.",
        ),
        "C9049": (
            "Name-mangled '%s'; prefer a single leading underscore",
            "name-mangling",
            "Prepending a double underscore to an instance variable or"
            " method makes it private to its class through name mangling;"
            " this is discouraged as it impacts readability and testability"
            " and isn't really private.",
        ),
    }

    def __init__(self, linter: lint.PyLinter) -> None:
        """Initializes the checker.

        Args:
            linter: The pylint linter instance.
        """
        super().__init__(linter)
        self._mangled: set[tuple[nodes.ClassDef, str]] = set()

    def visit_functiondef(self, node: nodes.FunctionDef) -> None:
        """Checks a function's name and parameters.

        Args:
            node: The function.
        """
        if len(node.name) == 1:
            self.add_message(
                "single-char-name", node=node, args=(node.name, "function")
            )
        args = node.args
        params = [
            a.name for a in (*args.posonlyargs, *args.args, *args.kwonlyargs)
        ]
        params += [n for n in (args.vararg, args.kwarg) if n]
        for name in params:
            if len(name) == 1 and name != "_":
                self.add_message(
                    "single-char-name", node=node, args=(name, "parameter")
                )
        if isinstance(node.parent, nodes.ClassDef) and _is_mangled(node.name):
            self.add_message("name-mangling", node=node, args=(node.name,))

    visit_asyncfunctiondef = visit_functiondef

    def visit_classdef(self, node: nodes.ClassDef) -> None:
        """Checks a class name.

        Args:
            node: The class.
        """
        if len(node.name) == 1:
            self.add_message(
                "single-char-name", node=node, args=(node.name, "class")
            )

    def visit_assignname(self, node: nodes.AssignName) -> None:
        """Checks module-level and class-level assigned names.

        Args:
            node: The assigned name.
        """
        statement = node.parent
        if not isinstance(statement, (nodes.Assign, nodes.AnnAssign)):
            return
        frame = node.frame()
        if (
            isinstance(frame, nodes.Module)
            and len(node.name) == 1
            and node.name != "_"
            and not _is_type_var(statement.value)
        ):
            self.add_message(
                "single-char-name", node=node, args=(node.name, "variable")
            )
        if isinstance(frame, nodes.ClassDef) and _is_mangled(node.name):
            self.add_message("name-mangling", node=node, args=(node.name,))

    def visit_assignattr(self, node: nodes.AssignAttr) -> None:
        """Checks attributes assigned on self or cls.

        Args:
            node: The assigned attribute.
        """
        klass = node.frame().parent
        if (
            _is_mangled(node.attrname)
            and isinstance(node.expr, nodes.Name)
            and node.expr.name in ("self", "cls")
            and isinstance(klass, nodes.ClassDef)
            and (klass, node.attrname) not in self._mangled
        ):
            self._mangled.add((klass, node.attrname))
            self.add_message("name-mangling", node=node, args=(node.attrname,))


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, NamingChecker)
