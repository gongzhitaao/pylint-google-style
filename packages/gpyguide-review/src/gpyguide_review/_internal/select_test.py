"""Tests for soft-rule selection by scope."""

import dataclasses

import gpyguide_review
from gpyguide_review._internal import select

_SOURCE = '''\
"""Module."""
import os


class C:
    """C."""

    def f(self):
        """F."""
        # A comment.
        raise ValueError(os.sep)
'''


def test_touched_kinds_by_line():
    assert select.touched_kinds(_SOURCE, [2]) == {"module", "import"}
    assert select.touched_kinds(_SOURCE, [10]) == {
        "module",
        "class",
        "function",
        "comment",
    }
    assert "raise" in select.touched_kinds(_SOURCE, [11])
    assert select.touched_kinds("def (:", [1]) == select.ALL_KINDS


def test_soft_rules_match_kind_path_and_status():
    catalog = gpyguide_review.load_rules()
    picked = select.soft_rules(catalog, "pkg/a.py", frozenset({"raise"}))
    assert [r.id for r in picked] == [
        "PYG-2.4-builtin-exceptions",
        "PYG-3.10.2-error-messages",
    ]
    picked = select.soft_rules(catalog, "a.py", frozenset({"comment"}))
    assert [r.id for r in picked] == [
        "PYG-2.1-suppression-reason",
        "PYG-3.12-todo-deadline",
        "PYG-3.8.5-comment-why",
        "PYG-3.8.6-comment-grammar",
    ]
    assert not select.soft_rules(catalog, "a.txt", select.ALL_KINDS)
    retired = [dataclasses.replace(r, status="retired") for r in catalog]
    assert not select.soft_rules(retired, "a.py", select.ALL_KINDS)
