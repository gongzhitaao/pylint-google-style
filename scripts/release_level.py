"""Print the version bump level that the pending changelog fragments need.

Prints ``minor`` or ``patch``, or nothing when there is nothing to release.
Usage::

    python scripts/release_level.py [FRAGMENT_DIR]
"""

import pathlib
import sys
from collections.abc import Sequence

# Pre-1.0, breaking changes (changed, removed) bump the minor version too.
LEVELS = {
    "added": "minor",
    "changed": "minor",
    "removed": "minor",
    "deprecated": "patch",
    "fixed": "patch",
    "security": "patch",
}


def fragment_type(name: str) -> str | None:
    """Returns the type of a fragment file name, or None for other files.

    Fragments are named ``<issue>.<type>.md`` or ``<issue>.<type>.<n>.md``.

    Raises:
        ValueError: The name looks like a fragment but has an unknown type.
    """
    if name.startswith(".") or not name.endswith(".md"):
        return None
    _, dot, rest = name.removesuffix(".md").partition(".")
    if not dot:
        return None
    kind = rest.split(".")[0]
    if kind not in LEVELS:
        raise ValueError(f"unknown changelog fragment type: {name}")
    return kind


def release_level(names: Sequence[str]) -> str | None:
    """Returns the bump level for fragment file names, or None if none."""
    levels = {LEVELS[t] for t in map(fragment_type, names) if t}
    if "minor" in levels:
        return "minor"
    return "patch" if levels else None


def main() -> None:
    """Prints the bump level of the fragments in argv[1] or changelog.d."""
    directory = pathlib.Path(
        sys.argv[1] if len(sys.argv) > 1 else "changelog.d"
    )
    print(release_level([path.name for path in directory.iterdir()]) or "")


if __name__ == "__main__":
    main()
