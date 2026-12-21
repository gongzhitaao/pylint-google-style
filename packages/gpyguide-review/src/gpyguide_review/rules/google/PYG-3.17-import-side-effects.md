---
id: PYG-3.17-import-side-effects
source: https://google.github.io/styleguide/pyguide.html#317-main
kind: soft
check: llm
scope: {nodes: [module]}
severity: should-fix
status: experimental
---
Statement: importing a module must not do work: top-level code only defines
names and constants, and calls that do I/O, start threads or parse flags
belong in functions.

Question: does module-level code do I/O, start threads, parse flags or other
work that runs as a side effect of importing the module?

Bad:
    """Example code for one style rule."""

    import json

    with open("settings.json", encoding="utf-8") as settings_file:
        SETTINGS = json.load(settings_file)


    def setting(name: str) -> str:
        """Returns the configured value of name."""
        return SETTINGS[name]

Good:
    """Example code for one style rule."""

    import functools
    import json


    @functools.cache
    def _settings() -> dict[str, str]:
        """Reads settings.json once, on first use."""
        with open("settings.json", encoding="utf-8") as settings_file:
            return json.load(settings_file)


    def setting(name: str) -> str:
        """Returns the configured value of name."""
        return _settings()[name]
