"""Picks the soft rules whose scope matches the changed code."""

from __future__ import annotations

import ast
import fnmatch
import io
import tokenize
from collections.abc import Iterable, Sequence

from gpyguide_review import types

_NODE_KINDS = (
    ((ast.FunctionDef, ast.AsyncFunctionDef), "function"),
    ((ast.ClassDef,), "class"),
    ((ast.Import, ast.ImportFrom), "import"),
    ((ast.Raise,), "raise"),
)
ALL_KINDS = frozenset({"module", "comment", *(k for _, k in _NODE_KINDS)})


def touched_kinds(source: str, lines: Iterable[int]) -> frozenset[str]:
    """Finds the node kinds that contain at least one changed line.

    Args:
        source: Full text of the file.
        lines: Changed line numbers.

    Returns:
        Kinds among ALL_KINDS; all of them if the file does not parse.
    """
    lines = frozenset(lines)
    try:
        tree = ast.parse(source)
        tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
    except (SyntaxError, tokenize.TokenError):
        return ALL_KINDS
    kinds = {"module"}
    for node in ast.walk(tree):
        for node_types, kind in _NODE_KINDS:
            if isinstance(node, node_types) and lines.intersection(
                range(node.lineno, node.end_lineno + 1)
            ):
                kinds.add(kind)
    if any(t.type == tokenize.COMMENT and t.start[0] in lines for t in tokens):
        kinds.add("comment")
    return frozenset(kinds)


def soft_rules(
    rules: Sequence[types.Rule], path: str, kinds: frozenset[str]
) -> list[types.Rule]:
    """Returns the live soft rules that apply to a changed file.

    Args:
        rules: All rules.
        path: File path relative to the repo root.
        kinds: Node kinds touched by the change.

    Returns:
        Soft, non-retired rules whose paths and nodes match.
    """
    return [
        r
        for r in rules
        if r.kind == "soft"
        and r.status != "retired"
        and kinds.intersection(r.nodes)
        and any(_path_matches(path, p) for p in r.paths)
    ]


def _path_matches(path: str, pattern: str) -> bool:
    return fnmatch.fnmatch(path, pattern) or fnmatch.fnmatch(
        path, pattern.removeprefix("**/")
    )
