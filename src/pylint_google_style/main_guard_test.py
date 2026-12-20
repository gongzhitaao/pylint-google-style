"""Tests for the main_guard checker."""

import pytest

from pylint_google_style import conftest

_CASES = [
    (
        """\
            def main():
                pass


            main()
        """,
        [("main-guard", 5)],
    ),
    (
        """\
            import sys
            def main():
                pass


            if __name__ == '__main__':
                args = sys.argv
                main()
        """,
        [("main-guard", 6)],
    ),
    (
        """\
            import sys
            def main():
                pass


            if __name__ == "__main__":
                sys.exit(main())
        """,
        [],
    ),
    (
        """\
            def main():
                pass


            if '__main__' == __name__:
                raise SystemExit(main())
        """,
        [],
    ),
]


@pytest.mark.parametrize(("source", "expected"), _CASES)
def test_main_guard(
    run_lint: conftest.Lint, source: str, expected: list[tuple[str, int]]
) -> None:
    """The checker reports exactly the expected (symbol, line) pairs."""
    assert run_lint(source, "main_guard", "google-main-guard") == expected
