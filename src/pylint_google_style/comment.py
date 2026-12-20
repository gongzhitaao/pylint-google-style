"""TODO format and type comments.

See:
https://google.github.io/styleguide/pyguide.html#312-todo-comments
https://google.github.io/styleguide/pyguide.html#3198-typing-variables
"""

import re
import tokenize

from pylint import checkers
from pylint import lint

from pylint_google_style import _util

_TODO_RE = re.compile(r"#+\s*TODO\b")
_GOOD_TODO_RE = re.compile(r"#\s*TODO\(([^()\s][^()]*)\): \S")
_PERSON_RE = re.compile(r"[A-Za-z][\w.-]*")
_TYPE_COMMENT_RE = re.compile(r"#\s*type:\s*(?!ignore\b)\S")


def _todo_problem(text: str) -> str | None:
    """Returns what is wrong with a TODO comment, None if it is fine."""
    match = _GOOD_TODO_RE.match(text)
    if not match:
        return "be '# TODO(link): explanation'"
    context = match.group(1)
    if _PERSON_RE.fullmatch(context) and not re.search(r"[\d/]", context):
        return "refer to an issue or link, not a person"
    return None


class CommentChecker(checkers.BaseTokenChecker):
    """Checks TODO comments and type comments."""

    name = "google-comment"
    msgs = {
        "C9040": (
            "TODO comment should %s",
            "todo-format",
            "A TODO comment begins with the word TODO in all caps, and a"
            " parenthesized link to a resource that contains the context,"
            " ideally a bug reference, followed by a colon and an"
            " explanatory string.",
        ),
        "C9041": (
            "Use an annotated assignment instead of a type comment",
            "type-comment",
            "Do not add any more uses of a '# type: <type name>' comment;"
            " annotate the assignment instead.",
        ),
    }

    def process_tokens(self, tokens: list[tokenize.TokenInfo]) -> None:
        """Checks every comment token.

        Args:
            tokens: The module's tokens.
        """
        for tok in tokens:
            if tok.type != tokenize.COMMENT:
                continue
            text, line = tok.string, tok.start[0]
            if _TODO_RE.match(text):
                problem = _todo_problem(text)
                if problem:
                    self.add_message("todo-format", line=line, args=(problem,))
            if _TYPE_COMMENT_RE.match(text):
                self.add_message("type-comment", line=line)


def register(linter: lint.PyLinter) -> None:
    """Registers the checker.

    Args:
        linter: The pylint linter instance.
    """
    _util.register_once(linter, CommentChecker)
