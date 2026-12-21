"""Finds mechanical findings that pylint is known to get wrong.

A suspect finding is reported only if the LLM confirms it (judge.confirm).
"""

from __future__ import annotations

import io
import token
import tokenize
from collections.abc import Sequence

from gpyguide_review import types

# pylint's inconsistent-quotes.  On Python 3.12+ (PEP 701) a string literal in
# an f-string's replacement field is its own STRING token, so pylint flags
# the other quote there, which is ordinary and was required before 3.12.
_QUOTES = "W1405"
# Absent before Python 3.12, where f-strings are single STRING tokens.
_FSTRING_START = getattr(token, "FSTRING_START", None)
_FSTRING_END = getattr(token, "FSTRING_END", None)


def split(
    found: Sequence[types.Finding],
    rules: Sequence[types.Rule],
    sources: dict[str, str],
) -> tuple[list[types.Finding], list[types.Finding]]:
    """Splits mechanical findings into sure and suspect ones.

    Args:
        found: Mechanical findings.
        rules: The rules the findings cite.
        sources: Text of each finding's file, by path.

    Returns:
        The sure findings and the suspect ones.
    """
    quote_ids = {r.id for r in rules if _QUOTES in r.check}
    lines = {path: fstring_field_lines(text) for path, text in sources.items()}
    sure, suspect = [], []
    for f in found:
        in_field = f.line in lines.get(f.path, ())
        (suspect if f.rule_id in quote_ids and in_field else sure).append(f)
    return sure, suspect


def fstring_field_lines(source: str) -> frozenset[int]:
    """Lines with a string literal inside an f-string replacement field.

    Args:
        source: Python source.

    Returns:
        1-based line numbers; empty before Python 3.12 or if the source
        does not tokenize.
    """
    if _FSTRING_START is None:
        return frozenset()
    lines, depth = set(), 0
    try:
        for tok in tokenize.generate_tokens(io.StringIO(source).readline):
            if tok.type == _FSTRING_START:
                depth += 1
            elif tok.type == _FSTRING_END:
                depth -= 1
            elif tok.type == token.STRING and depth:
                # The literal parts of an f-string are FSTRING_MIDDLE, so a
                # STRING inside one sits in a replacement field.
                lines.update(range(tok.start[0], tok.end[0] + 1))
    except (tokenize.TokenError, SyntaxError):
        return frozenset()
    return frozenset(lines)
