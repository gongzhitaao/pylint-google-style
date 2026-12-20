"""Helpers shared by the checkers: registration, docstrings and test files."""

import os
import re

from astroid import nodes
from pylint import checkers
from pylint import lint

# Google docstring section headers this package reads.
_SECTIONS = frozenset(
    {
        "Args",
        "Arguments",
        "Attributes",
        "Example",
        "Examples",
        "Note",
        "Notes",
        "Raises",
        "Returns",
        "See Also",
        "Todo",
        "Warning",
        "Warnings",
        "Yields",
    }
)
_HEADER_RE = re.compile(r"^(\s*)([A-Z][A-Za-z ]*):\s*$")
_ENTRY_RE = re.compile(r"\s*(?:[-*]\s+)?(\*{0,2}\w+)\s*(\([^)]*\))?\s*:")


def register_once(
    linter: lint.PyLinter, checker_cls: type[checkers.BaseChecker]
) -> None:
    """Registers a checker unless the linter already has one of its class.

    Under the parallel runner (``pylint -j 2``) pylint re-imports plugins in
    each worker on top of the checkers carried over in the pickled linter;
    without this guard every message would be emitted twice.

    Args:
        linter: The pylint linter instance.
        checker_cls: The checker class to register.
    """
    if not any(isinstance(c, checker_cls) for c in linter.get_checkers()):
        linter.register_checker(checker_cls(linter))


def is_test_module(node: nodes.NodeNG) -> bool:
    """Returns whether node is in a test module (``*_test.py``, ``test_*``).

    Args:
        node: Any node of the module.
    """
    name = os.path.basename(node.root().file or "")
    return (
        name.endswith("_test.py")
        or name.startswith("test_")
        or name == "conftest.py"
    )


def docstring(node: nodes.NodeNG) -> str | None:
    """Returns the docstring of a module, class or function, if any.

    Args:
        node: The module, class or function node.
    """
    doc = getattr(node, "doc_node", None)
    return doc.value if doc is not None else None


def sections(doc: str) -> dict[str, list[str]]:
    """Splits a Google-style docstring into its sections.

    Args:
        doc: The docstring text.

    Returns:
        Section header (e.g. ``Args``) to the lines under it.
    """
    out: dict[str, list[str]] = {}
    current, base = None, 0
    for line in doc.splitlines()[1:]:
        match = _HEADER_RE.match(line)
        if match and match.group(2) in _SECTIONS:
            current, base = match.group(2), len(match.group(1))
            out[current] = []
        elif current is not None:
            if line.strip() and _indent(line) <= base:
                current = None
            else:
                out[current].append(line)
    return out


def entry_names(lines: list[str]) -> list[str]:
    """Returns the names an Args-style section documents, stars stripped.

    Args:
        lines: The lines of one section.
    """
    indents = [_indent(line) for line in lines if line.strip()]
    if not indents:
        return []
    first = min(indents)
    names = []
    for line in lines:
        if line.strip() and _indent(line) == first:
            match = _ENTRY_RE.match(line)
            if match:
                names.append(match.group(1).lstrip("*"))
    return names


def _indent(line: str) -> int:
    """Returns the number of leading spaces of line."""
    return len(line) - len(line.lstrip())


def source_lines(node: nodes.NodeNG) -> list[str]:
    """Returns the physical lines of the module that holds node.

    Args:
        node: Any node of the module.
    """
    module = node.root()
    with module.stream() as stream:
        return (
            stream.read().decode(module.file_encoding or "utf-8").splitlines()
        )


def decorator_names(node: nodes.FunctionDef | nodes.ClassDef) -> list[str]:
    """Returns the last dotted part of each decorator, calls unwrapped.

    Args:
        node: The decorated function or class.
    """
    names = []
    for decorator in node.decorators.nodes if node.decorators else ():
        target = (
            decorator.func if isinstance(decorator, nodes.Call) else decorator
        )
        if isinstance(target, nodes.Name):
            names.append(target.name)
        elif isinstance(target, nodes.Attribute):
            names.append(target.attrname)
    return names


def is_builtin(node: nodes.Name) -> bool:
    """Returns whether a name refers to a builtin (it is not shadowed).

    Args:
        node: The name.
    """
    scope, _ = node.lookup(node.name)
    return isinstance(scope, nodes.Module) and scope.name == "builtins"
