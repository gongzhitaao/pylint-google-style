"""Class docstrings and docstrings of overriding methods.

See: https://google.github.io/styleguide/pyguide.html#384-classes and
https://google.github.io/styleguide/pyguide.html#3831-overridden-methods
"""

from astroid import exceptions
from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util

_UNITTEST_HOOKS = frozenset(
    {
        "asyncSetUp",
        "asyncTearDown",
        "setUp",
        "setUpClass",
        "tearDown",
        "tearDownClass",
    }
)
_CLASS_OPENERS = (
    "a class ",
    "an class ",
    "class ",
    "the class ",
    "this class ",
)
_RAISED_OPENERS = (
    "error raised",
    "exception raised",
    "raised ",
    "this error",
    "this exception",
    "thrown ",
)


def _ancestor_names(node: nodes.ClassDef) -> set[str]:
    """Returns the qualified names of a class's ancestors."""
    try:
        return {a.qname() for a in node.ancestors()}
    except exceptions.InferenceError:
        return set()


def _public_attributes(node: nodes.ClassDef) -> set[str]:
    """Returns the public instance and annotated class attributes."""
    names = {
        stmt.target.name
        for stmt in node.body
        if isinstance(stmt, nodes.AnnAssign)
        and isinstance(stmt.target, nodes.AssignName)
    }
    for method in node.body:
        if isinstance(method, nodes.FunctionDef) and method.name == "__init__":
            names.update(
                attr.attrname
                for attr in method.nodes_of_class(
                    nodes.AssignAttr, skip_klass=(nodes.FunctionDef,)
                )
                if isinstance(attr.expr, nodes.Name)
                and attr.expr.name == "self"
            )
    return {name for name in names if not name.startswith("_")}


def _overrides(node: nodes.FunctionDef, klass: nodes.ClassDef) -> bool:
    """Returns whether a base class of klass defines node's name."""
    try:
        ancestors = list(klass.ancestors())
    except exceptions.InferenceError:
        return False
    return any(
        ancestor.qname() != "builtins.object"
        and isinstance(
            ancestor.locals.get(node.name, [None])[0], nodes.FunctionDef
        )
        for ancestor in ancestors
    )


class ClassDocstringChecker(checkers.BaseChecker):
    """Checks class docstrings and overriding methods without docstrings."""

    name = "google-class-docstring"
    msgs = {
        "C9036": (
            "Method '%s' overrides a base method; give it a docstring or"
            " decorate it with @override",
            "override-missing-docstring",
            "A method that overrides a method from a base class does not"
            " need a docstring if it is explicitly decorated with @override;"
            " without the decorator a docstring is required.",
        ),
        "C9037": (
            "Attributes section of the class docstring is missing: %s",
            "missing-attribute-doc",
            "Public attributes, excluding properties, should be documented"
            " in an Attributes section of the class docstring.",
        ),
        "C9038": (
            "Class docstring summary should describe what an instance"
            " represents, not start with '%s'",
            "class-docstring-summary",
            "All class docstrings should start with a one-line summary that"
            " describes what the class instance represents; exceptions"
            " describe what the exception represents, not the context in"
            " which it might occur.",
        ),
    }

    def visit_classdef(self, node: nodes.ClassDef) -> None:
        """Checks the Attributes section and summary of a class docstring.

        Args:
            node: The class.
        """
        doc = _util.docstring(node)
        if not doc or not doc.strip():
            return
        sections = _util.sections(doc)
        if "Attributes" in sections:
            documented = set(_util.entry_names(sections["Attributes"]))
            missing = sorted(_public_attributes(node) - documented)
            if missing:
                self.add_message(
                    "missing-attribute-doc",
                    node=node,
                    args=(", ".join(missing),),
                )
        summary = doc.strip().lower()
        openers = _CLASS_OPENERS
        if "builtins.BaseException" in _ancestor_names(node):
            openers += _RAISED_OPENERS
        for opener in openers:
            if summary.startswith(opener):
                self.add_message(
                    "class-docstring-summary", node=node, args=(opener.strip(),)
                )
                return

    def visit_functiondef(self, node: nodes.FunctionDef) -> None:
        """Checks that an overriding method has a docstring or @override.

        Args:
            node: The method.
        """
        klass = node.parent
        if (
            not isinstance(klass, nodes.ClassDef)
            or node.doc_node is not None
            or node.name.startswith(("_", "test"))
            or node.name in _UNITTEST_HOOKS
            or "override" in _util.decorator_names(node)
            or _util.is_test_module(node)
        ):
            return
        if _overrides(node, klass):
            self.add_message(
                "override-missing-docstring", node=node, args=(node.name,)
            )

    visit_asyncfunctiondef = visit_functiondef


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, ClassDocstringChecker)
