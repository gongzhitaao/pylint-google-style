"""Runs pylint with the plugin and maps its messages to rule ids."""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys
from collections.abc import Sequence
from typing import Any

from gpyguide_review import types
from gpyguide_review._internal import project

_PLUGIN_MODULES = (
    "accessor",
    "class_docstring",
    "comment",
    "comprehension",
    "conditional_expression",
    "decorator",
    "default_iterator",
    "docstring",
    "exception_name",
    "implicit_false",
    "import_format",
    "import_module",
    "lambda_function",
    "main_guard",
    "naming",
    "nested_function",
    "relative_import",
    "resource",
    "shebang",
    "string_format",
    "type_alias",
    "type_annotation",
)
PLUGINS = ",".join(
    [f"pylint_google_style.{m}" for m in _PLUGIN_MODULES]
    + [f"pylint.extensions.{m}" for m in ("docparams", "docstyle", "typing")]
)

# Settings from Google's pylintrc (https://google.github.io/styleguide/pylintrc)
# that the mapped messages depend on; they override the project's pylintrc.
# The line length is the exception: it comes from the project (project.py).
GOOGLE_OPTIONS = (
    r"--ignore-long-lines=(?x)(^\s*(\#\ )?<?https?://\S+>?$|"
    r"^\s*(from\s+\S+\s+)?import\s+.+$)",
    "--single-line-if-stmt=y",
    "--check-quote-consistency=y",
    "--good-names=main,_",
    r"--dummy-variables-rgx=^\*{0,2}(_$|unused_|dummy_)",
    "--logging-modules=logging,absl.logging",
    "--default-docstring-type=google",
    "--no-docstring-rgx=(_.*|main|test.*|.*test|.*Test)$",
    r"--function-rgx=^(?:(?P<exempt>setUp|tearDown|setUpModule|"
    r"tearDownModule)|(?P<camel_case>_?[A-Z][a-zA-Z0-9]*)|"
    r"(?P<snake_case>_?[a-z][a-z0-9_]*))$",
    r"--variable-rgx=^[a-z][a-z0-9_]*$",
    r"--const-rgx=^(_?[A-Z][A-Z0-9_]*|__[a-z0-9_]+__|_?[a-z][a-z0-9_]*)$",
    r"--attr-rgx=^_{0,2}[a-z][a-z0-9_]*$",
    r"--argument-rgx=^[a-z][a-z0-9_]*$",
    r"--class-attribute-rgx=^(_?[A-Z][A-Z0-9_]*|__[a-z0-9_]+__|"
    r"_?[a-z][a-z0-9_]*)$",
    r"--inlinevar-rgx=^[a-z][a-z0-9_]*$",
    r"--class-rgx=^_?[A-Z][a-zA-Z0-9]*$",
    r"--module-rgx=^(_?[a-z][a-z0-9_]*|__init__)$",
    r"--method-rgx=(?x)^(?:(?P<exempt>_[a-z0-9_]+__|runTest|setUp|tearDown|"
    r"setUpTestCase|tearDownTestCase|setupSelf|tearDownClass|setUpClass|"
    r"(test|assert)_*[A-Z0-9][a-zA-Z0-9_]*|next)|"
    r"(?P<camel_case>_{0,2}[A-Z][a-zA-Z0-9_]*)|"
    r"(?P<snake_case>_{0,2}[a-z][a-z0-9_]*))$",
)


def check(
    root: pathlib.Path,
    paths: Sequence[str],
    rules: Sequence[types.Rule],
) -> list[types.Finding]:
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
    by_msg = {}
    for rule in rules:
        if rule.kind == "mechanical":
            by_msg.update(dict.fromkeys(rule.check, rule))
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
            *GOOGLE_OPTIONS,
            f"--max-line-length={project.line_length(root)}",
            *_py_version(root),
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


def _py_version(root: pathlib.Path) -> list[str]:
    """--py-version for the project's oldest Python, if it says.

    pylint otherwise assumes the running interpreter, and on 3.12+ counts
    the strings inside f-string replacement fields when it decides which
    quote a module prefers (inconsistent-quotes).
    """
    version = project.min_python(root)
    return [f"--py-version={version}"] if version else []


def to_finding(
    msg: dict[str, Any], rule: types.Rule, root: pathlib.Path
) -> types.Finding:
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
    return types.Finding(
        rule_id=rule.id,
        path=str(path),
        line=msg["line"],
        message=f"{text} ({symbol})",
        url=rule.source,
    )
