"""Fail a PR that changes the published package without a changelog fragment.

The published package is the non-test code under ``src/pylint_google_style/``
and the runtime requirements in ``[project]`` of ``pyproject.toml``.  A
fragment is a new file in ``changelog.d/``.  Usage::

    python scripts/changelog_check.py [BASE_REF]
"""

import subprocess
import sys
import tomllib

PACKAGE_DIR = "src/pylint_google_style/"
FRAGMENT_DIR = "changelog.d/"
NOT_FRAGMENTS = frozenset({".gitkeep", "README.md"})
RUNTIME_KEYS = ("dependencies", "optional-dependencies", "requires-python")


def is_package_code(path: str) -> bool:
    """Tells whether a changed path ships in the published package."""
    if not path.startswith(PACKAGE_DIR):
        return False
    name = path.rsplit("/", 1)[-1]
    return not name.endswith("_test.py") and name != "conftest.py"


def runtime_changed(old_toml: str, new_toml: str) -> bool:
    """Tells whether two ``pyproject.toml`` texts differ in runtime needs."""
    old = tomllib.loads(old_toml).get("project", {})
    new = tomllib.loads(new_toml).get("project", {})
    return any(old.get(key) != new.get(key) for key in RUNTIME_KEYS)


def is_fragment(path: str) -> bool:
    """Tells whether an added path is a changelog fragment."""
    return (
        path.startswith(FRAGMENT_DIR)
        and path.removeprefix(FRAGMENT_DIR) not in NOT_FRAGMENTS
    )


def _git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], check=True, capture_output=True, text=True
    ).stdout


def main(base: str) -> int:
    """Runs the check against ``base``; returns the exit code."""
    merge_base = _git("merge-base", base, "HEAD").strip()
    changed = _git("diff", "--name-only", merge_base, "HEAD").split()
    added = _git(
        "diff", "--name-only", "--diff-filter=A", merge_base, "HEAD"
    ).split()
    needed = any(map(is_package_code, changed))
    if not needed and "pyproject.toml" in changed:
        needed = runtime_changed(
            _git("show", f"{merge_base}:pyproject.toml"),
            _git("show", "HEAD:pyproject.toml"),
        )
    if not needed or any(map(is_fragment, added)):
        print("changelog check passed")
        return 0
    print(
        "This PR changes the published package but adds no changelog "
        "fragment.  Add changelog.d/<PR>.<type>.md (see README, "
        "'Changelog'), or label the PR no-changelog."
    )
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "origin/main"))
