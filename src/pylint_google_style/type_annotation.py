"""Public APIs are annotated, None is explicit and generics are parameterized.

See: https://google.github.io/styleguide/pyguide.html#2214-decision,
https://google.github.io/styleguide/pyguide.html#3195-nonetype and
https://google.github.io/styleguide/pyguide.html#31915-generics
"""

from collections.abc import Iterator

from astroid import exceptions
from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util

# Generic types that take type parameters, by their unqualified name.
GENERICS = frozenset(
    {
        "AbstractSet",
        "AsyncGenerator",
        "AsyncIterable",
        "AsyncIterator",
        "Awaitable",
        "Callable",
        "Collection",
        "Coroutine",
        "DefaultDict",
        "Deque",
        "Dict",
        "FrozenSet",
        "Generator",
        "ItemsView",
        "Iterable",
        "Iterator",
        "KeysView",
        "List",
        "Mapping",
        "MutableMapping",
        "MutableSequence",
        "MutableSet",
        "Reversible",
        "Sequence",
        "Set",
        "Tuple",
        "Type",
        "ValuesView",
        "defaultdict",
        "deque",
        "dict",
        "frozenset",
        "list",
        "set",
        "tuple",
        "type",
    }
)
_NONE_OK = frozenset({"Any", "None", "Optional", "object"})
_SCALARS = frozenset({"bool", "bytes", "complex", "float", "int", "str"})


def _name(node: nodes.NodeNG) -> str | None:
    """Returns the unqualified name of a Name or Attribute node."""
    if isinstance(node, nodes.Name):
        return node.name
    if isinstance(node, nodes.Attribute):
        return node.attrname
    return None


def _elements(node: nodes.Subscript) -> list[nodes.NodeNG]:
    """Returns the type parameters of a subscript."""
    sub = node.slice
    return list(sub.elts) if isinstance(sub, nodes.Tuple) else [sub]


def _allows_none(node: nodes.NodeNG) -> bool:  # noqa: PLR0911
    """Returns whether an annotation admits None; True when unsure."""
    if isinstance(node, nodes.Const):
        return (
            node.value is None
            or not isinstance(node.value, str)
            or any(word in node.value for word in _NONE_OK)
        )
    if isinstance(node, nodes.BinOp) and node.op == "|":
        return _allows_none(node.left) or _allows_none(node.right)
    name = _name(node.value if isinstance(node, nodes.Subscript) else node)
    if isinstance(node, nodes.Subscript):
        if name == "Union":
            return any(_allows_none(e) for e in _elements(node))
        if name == "Annotated":
            return _allows_none(_elements(node)[0])
        return name in _NONE_OK or name not in GENERICS | {"Literal"}
    if name is None or name in _NONE_OK:
        return True
    if name in _SCALARS:
        return False
    try:
        return not isinstance(next(node.infer()), nodes.ClassDef)
    except (exceptions.InferenceError, StopIteration):
        return True


def _bare_generics(node: nodes.NodeNG | None) -> Iterator[str]:
    """Yields the generic names used without type parameters in node."""
    if isinstance(node, nodes.Subscript):
        for element in _elements(node):
            yield from _bare_generics(element)
    elif isinstance(node, nodes.BinOp):
        yield from _bare_generics(node.left)
        yield from _bare_generics(node.right)
    elif isinstance(node, nodes.List):
        for element in node.elts:
            yield from _bare_generics(element)
    elif _name(node) in GENERICS:
        yield _name(node)


def _is_public(node: nodes.FunctionDef) -> bool:
    """Returns whether node is a public module function or method."""
    if node.name.startswith(("_", "test")) or _util.is_test_module(node):
        return False
    frame = node.parent.frame()
    while isinstance(frame, nodes.ClassDef):
        if frame.name.startswith("_"):
            return False
        frame = frame.parent.frame()
    return isinstance(frame, nodes.Module)


class TypeAnnotationChecker(checkers.BaseChecker):
    """Checks annotations of function signatures."""

    name = "google-type-annotation"
    msgs = {
        "C9016": (
            "Public function '%s' is missing type annotations for: %s",
            "missing-public-annotation",
            "When adding or modifying public APIs, include type"
            " annotations.  self and cls need none, nor does the return"
            " value of __init__.",
        ),
        "C9017": (
            "Parameter '%s' defaults to None; annotate it as '... | None'",
            "implicit-optional",
            "If an argument can be None, it has to be declared: use"
            " explicit X | None instead of implicit 'a: str = None'.",
        ),
        "C9022": (
            "Generic '%s' has no type parameters",
            "bare-generic-annotation",
            "When annotating, specify type parameters for generic types;"
            " otherwise they are assumed to be Any.",
        ),
    }

    def visit_functiondef(self, node: nodes.FunctionDef) -> None:
        """Checks the annotations of a function signature.

        Args:
            node: The function.
        """
        args = node.args
        params = [*args.posonlyargs, *args.args, *args.kwonlyargs]
        notes = [
            *args.posonlyargs_annotations,
            *args.annotations,
            *args.kwonlyargs_annotations,
        ]
        self._check_missing(node, params, notes)
        defaults = [None] * (
            len(args.posonlyargs) + len(args.args) - len(args.defaults)
        )
        defaults += [*args.defaults, *args.kw_defaults]
        for param, note, default in zip(params, notes, defaults, strict=True):
            if (
                note is not None
                and isinstance(default, nodes.Const)
                and default.value is None
                and not _allows_none(note)
            ):
                self.add_message(
                    "implicit-optional", node=note, args=(param.name,)
                )
        extra = [args.varargannotation, args.kwargannotation, node.returns]
        for note in [*notes, *extra]:
            for name in _bare_generics(note):
                self.add_message(
                    "bare-generic-annotation", node=note, args=(name,)
                )

    visit_asyncfunctiondef = visit_functiondef

    def _check_missing(
        self,
        node: nodes.FunctionDef,
        params: list[nodes.AssignName],
        notes: list[nodes.NodeNG | None],
    ) -> None:
        """Flags a public function with unannotated parameters."""
        if not _is_public(node) or node.name.startswith("__"):
            return
        skip_first = node.type in ("method", "classmethod")
        missing = [
            p.name
            for i, (p, note) in enumerate(zip(params, notes, strict=True))
            if note is None and not (i == 0 and skip_first) and p.name != "_"
        ]
        args = node.args
        if args.vararg and args.varargannotation is None:
            missing.append("*" + args.vararg)
        if args.kwarg and args.kwargannotation is None:
            missing.append("**" + args.kwarg)
        if node.returns is None:
            missing.append("return")
        if missing:
            self.add_message(
                "missing-public-annotation",
                node=node,
                args=(node.name, ", ".join(missing)),
            )


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, TypeAnnotationChecker)
