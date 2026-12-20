"""Fixtures for the checker tests."""

from collections.abc import Callable
import pathlib
import textwrap
from typing import TypeAlias

from pylint import lint
from pylint import reporters
import pytest

Lint: TypeAlias = Callable[..., list[tuple[str, int]]]


@pytest.fixture
def run_lint(tmp_path: pathlib.Path) -> Lint:
    """Returns a function that lints source with one plugin module.

    The function takes the source (dedented), the plugin module name under
    ``pylint_google_style``, the checker name to enable and an optional file
    name, and returns ``(symbol, line)`` pairs.
    """

    def run(
        source: str, module: str, checker: str, filename: str = "example.py"
    ) -> list[tuple[str, int]]:
        path = tmp_path / filename
        path.write_text(textwrap.dedent(source).lstrip("\n"))
        reporter = reporters.CollectingReporter()
        lint.Run(
            [
                f"--load-plugins=pylint_google_style.{module}",
                "--disable=all",
                f"--enable={checker}",
                # CollectingReporter is not picklable for parallel workers.
                "--jobs=1",
                "--persistent=no",
                str(path),
            ],
            reporter=reporter,
            exit=False,
        )
        return sorted((m.symbol, m.line) for m in reporter.messages)

    return run
