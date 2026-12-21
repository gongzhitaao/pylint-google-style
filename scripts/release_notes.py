"""Print the release notes of a version, taken from ``CHANGELOG.md``.

With ``--pr``, print the body of the release PR instead.  Usage::

    python scripts/release_notes.py [--pr] VERSION [CHANGELOG]
"""

import pathlib
import sys

PR_MARKER = "<!-- claude-projects-attribution -->"


def notes(changelog: str, version: str) -> str:
    """Returns the ``CHANGELOG.md`` section of a version, without its heading.

    Raises:
        ValueError: The changelog has no section for the version.
    """
    lines = changelog.splitlines()
    heading = f"## [{version}]"
    for start, line in enumerate(lines):
        if line == heading or line.startswith(heading + " "):
            break
    else:
        raise ValueError(f"no CHANGELOG.md section for {version}")
    end = start + 1
    while end < len(lines) and not lines[end].startswith("## "):
        end += 1
    return "\n".join(lines[start + 1 : end]).strip() + "\n"


def pr_body(version: str, section: str) -> str:
    """Returns the body of the release PR for a version."""
    return (
        f"{PR_MARKER}\n"
        f"Merging this PR tags `v{version}`, creates the GitHub Release and "
        "publishes to PyPI.  It is rebuilt on every push to `main` while "
        "`changelog.d/` holds fragments.\n\n"
        f"{section}"
    )


def main(args: list[str]) -> None:
    """Prints the notes, or the PR body with ``--pr``."""
    pr = args[:1] == ["--pr"]
    version, *rest = args[1:] if pr else args
    path = pathlib.Path(rest[0] if rest else "CHANGELOG.md")
    section = notes(path.read_text(encoding="utf-8"), version)
    print(pr_body(version, section) if pr else section, end="")


if __name__ == "__main__":
    main(sys.argv[1:])
