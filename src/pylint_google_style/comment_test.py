"""Tests for the comment checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            x = 1 # comment
            y = 2  #comment
            #!not a shebang
        """,
        [
            ("comment-spacing", 1),
            ("comment-spacing", 2),
            ("comment-spacing", 3),
        ],
    ),
    (
        """\
            #!/usr/bin/env python3
            # A comment.
            x = 1  # Fine.
            #: Sphinx attribute doc.
            ##########
        """,
        [],
    ),
    (
        """\
            # TODO: fix this
            # TODO(jdoe): later
            # TODO(b/123) no colon
        """,
        [("todo-format", 1), ("todo-format", 2), ("todo-format", 3)],
    ),
    (
        """\
            # TODO(example.com/12345): Investigate cpufreq.
            # TODO(ABC-123): Track it.
            # Not a todo marker: see TODO list.
        """,
        [],
    ),
    (
        """\
            value = compute()  # type: int
            other = compute()  # type: ignore[misc]
        """,
        [("type-comment", 1)],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_comment(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert run_lint(source, "comment", "google-comment") == expected
