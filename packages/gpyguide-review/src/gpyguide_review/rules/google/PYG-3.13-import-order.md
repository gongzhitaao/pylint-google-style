---
id: PYG-3.13-import-order
source: https://google.github.io/styleguide/pyguide.html#313-imports-formatting
kind: mechanical
check: [C0411, C0412]
scope: {nodes: [import]}
severity: nit
status: enabled
---
Statement: group imports from most to least generic (__future__, standard
library, third party, own code), each group in one block.

Bad:
    """Example code for one style rule."""

    import yaml
    import collections


    def count_words(text: str) -> collections.Counter[str]:
        """Counts the words of a YAML list."""
        return collections.Counter(yaml.safe_load(text))

Good:
    """Example code for one style rule."""

    import collections

    import yaml


    def count_words(text: str) -> collections.Counter[str]:
        """Counts the words of a YAML list."""
        return collections.Counter(yaml.safe_load(text))
