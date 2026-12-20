"""Tests for the text and JSON renderers."""

import json

import gpyguide_review
from gpyguide_review._internal.render import json as render_json
from gpyguide_review._internal.render import text as render_text

_FINDING = gpyguide_review.Finding(
    rule_id="PYG-3.8.3-why",
    path="a.py",
    line=3,
    message="Docstring restates the code.",
    suggestion="Say why.",
    url="https://example.com/why",
)


def test_text():
    assert render_text.render([_FINDING]).splitlines() == [
        "a.py:3: [PYG-3.8.3-why] Docstring restates the code.",
        "    suggestion: Say why.",
        "    see: https://example.com/why",
        "1 finding(s)",
    ]
    assert render_text.render([]) == "0 finding(s)"


def test_json():
    (item,) = json.loads(render_json.render([_FINDING]))
    assert item["rule_id"] == "PYG-3.8.3-why"
    assert item["confidence"] == 1.0
