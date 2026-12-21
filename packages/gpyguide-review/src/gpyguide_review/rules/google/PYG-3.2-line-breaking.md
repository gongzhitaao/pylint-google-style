---
id: PYG-3.2-line-breaking
source: https://google.github.io/styleguide/pyguide.html#32-line-length
kind: soft
check: llm
scope: {nodes: [function, module]}
severity: nit
status: experimental
---
Statement: break a long line at the highest syntactic level possible, and
when breaking twice, break at the same level both times.

Question: is a wrapped line broken inside a nested call or subscript where
breaking at an outer comma or operator would keep each piece whole?

Bad:
    """Example code for one style rule."""

    def ask(keeper: Bridgekeeper, quests: QuestBook) -> str:
        """Returns the bridgekeeper's answer about Arthur's perilous quest."""
        return keeper.answer(name="Arthur", quest=quests.find(
            owner="Arthur", perilous=True))

Good:
    """Example code for one style rule."""

    def ask(keeper: Bridgekeeper, quests: QuestBook) -> str:
        """Returns the bridgekeeper's answer about Arthur's perilous quest."""
        return keeper.answer(
            name="Arthur", quest=quests.find(owner="Arthur", perilous=True))
