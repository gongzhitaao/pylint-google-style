"""Tests for the shebang checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            #!/usr/bin/python
            if __name__ == '__main__':
                main()
        """,
        [("shebang", 1)],
    ),
    (
        """\
            #!/usr/bin/env python3
            VALUE = 1
        """,
        [("shebang", 1)],
    ),
    (
        """\
            #!/usr/bin/env python3
            if __name__ == "__main__":
                main()
        """,
        [],
    ),
    (
        """\
            VALUE = 1
        """,
        [],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_shebang(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert run_lint(source, "shebang", "google-shebang") == expected
