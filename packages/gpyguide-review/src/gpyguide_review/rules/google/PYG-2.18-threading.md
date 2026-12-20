---
id: PYG-2.18-threading
source: https://google.github.io/styleguide/pyguide.html#218-threading
kind: soft
check: llm
scope: {nodes: [function, module]}
severity: should-fix
status: experimental
---
Statement: do not rely on the atomicity of built-in types across threads;
pass data between threads through queue.Queue or guard shared state with
threading locks or conditions.

Question: do several threads read and update a shared built-in container
without a queue or a lock?

Bad:
    """Example code for one style rule."""

    from collections.abc import Sequence
    import threading


    def count_words(texts: Sequence[str]) -> dict[str, int]:
        """Returns word counts, counting each text in its own thread."""
        counts: dict[str, int] = {}
        threads = [
            threading.Thread(target=_count, args=(text, counts))
            for text in texts
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        return counts


    def _count(text: str, counts: dict[str, int]) -> None:
        """Adds the words of text to counts."""
        for word in text.split():
            counts[word] = counts.get(word, 0) + 1

Good:
    """Example code for one style rule."""

    from collections.abc import Sequence
    import threading


    def count_words(texts: Sequence[str]) -> dict[str, int]:
        """Returns word counts, counting each text in its own thread."""
        counts: dict[str, int] = {}
        lock = threading.Lock()
        threads = [
            threading.Thread(target=_count, args=(text, counts, lock))
            for text in texts
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        return counts


    def _count(text: str, counts: dict[str, int], lock: threading.Lock) -> None:
        """Adds the words of text to counts while holding lock."""
        with lock:
            for word in text.split():
                counts[word] = counts.get(word, 0) + 1
