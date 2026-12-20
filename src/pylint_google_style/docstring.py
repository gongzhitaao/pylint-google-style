"""Docstring summary lines and Returns/Yields sections.

See: https://google.github.io/styleguide/pyguide.html#381-docstrings,
https://google.github.io/styleguide/pyguide.html#383-functions-and-methods
and https://google.github.io/styleguide/pyguide.html#294-decision
"""

import re

from astroid import nodes
from pylint import checkers
from pylint import lint

from pylint_google_style import _util

_RETURNS_RE = re.compile(r"^\s*(Returns?|Yields?)\s*:", re.MULTILINE)
_PROPERTIES = frozenset({"cached_property", "property"})


def _returns_value(node: nodes.FunctionDef) -> bool:
    return any(
        ret.value is not None
        and not (isinstance(ret.value, nodes.Const) and ret.value.value is None)
        for ret in node.nodes_of_class(
            nodes.Return, skip_klass=(nodes.FunctionDef, nodes.ClassDef)
        )
    )


class DocstringChecker(checkers.BaseChecker):
    """Checks docstring summaries and the Returns and Yields sections."""

    name = "google-docstring"
    msgs = {
        "C9032": (
            "Docstring summary %s",
            "docstring-summary",
            "A docstring starts with a summary line (one physical line not"
            " exceeding 80 characters) terminated by a period, question"
            " mark, or exclamation point, followed by a blank line when"
            " there is more.",
        ),
        "C9033": (
            "Docstring of '%s' has sections but no Returns: section",
            "docstring-missing-returns",
            "Describe the return value in a Returns: section, unless the"
            " function only returns None or the docstring starts with"
            " 'Returns' and that sentence describes the value.",
        ),
        "C9034": (
            "Generator '%s' should document what it yields in a Yields:"
            " section",
            "docstring-generator-returns",
            "Use 'Yields:' rather than 'Returns:' in the docstring for"
            " generator functions.",
        ),
        "C9035": (
            "Property docstring should describe the attribute ('The"
            " ...'), not start with '%s'",
            "property-docstring-style",
            "The docstring for a @property data descriptor should use the"
            " same style as the docstring for an attribute or a function"
            " argument: 'The Bigtable path.', not 'Returns the Bigtable"
            " path.'.",
        ),
    }

    def visit_module(self, node: nodes.Module) -> None:
        """Checks the module docstring summary.

        Args:
            node: The module.
        """
        self._check_summary(node)

    visit_classdef = visit_module

    def visit_functiondef(self, node: nodes.FunctionDef) -> None:
        """Checks a function docstring.

        Args:
            node: The function.
        """
        self._check_summary(node)
        doc = _util.docstring(node)
        if not doc:
            return
        summary = doc.strip().split(None, 1)[0] if doc.strip() else ""
        decorators = _util.decorator_names(node)
        if _PROPERTIES.intersection(decorators):
            if summary in ("Returns", "Return", "Gets", "Get"):
                self.add_message(
                    "property-docstring-style", node=node, args=(summary,)
                )
            return
        sections = _util.sections(doc)
        has_sections = bool({"Args", "Arguments", "Raises"} & sections.keys())
        if node.is_generator():
            if any("contextmanager" in d or d == "fixture" for d in decorators):
                return
            if ("Returns" in sections and "Yields" not in sections) or (
                has_sections
                and not _RETURNS_RE.search(doc)
                and not summary.startswith("Yield")
            ):
                self.add_message(
                    "docstring-generator-returns", node=node, args=(node.name,)
                )
        elif (
            has_sections
            and _returns_value(node)
            and not _RETURNS_RE.search(doc)
            and not summary.startswith("Return")
        ):
            self.add_message(
                "docstring-missing-returns", node=node, args=(node.name,)
            )

    visit_asyncfunctiondef = visit_functiondef

    def _check_summary(self, node: nodes.NodeNG) -> None:
        """Flags a docstring summary that wraps or lacks an end mark."""
        doc = _util.docstring(node)
        if not doc or not doc.strip():
            return
        lines = doc.strip().split("\n")
        first = lines[0].strip()
        if len(lines) > 1 and lines[1].strip():
            why = "must fit on one line, followed by a blank line"
        elif first[-1] not in ".?!":
            why = "must end with a period, question mark or exclamation point"
        else:
            return
        self.add_message("docstring-summary", node=node.doc_node, args=(why,))


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, DocstringChecker)
