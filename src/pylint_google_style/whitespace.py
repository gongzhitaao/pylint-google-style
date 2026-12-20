"""Whitespace around brackets, punctuation and operators.

See: https://google.github.io/styleguide/pyguide.html#36-whitespace and
https://google.github.io/styleguide/pyguide.html#3194-default-values
"""

import dataclasses
import keyword
import tokenize

from pylint import checkers
from pylint import lint

from pylint_google_style import _util

# Operators that take exactly one space on either side.
_SPACED = frozenset(
    {
        "!=",
        "%=",
        "&=",
        "**=",
        "*=",
        "+=",
        "-=",
        "->",
        "//=",
        "/=",
        ":=",
        "<",
        "<<=",
        "<=",
        "==",
        ">",
        ">=",
        ">>=",
        "@=",
        "^=",
        "|=",
    }
)
_NO_CODE = frozenset(
    {
        tokenize.NEWLINE,
        tokenize.NL,
        tokenize.COMMENT,
        tokenize.ENDMARKER,
        tokenize.INDENT,
        tokenize.DEDENT,
    }
)
_FSTRING_START = frozenset(
    getattr(tokenize, n)
    for n in ("FSTRING_START", "TSTRING_START")
    if hasattr(tokenize, n)
)
_FSTRING_END = frozenset(
    getattr(tokenize, n)
    for n in ("FSTRING_END", "TSTRING_END")
    if hasattr(tokenize, n)
)


@dataclasses.dataclass
class _Bracket:
    """An open bracket, or the statement level when char is empty."""

    char: str
    def_params: bool = False
    annotated: bool = False
    lambdas: int = 0


def _gap(left: tokenize.TokenInfo, right: tokenize.TokenInfo) -> int | None:
    """Returns the spaces between two tokens, None if on different lines."""
    if left.end[0] != right.start[0]:
        return None
    return right.start[1] - left.end[1]


def _is_name(tok: tokenize.TokenInfo) -> bool:
    """Returns whether tok is an identifier, not a keyword."""
    return (
        tok.type == tokenize.NAME
        and not keyword.iskeyword(tok.string)
        and not keyword.issoftkeyword(tok.string)
    )


class WhitespaceChecker(checkers.BaseTokenChecker):
    """Checks spaces around brackets, punctuation and operators."""

    name = "google-whitespace"
    msgs = {
        "C9027": (
            "No whitespace %s",
            "whitespace-in-brackets",
            "No whitespace inside parentheses, brackets or braces.",
        ),
        "C9028": (
            "%s whitespace %s '%s'",
            "whitespace-around-punctuation",
            "No whitespace before a comma, semicolon, or colon.  Do use"
            " whitespace after a comma, semicolon, or colon, except at the"
            " end of the line.",
        ),
        "C9029": (
            "No whitespace before the '%s' of a call or subscript",
            "whitespace-before-bracket",
            "No whitespace before the open paren/bracket that starts an"
            " argument list, indexing or slicing.",
        ),
        "C9030": (
            "%s around '%s'",
            "operator-spacing",
            "Surround assignment, comparison and augmented assignment"
            " operators with a single space.  Never use spaces around = for"
            " a keyword argument or an unannotated default; do use them for"
            " an annotated default.  Don't align tokens with extra spaces.",
        ),
    }

    def process_tokens(self, tokens: list[tokenize.TokenInfo]) -> None:
        """Checks the spacing of every operator token outside f-strings.

        Args:
            tokens: The module's tokens.
        """
        toks = [t for t in tokens if t.type != tokenize.ENCODING]
        stack = [_Bracket("")]
        in_fstring = 0
        for i, tok in enumerate(toks):
            if tok.type in _FSTRING_START:
                in_fstring += 1
            elif tok.type in _FSTRING_END:
                in_fstring -= 1
            if in_fstring or tok.type not in (tokenize.OP, tokenize.NAME):
                continue
            prev = toks[i - 1] if i else None
            nxt = toks[i + 1] if i + 1 < len(toks) else None
            if tok.string == "lambda":
                stack[-1].lambdas += 1
            elif tok.type == tokenize.OP:
                is_def = i >= 2 and toks[i - 2].string == "def"  # noqa: PLR2004
                self._check_op(tok, prev, nxt, stack, is_def)

    def _check_op(
        self,
        tok: tokenize.TokenInfo,
        prev: tokenize.TokenInfo | None,
        nxt: tokenize.TokenInfo | None,
        stack: list[_Bracket],
        after_def_name: bool,
    ) -> None:
        """Checks one operator token and tracks the open brackets."""
        top, text = stack[-1], tok.string
        if text in "([{":
            self._check_open(tok, prev, nxt)
            stack.append(
                _Bracket(text, def_params=text == "(" and after_def_name)
            )
        elif text in ")]}":
            if prev is not None and prev.type not in _NO_CODE:
                self._check_close(tok, prev)
            if len(stack) > 1:
                stack.pop()
        elif text in ",;:":
            lambda_colon = text == ":" and top.lambdas > 0
            if not (text == ":" and top.char == "[" and not lambda_colon):
                self._check_punctuation(tok, prev, nxt)
            if lambda_colon:
                top.lambdas -= 1
            elif text == ",":
                top.annotated = False
            elif text == ":" and top.def_params:
                top.annotated = True
        elif text == "=":
            self._check_equals(tok, prev, nxt, top)
        elif text in _SPACED:
            self._check_exactly_one(tok, prev, nxt, "Use one space")

    def _check_open(
        self,
        tok: tokenize.TokenInfo,
        prev: tokenize.TokenInfo | None,
        nxt: tokenize.TokenInfo | None,
    ) -> None:
        """Checks the spaces before and after an opening bracket."""
        if (
            prev is not None
            and tok.string in "(["
            and (_is_name(prev) or prev.string in (")", "]"))
            and _gap(prev, tok)
        ):
            self.add_message(
                "whitespace-before-bracket",
                line=tok.start[0],
                args=(tok.string,),
            )
        if nxt is not None and nxt.type not in _NO_CODE and _gap(tok, nxt):
            self.add_message(
                "whitespace-in-brackets",
                line=tok.start[0],
                args=(f"after '{tok.string}'",),
            )

    def _check_close(
        self, tok: tokenize.TokenInfo, prev: tokenize.TokenInfo
    ) -> None:
        """Checks the space before a closing bracket."""
        if _gap(prev, tok):
            self.add_message(
                "whitespace-in-brackets",
                line=tok.start[0],
                args=(f"before '{tok.string}'",),
            )

    def _check_punctuation(
        self,
        tok: tokenize.TokenInfo,
        prev: tokenize.TokenInfo | None,
        nxt: tokenize.TokenInfo | None,
    ) -> None:
        """Checks the spaces around a comma, semicolon or colon."""
        if prev is not None and prev.type not in _NO_CODE and _gap(prev, tok):
            self.add_message(
                "whitespace-around-punctuation",
                line=tok.start[0],
                args=("No", "before", tok.string),
            )
        if (
            nxt is not None
            and nxt.type not in _NO_CODE
            and nxt.string not in (")", "]", "}")
            and _gap(tok, nxt) == 0
        ):
            self.add_message(
                "whitespace-around-punctuation",
                line=tok.start[0],
                args=("Missing", "after", tok.string),
            )

    def _check_equals(
        self,
        tok: tokenize.TokenInfo,
        prev: tokenize.TokenInfo | None,
        nxt: tokenize.TokenInfo | None,
        top: _Bracket,
    ) -> None:
        """Checks the spaces around '=' for its context."""
        if top.lambdas or (top.char == "(" and not top.annotated):
            if (prev is not None and _gap(prev, tok)) or (
                nxt is not None and _gap(tok, nxt)
            ):
                self.add_message(
                    "operator-spacing",
                    line=tok.start[0],
                    args=("No spaces for a keyword or default value", "="),
                )
        elif top.char in ("", "("):
            self._check_exactly_one(tok, prev, nxt, "Use one space")

    def _check_exactly_one(
        self,
        tok: tokenize.TokenInfo,
        prev: tokenize.TokenInfo | None,
        nxt: tokenize.TokenInfo | None,
        what: str,
    ) -> None:
        """Flags an operator without exactly one space each side."""
        gaps = [
            _gap(prev, tok) if prev is not None else None,
            _gap(tok, nxt)
            if nxt is not None and nxt.type not in _NO_CODE
            else None,
        ]
        if any(g is not None and g != 1 for g in gaps):
            self.add_message(
                "operator-spacing", line=tok.start[0], args=(what, tok.string)
            )


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, WhitespaceChecker)
