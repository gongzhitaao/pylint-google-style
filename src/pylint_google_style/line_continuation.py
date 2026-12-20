"""No backslash line continuation; no trailing comma before a closing bracket.

See:
https://google.github.io/styleguide/pyguide.html#32-line-length
https://google.github.io/styleguide/pyguide.html#341-trailing-commas-in-sequences-of-items
"""

import keyword
import tokenize

from pylint import checkers
from pylint import lint

from pylint_google_style import _util

_LINE_ENDS = frozenset(
    {
        tokenize.NEWLINE,
        tokenize.NL,
        tokenize.ENCODING,
        tokenize.INDENT,
        tokenize.DEDENT,
    }
)
_CALLABLE_ENDS = frozenset({")", "]"})


def _is_tuple_paren(prev: tokenize.TokenInfo | None) -> bool:
    """Returns whether a '(' after prev opens a tuple, not a call."""
    if prev is None:
        return True
    if prev.type == tokenize.NAME:
        return keyword.iskeyword(prev.string)
    if prev.type == tokenize.STRING:
        return False
    return prev.string not in _CALLABLE_ENDS


class LineContinuationChecker(checkers.BaseTokenChecker):
    """Flags backslash continuations and same-line trailing commas."""

    name = "google-line-continuation"
    msgs = {
        "C9024": (
            "Use implicit line joining inside brackets instead of a backslash",
            "backslash-continuation",
            "Do not use a backslash for explicit line continuation.  Make"
            " use of Python's implicit line joining inside parentheses,"
            " brackets and braces.",
        ),
        "C9025": (
            "Trailing comma before '%s' on the same line",
            "trailing-comma-same-line",
            "Trailing commas are recommended only when the closing"
            " container token does not appear on the same line as the"
            " final element, and for tuples with a single element.",
        ),
    }

    def process_tokens(self, tokens: list[tokenize.TokenInfo]) -> None:
        """Checks line ends and closing brackets.

        Args:
            tokens: The module's tokens.
        """
        stack: list[list] = []  # [is_tuple_paren, commas] per open bracket
        prev = None
        for tok in tokens:
            if (
                prev is not None
                and tok.start[0] > prev.end[0]
                and prev.type not in _LINE_ENDS
                and tok.type not in (tokenize.ENDMARKER, tokenize.DEDENT)
            ):
                self.add_message("backslash-continuation", line=prev.end[0])
            if tok.type == tokenize.OP:
                if tok.string in "([{":
                    stack.append(
                        [tok.string == "(" and _is_tuple_paren(prev), 0]
                    )
                elif tok.string == "," and stack:
                    stack[-1][1] += 1
                elif tok.string in ")]}" and stack:
                    is_tuple, commas = stack.pop()
                    if (
                        prev is not None
                        and prev.string == ","
                        and prev.end[0] == tok.start[0]
                        and not (is_tuple and commas == 1)
                    ):
                        self.add_message(
                            "trailing-comma-same-line",
                            line=tok.start[0],
                            args=(tok.string,),
                        )
            prev = tok


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, LineContinuationChecker)
