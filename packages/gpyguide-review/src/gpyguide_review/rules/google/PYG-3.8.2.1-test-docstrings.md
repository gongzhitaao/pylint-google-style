---
id: PYG-3.8.2.1-test-docstrings
source: https://google.github.io/styleguide/pyguide.html#3821-test-modules
kind: soft
check: llm
scope: {nodes: [module, class, function]}
severity: nit
status: experimental
---
Statement: in test modules, omit docstrings that only repeat the module,
class or test name; keep those that add information, such as how to run the
test or why its setup is unusual.

Question: in a test module, does a docstring only restate the name of the
module, class or test it documents?

Bad:
    """Tests for cart."""

    import unittest

    from shop import cart


    class CartTest(unittest.TestCase):
        """Tests for cart."""

        def test_total(self):
            """Tests total."""
            self.assertEqual(cart.total([2, 3]), 5)

Good:
    """Cart tests; prices come from the golden file testdata/prices.json."""

    import unittest

    from shop import cart


    class CartTest(unittest.TestCase):
        """Runs against the golden prices; regenerate them after edits."""

        def test_total(self):
            """Uses integer prices so that no rounding is involved."""
            self.assertEqual(cart.total([2, 3]), 5)
