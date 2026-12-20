"""Tests for the resource checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            def f(path):
                return open(path).read()
        """,
        [("unmanaged-open", 2)],
    ),
    (
        """\
            import contextlib
            import io
            def f(path, stack):
                with open(path) as handle:
                    data = handle.read()
                with contextlib.closing(io.open(path)) as other:
                    other.read()
                kept = stack.enter_context(open(path))
                log = open(path)
                try:
                    log.read()
                finally:
                    log.close()
                return data, kept
        """,
        [],
    ),
    (
        """\
            class Log:
                def __init__(self, path):
                    self._file = open(path)
                    self.other: object = open(path)


            def make(path):
                return open(path)
        """,
        [],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_resource(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert run_lint(source, "resource", "google-resource") == expected
