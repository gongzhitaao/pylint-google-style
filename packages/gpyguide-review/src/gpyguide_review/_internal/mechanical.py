"""Runs pylint with the plugin and maps its messages to rule ids."""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys
from collections.abc import Sequence

import gpyguide_review

PLUGINS = (
    "pylint_google_style.import_module,pylint_google_style.relative_import"
)


def check(
    root: pathlib.Path,
    paths: Sequence[str],
    rules: Sequence[gpyguide_review.Rule],
) -> list[gpyguide_review.Finding]:
    """Runs the mechanical rules on files.

    Args:
        root: Directory pylint runs in; paths are relative to it.
        paths: Files to lint.
        rules: Rules; only mechanical ones are used.

    Returns:
        One finding per pylint message, on any line.

    Raises:
        RuntimeError: pylint crashed or was misconfigured.
    """
    by_msg = {m: r for r in rules if r.kind == "mechanical" for m in r.check}
    if not paths or not by_msg:
        return []
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "pylint",
            "--disable=all",
            "--enable=" + ",".join(sorted(by_msg)),
            f"--load-plugins={PLUGINS}",
            "--output-format=json2",
            "--persistent=no",
            *paths,
        ],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode & 1 or proc.returncode >= 32:  # noqa: PLR2004
        raise RuntimeError(f"pylint failed ({proc.returncode}): {proc.stderr}")
    return [
        to_finding(m, by_msg[m["messageId"]], root)
        for m in json.loads(proc.stdout)["messages"]
        if m["messageId"] in by_msg
    ]


def to_finding(
    msg: dict, rule: gpyguide_review.Rule, root: pathlib.Path
) -> gpyguide_review.Finding:
    """Converts one pylint json2 message to a finding.

    Args:
        msg: The pylint message.
        rule: The rule whose check emitted it.
        root: Directory pylint ran in.

    Returns:
        The finding, with a path relative to root.
    """
    path, text, symbol = (
        pathlib.Path(msg["path"]),
        msg["message"],
        msg["symbol"],
    )
    if path.is_absolute():
        path = path.relative_to(root)
    return gpyguide_review.Finding(
        rule_id=rule.id,
        path=str(path),
        line=msg["line"],
        message=f"{text} ({symbol})",
        url=rule.source,
    )
