# False positives from the self-review (#17)

LLM findings from running `gpyguide-review --files` over this repo with `litellm_proxy/vertex_ai/claude-sonnet-4-6` that were not fixed.  Each row is an eval case for sharpening the rule.

| Rule | Location | Why it is a false positive |
|------|----------|----------------------------|
| PYG-3.16-descriptive-names | packages/gpyguide-review/src/gpyguide_review/_internal/render/text.py:20 | `for f in findings:` is a single-letter iterator over a six-line loop; section 3.16.1 allows single-character names for iterators.  The rule should exempt short-scope loop variables. |
| PYG-2.3-full-package-path | scripts/release_level_test.py:4 | `scripts/` is a directory of standalone scripts (`python scripts/release_level.py`), not a package, so there is no full package path to use.  The rule should only fire for modules inside a package. |
| PYG-2.3-full-package-path | scripts/release_notes_test.py:4 | Same as above (`import release_notes`). |
| PYG-2.3-full-package-path | scripts/release_version_test.py:3 | Same as above (`import release_version`). |
