"""Tests for the review pipeline and its filters."""

import dataclasses
import pathlib

import gpyguide_review
from gpyguide_review import conftest
from gpyguide_review._internal import diff, pipeline

_SOURCE = '''\
"""Module."""


def proc(d, lst=[]):
    """Loops over lst."""
    return [x for x in lst if x == d]
'''


def _opts(client, **kwargs):
    return dataclasses.replace(
        pipeline.Options(
            base=None,
            staged=False,
            files=(),
            rules=tuple(gpyguide_review.load_rules()),
            client=client,
            model="m",
            min_confidence=0.7,
            max_findings=20,
            repo=pathlib.Path("."),
        ),
        **kwargs,
    )


def _review(tmp_path, client, lines=frozenset({4, 5, 6}), **kwargs):
    (tmp_path / "a.py").write_text(_SOURCE)
    files = [diff.FileDiff("a.py", _SOURCE, lines)]
    return pipeline.review_files(_opts(client, **kwargs), tmp_path, files)


def test_mechanical_only_without_client(tmp_path):
    found, usage = _review(tmp_path, None, lines=frozenset({5, 6}))
    assert found == []
    found, usage = _review(tmp_path, None)
    assert [f.rule_id for f in found] == ["PYG-2.12-mutable-default"]
    assert not usage


def test_filters_llm_findings(tmp_path, fake_client):
    client = fake_client(
        lambda _: [
            conftest.finding("PYG-3.16-descriptive-names", 4),
            conftest.finding("PYG-3.8.3-why", 5, confidence=0.8),
            conftest.finding("PYG-3.8.3-why", 5, confidence=0.9),
            conftest.finding("PYG-3.8.3-why", 6, confidence=0.5),
            conftest.finding("PYG-3.8.3-why", 1),
        ]
    )
    found, usage = _review(tmp_path, client)
    assert [(f.rule_id, f.line, f.confidence) for f in found] == [
        ("PYG-2.12-mutable-default", 4, 1.0),
        ("PYG-3.8.3-why", 5, 0.9),
    ]
    assert usage["input_tokens"] == 100


def test_caps_llm_findings(tmp_path, fake_client):
    client = fake_client(
        lambda _: [
            conftest.finding("PYG-3.8.3-why", 5, 0.8),
            conftest.finding("PYG-3.8.3-why", 6, 0.9),
        ]
    )
    found, _ = _review(tmp_path, client, max_findings=1)
    assert [f.line for f in found if f.rule_id == "PYG-3.8.3-why"] == [6]


def test_counts_judge_errors(tmp_path, fake_client):
    client = fake_client(lambda _: [])
    response = client.messages.create(messages=[{"content": ""}])
    response.stop_reason = "refusal"
    client.messages.create = lambda **_: response
    found, usage = _review(tmp_path, client)
    assert [f.rule_id for f in found] == ["PYG-2.12-mutable-default"]
    assert usage["judge_errors"] == 1


def test_review_reads_git(repo, fake_client):
    (repo / "a.py").write_text('"""A."""\n\nX = 1\n\n\ndef f():\n    pass\n')
    client = fake_client(lambda _: [conftest.finding("PYG-3.8.3-why", 6)])
    found = gpyguide_review.review("main", client=client, repo=repo)
    assert [(f.rule_id, f.line) for f in found] == [
        ("PYG-3.8.3-docstring-required", 6)
    ]
    assert len(client.messages.calls) == 1
