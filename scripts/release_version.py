"""Print the version that the commit at HEAD releases, if any.

HEAD releases a version when it changes ``version`` in ``pyproject.toml``
against its first parent and the tag ``v<version>`` does not exist on
``origin`` yet.  Prints nothing otherwise.  Usage::

    python scripts/release_version.py
"""

import pathlib
import subprocess
import tomllib


def changed_version(old_toml: str | None, new_toml: str) -> str | None:
    """Returns the new version if two ``pyproject.toml`` texts differ in it."""
    new = tomllib.loads(new_toml)["project"]["version"]
    if old_toml is None:
        return None
    old = tomllib.loads(old_toml).get("project", {}).get("version")
    return new if new != old else None


def _git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args], check=False, capture_output=True, text=True
    )


def main() -> None:
    """Prints the version HEAD releases, or nothing."""
    parent = _git("show", "HEAD^:pyproject.toml")
    version = changed_version(
        parent.stdout if parent.returncode == 0 else None,
        pathlib.Path("pyproject.toml").read_text(encoding="utf-8"),
    )
    if version is None:
        return
    tag = _git("ls-remote", "--tags", "origin", f"refs/tags/v{version}")
    tag.check_returncode()
    if not tag.stdout.strip():
        print(version)


if __name__ == "__main__":
    main()
