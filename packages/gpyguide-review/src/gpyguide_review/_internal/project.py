"""Reads the settings a project overrides from its own config files."""

from __future__ import annotations

import configparser
import pathlib
import tomllib
from typing import Any

GOOGLE_LINE_LENGTH = 80

_PYLINT_INI = (
    (".pylintrc", ("format", "FORMAT")),
    ("pylintrc", ("format", "FORMAT")),
    ("setup.cfg", ("pylint.format", "pylint.FORMAT")),
)


def line_length(root: pathlib.Path) -> int:
    """The project's maximum line length.

    The first of pylint's ``max-line-length``, ruff's ``line-length`` and
    black's ``line-length`` that the project sets: pylint first, since it
    reports the message.

    Args:
        root: The project root, where its config files are.

    Returns:
        The limit, or Google's 80 when the project sets none.
    """
    pyproject = _toml(root / "pyproject.toml")
    tool = pyproject.get("tool", {})
    pylint = tool.get("pylint", {})
    candidates = [
        *(
            section.get("max-line-length")
            for section in (pylint.get("format", {}), pylint.get("FORMAT", {}))
        ),
        pylint.get("max-line-length"),
        *(_ini(root / name, sections) for name, sections in _PYLINT_INI),
        _toml(root / "ruff.toml").get("line-length"),
        _toml(root / ".ruff.toml").get("line-length"),
        tool.get("ruff", {}).get("line-length"),
        tool.get("black", {}).get("line-length"),
    ]
    for value in candidates:
        if value is not None:
            return int(value)
    return GOOGLE_LINE_LENGTH


def _toml(path: pathlib.Path) -> dict[str, Any]:
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return {}


def _ini(path: pathlib.Path, sections: tuple[str, ...]) -> str | None:
    parser = configparser.ConfigParser(interpolation=None)
    try:
        parser.read(path, encoding="utf-8")
    except configparser.Error:
        return None
    for section in sections:
        if parser.has_option(section, "max-line-length"):
            return parser.get(section, "max-line-length")
    return None
