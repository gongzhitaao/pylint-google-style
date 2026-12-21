"""Tests for the review pipeline and its filters."""

import dataclasses
import json
import pathlib
import sys

import pytest

import gpyguide_review
from gpyguide_review import conftest
from gpyguide_review._internal import diff
from gpyguide_review._internal import pipeline

_SOURCE = '''\
"""Module."""


def proc(team: str, members: list[str] = []) -> list[str]:
    """Loops over members."""
    return [member for member in members if member == team]
'''


def _opts(llm, **kwargs):
    return dataclasses.replace(
        pipeline.Options(
            base=None,
            staged=False,
            files=(),
            rules=tuple(gpyguide_review.load_rules()),
            llm=llm,
            min_confidence=0.7,
            max_findings=20,
            repo=pathlib.Path("."),
        ),
        **kwargs,
    )


def _review(tmp_path, llm, lines=frozenset({4, 5, 6}), **kwargs):
    (tmp_path / "a.py").write_text(_SOURCE)
    files = [diff.FileDiff("a.py", _SOURCE, lines)]
    return pipeline.review_files(_opts(llm, **kwargs), tmp_path, files)


def test_mechanical_only_without_llm(tmp_path):
    found, usage = _review(tmp_path, None, lines=frozenset({5, 6}))
    assert found == []
    found, usage = _review(tmp_path, None)
    assert [f.rule_id for f in found] == ["PYG-2.12-mutable-default"]
    assert not usage


def test_filters_llm_findings(tmp_path, fake_llm):
    answer = [
        conftest.finding("PYG-3.16-descriptive-names", 4),
        conftest.finding("PYG-3.8.3-why", 5, confidence=0.8),
        conftest.finding("PYG-3.8.3-why", 5, confidence=0.9),
        conftest.finding("PYG-3.8.3-why", 6, confidence=0.5),
        conftest.finding("PYG-3.8.3-why", 1),
    ]
    llm = fake_llm(lambda _: answer)
    found, usage = _review(tmp_path, llm)
    assert [(f.rule_id, f.line, f.confidence) for f in found] == [
        ("PYG-2.12-mutable-default", 4, 1.0),
        ("PYG-3.8.3-why", 5, 0.9),
    ]
    assert usage["prompt_tokens"] == 100


def test_caps_llm_findings(tmp_path, fake_llm):
    answer = [
        conftest.finding("PYG-3.8.3-why", 5, 0.8),
        conftest.finding("PYG-3.8.3-why", 6, 0.9),
    ]
    llm = fake_llm(lambda _: answer)
    found, _ = _review(tmp_path, llm, max_findings=1)
    assert [f.line for f in found if f.rule_id == "PYG-3.8.3-why"] == [6]


def test_counts_judge_errors(tmp_path):
    llm = gpyguide_review.LLM(
        completion=lambda **_: conftest.response("{}", "length")
    )
    found, usage = _review(tmp_path, llm)
    assert [f.rule_id for f in found] == ["PYG-2.12-mutable-default"]
    assert usage["judge_errors"] == 1


def test_review_reads_git(repo, fake_llm):
    (repo / "a.py").write_text(
        '"""A."""\n\nX = 1\n\n\ndef run() -> None:\n    pass\n'
    )
    llm = fake_llm(lambda _: [conftest.finding("PYG-3.8.3-why", 6)])
    found = gpyguide_review.review("main", llm=llm, repo=repo)
    assert [(f.rule_id, f.line) for f in found] == [
        ("PYG-3.8.3-docstring-required", 6)
    ]
    assert len(llm.completion.calls) == 1


_QUOTED = '''"""Module."""

NAME = "x"
LABEL = f"z {'-'.join([NAME])}"
'''


def _quote_review(tmp_path, llm):
    (tmp_path / "a.py").write_text(_QUOTED)
    files = [diff.FileDiff("a.py", _QUOTED, frozenset({3, 4}))]
    found, usage = pipeline.review_files(_opts(llm), tmp_path, files)
    return [f.rule_id for f in found], usage


def _confirming(violates):
    def completion(**kwargs):
        if kwargs["tool_choice"]["function"]["name"] == "report_findings":
            return conftest.response(json.dumps({"findings": []}))
        verdicts = [{"line": 4, "violates": violates, "reason": "r"}]
        return conftest.response(
            json.dumps({"verdicts": verdicts}), name="confirm_findings"
        )

    return gpyguide_review.LLM(model="m", completion=completion)


@pytest.mark.skipif(sys.version_info < (3, 12), reason="PEP 701 tokens")
def test_fstring_quotes_need_llm_confirmation(tmp_path):
    assert not _quote_review(tmp_path, None)[0]
    assert not _quote_review(tmp_path, _confirming(False))[0]
    found, usage = _quote_review(tmp_path, _confirming(True))
    assert found == ["PYG-3.10-quote-consistency"]
    assert usage["prompt_tokens"] == 200  # confirm + judge
