---
id: PYG-3.17-main
source: https://google.github.io/styleguide/pyguide.html#317-main
kind: mechanical
check: C9050
scope: {nodes: [module]}
severity: should-fix
status: enabled
---
Statement: an executable file keeps its main program in main() and calls it
only under if __name__ == "__main__".

Bad:
    """Example code for one style rule."""

    import sys


    def main() -> None:
        """Prints the command-line arguments."""
        print(sys.argv[1:])


    main()

Good:
    """Example code for one style rule."""

    import sys


    def main() -> None:
        """Prints the command-line arguments."""
        print(sys.argv[1:])


    if __name__ == "__main__":
        main()
