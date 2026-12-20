"""Turns git diffs or file lists into changed Python files and lines."""

import dataclasses
import pathlib
import re
import subprocess

_DEFAULT_BASES = ("origin/main", "origin/dev")
_HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")


@dataclasses.dataclass(frozen=True)
class FileDiff:
    """Changed lines of one file, relative to the repo root."""

    path: str
    hunks: str
    lines: frozenset[int]


def changed_files(
    repo: pathlib.Path,
    base: str | None,
    staged: bool,
    files: tuple[str, ...],
) -> tuple[pathlib.Path, list[FileDiff]]:
    """Collects changed Python files.

    Args:
        repo: Any path inside the git repo.
        base: Ref to diff against; None tries origin/main then origin/dev.
        staged: Diff the index against HEAD.
        files: Whole files to review instead of a diff.

    Returns:
        The repo root and the changed files.
    """
    root = pathlib.Path(_git(repo, "rev-parse", "--show-toplevel").strip())
    root = root.resolve()
    if files:
        return root, [_whole_file(root, repo, f) for f in files]
    args = ["diff", "--no-color", "--diff-filter=d", "-U3"]
    args += ["--cached"] if staged else [_merge_base(root, base)]
    return root, parse(_git(root, *args, "--", "*.py"))


def parse(text: str) -> list[FileDiff]:
    """Parses a unified diff into added line numbers per file.

    Args:
        text: Output of git diff.

    Returns:
        One FileDiff per file with at least one added line.
    """
    out = []
    for chunk in re.split(r"^diff --git ", text, flags=re.MULTILINE)[1:]:
        match = re.search(r"^\+\+\+ b/(.+)$", chunk, re.MULTILINE)
        if not match:
            continue
        hunks = chunk[chunk.find("\n@@") + 1 :]
        lines = _added_lines(hunks)
        if lines:
            out.append(FileDiff(match.group(1), hunks, lines))
    return out


def _added_lines(hunks: str) -> frozenset[int]:
    lines, lineno = set(), 0
    for line in hunks.splitlines():
        if match := _HUNK_RE.match(line):
            lineno = int(match.group(1))
        elif line.startswith("+"):
            lines.add(lineno)
            lineno += 1
        elif line.startswith(" "):
            lineno += 1
    return frozenset(lines)


def _whole_file(root: pathlib.Path, cwd: pathlib.Path, name: str) -> FileDiff:
    path = (cwd / name).resolve()
    text = path.read_text(encoding="utf-8")
    count = len(text.splitlines())
    return FileDiff(
        str(path.relative_to(root)), text, frozenset(range(1, count + 1))
    )


def _merge_base(root: pathlib.Path, base: str | None) -> str:
    for ref in [base] if base else _DEFAULT_BASES:
        try:
            return _git(root, "merge-base", ref, "HEAD").strip()
        except subprocess.CalledProcessError:
            continue
    raise ValueError(f"no merge base with {base or _DEFAULT_BASES}")


def _git(cwd: pathlib.Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
