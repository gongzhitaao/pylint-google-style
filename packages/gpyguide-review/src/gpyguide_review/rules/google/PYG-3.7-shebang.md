---
id: PYG-3.7-shebang
source: https://google.github.io/styleguide/pyguide.html#37-shebang-line
kind: mechanical
check: C9031
scope: {nodes: [module]}
severity: nit
status: enabled
---
Statement: only the main file of a program starts with a shebang line, and
it is #!/usr/bin/env python3 or #!/usr/bin/python3.

Bad:
    #!/usr/bin/python
    """Prints the home directory of the current user."""

    from os import path


    def main() -> None:
        """Prints the home directory of the current user."""
        print(path.expanduser("~"))


    if __name__ == "__main__":
        main()

Good:
    #!/usr/bin/env python3
    """Prints the home directory of the current user."""

    from os import path


    def main() -> None:
        """Prints the home directory of the current user."""
        print(path.expanduser("~"))


    if __name__ == "__main__":
        main()
