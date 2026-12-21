"""Tests for spotting mechanical findings that need the LLM's confirmation."""

import sys

import pytest

import gpyguide_review
from gpyguide_review._internal import suspect

_PEP701 = pytest.mark.skipif(
    sys.version_info < (3, 12), reason="f-strings tokenize whole before 3.12"
)
_SOURCE = '''A = "x"
B = f"z {' '.join([A])}"
C = 'y'
D = f"""
{A.get('k')}
"""
'''


@_PEP701
def test_finds_strings_in_replacement_fields():
    assert suspect.fstring_field_lines(_SOURCE) == {2, 5}


def test_tolerates_bad_source():
    assert suspect.fstring_field_lines('x = f"{') == frozenset()


def _finding(rule_id, line):
    return gpyguide_review.Finding(rule_id, "a.py", line, "m")


@_PEP701
def test_split_marks_only_quote_findings_in_fields():
    rules = gpyguide_review.load_rules()
    found = [
        _finding("PYG-3.10-quote-consistency", 2),
        _finding("PYG-3.10-quote-consistency", 3),
        _finding("PYG-3.2-line-length", 2),
    ]
    sure, suspects = suspect.split(found, rules, {"a.py": _SOURCE})
    assert [(f.rule_id, f.line) for f in suspects] == [
        ("PYG-3.10-quote-consistency", 2)
    ]
    assert len(sure) == 2
