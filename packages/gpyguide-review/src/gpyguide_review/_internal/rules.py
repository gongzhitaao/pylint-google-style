"""Loads and validates rule files (YAML front matter plus markdown body)."""

from __future__ import annotations

import pathlib
import re
import textwrap
from collections.abc import Sequence
from typing import Any

import yaml

from gpyguide_review import types

GOOGLE_DIR = pathlib.Path(__file__).parent.parent / "rules" / "google"

_ENUMS = {
    "kind": ("mechanical", "soft"),
    "severity": ("nit", "should-fix"),
    "status": ("experimental", "enabled", "retired"),
}
_REQUIRED = ("id", "source", "kind", "check", "scope", "severity", "status")
_SECTION_RE = re.compile(r"^(Statement|Question|Bad|Good):[ \t]*", re.M)
_ID_RE = re.compile(r"^[A-Za-z][A-Za-z0-9.]*(-[A-Za-z0-9.]+)*$")


def load(
    rules_dir: str | pathlib.Path | None = None,
    disabled: Sequence[str] = (),
) -> list[types.Rule]:
    """Loads the Google rules plus an optional project overlay.

    Args:
        rules_dir: Directory of overlay rule files, same schema.
        disabled: Rule ids to drop.

    Returns:
        The rules sorted by id.

    Raises:
        ValueError: A rule file is malformed, an id is duplicated or a
            disabled id is unknown.
    """
    files = sorted(GOOGLE_DIR.glob("*.md"))
    if rules_dir is not None:
        files += sorted(pathlib.Path(rules_dir).glob("*.md"))
    by_id: dict[str, types.Rule] = {}
    for file in files:
        rule = parse(file)
        if rule.id in by_id:
            raise ValueError(
                f"{file}: duplicate rule id {rule.id!r} "
                f"(also in {by_id[rule.id].file})"
            )
        by_id[rule.id] = rule
    unknown = sorted(set(disabled) - by_id.keys())
    if unknown:
        raise ValueError(f"disabled rule ids not found: {unknown}")
    return [by_id[i] for i in sorted(by_id.keys() - set(disabled))]


def parse(file: pathlib.Path) -> types.Rule:
    """Parses one rule file.

    Args:
        file: Path of the markdown rule file.

    Returns:
        The rule.

    Raises:
        ValueError: The file does not follow the rule schema.
    """
    try:
        return _parse(file.read_text(encoding="utf-8"), file)
    except ValueError as e:
        raise ValueError(f"{file}: {e}") from None


def _parse(text: str, file: pathlib.Path) -> types.Rule:
    """Validates front matter and body; errors name the offending field."""
    meta, body = _split_front_matter(text)
    missing = [k for k in _REQUIRED if k not in meta]
    if missing:
        raise ValueError(f"missing front matter keys {missing}")
    unknown = sorted(set(meta) - set(_REQUIRED))
    if unknown:
        raise ValueError(f"unknown front matter keys {unknown}")
    for key, allowed in _ENUMS.items():
        if meta[key] not in allowed:
            raise ValueError(f"{key} is {meta[key]!r}, want one of {allowed}")
    if not isinstance(meta["id"], str) or not _ID_RE.match(meta["id"]):
        raise ValueError("bad id " + repr(meta["id"]))
    check = _str_tuple(meta["check"], "check")
    if (meta["kind"] == "soft") != (check == ("llm",)):
        raise ValueError("soft rules need check: llm, mechanical ones a msg id")
    scope = meta["scope"]
    if not isinstance(scope, dict) or set(scope) - {"nodes", "paths"}:
        raise ValueError("scope must be a mapping with nodes and/or paths")
    sections = _sections(body)
    needed = ["Statement", "Bad", "Good"]
    if meta["kind"] == "soft":
        needed.append("Question")
    empty = [s for s in needed if not sections.get(s)]
    if empty:
        raise ValueError(f"missing body sections {empty}")
    return types.Rule(
        id=meta["id"],
        source=str(meta["source"]),
        kind=meta["kind"],
        check=check,
        nodes=_str_tuple(scope.get("nodes", ["module"]), "scope.nodes"),
        paths=_str_tuple(scope.get("paths", ["**/*.py"]), "scope.paths"),
        severity=meta["severity"],
        status=meta["status"],
        statement=sections["Statement"],
        question=sections.get("Question", ""),
        bad=sections["Bad"],
        good=sections["Good"],
        file=file,
    )


def _split_front_matter(text: str) -> tuple[dict[str, Any], str]:
    if not text.startswith("---\n") or text.count("---\n") < 2:  # noqa: PLR2004
        raise ValueError("no YAML front matter between '---' lines")
    _, front, body = text.split("---\n", 2)
    try:
        meta = yaml.safe_load(front)
    except yaml.YAMLError as e:
        raise ValueError(f"bad YAML front matter: {e}") from None
    if not isinstance(meta, dict):
        raise ValueError("front matter is not a mapping")
    return meta, body


def _sections(body: str) -> dict[str, str]:
    pieces = _SECTION_RE.split(body)
    out = {}
    for name, content in zip(pieces[1::2], pieces[2::2], strict=True):
        if name in ("Bad", "Good"):
            out[name] = textwrap.dedent(content.strip("\n")).rstrip()
        else:
            out[name] = " ".join(content.split())
    return out


def _str_tuple(value: object, key: str) -> tuple[str, ...]:
    values = [value] if isinstance(value, str) else value
    if not isinstance(values, list) or not all(
        isinstance(v, str) for v in values
    ):
        raise ValueError(f"{key} must be a string or a list of strings")
    return tuple(values)
