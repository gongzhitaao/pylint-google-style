"""Tests for the eval runner, with a fake judge."""

import dataclasses
import pathlib
import re

import gpyguide_review
from gpyguide_review import conftest
from gpyguide_review._internal import evaluate
from gpyguide_review._internal import pipeline


def _opts(llm):
    return pipeline.Options(
        base=None,
        staged=False,
        files=(),
        rules=tuple(gpyguide_review.load_rules()),
        llm=llm,
        min_confidence=0.7,
        max_findings=20,
        repo=pathlib.Path("."),
    )


def test_cases_from_examples():
    (rule,) = [
        r for r in gpyguide_review.load_rules() if r.id == "PYG-3.8.3-why"
    ]
    bad, good = evaluate.cases([rule])
    assert (bad.bad, good.bad) == (True, False)
    assert bad.code == rule.bad + "\n"


def test_mechanical_rules_pass_their_own_examples():
    record = evaluate.run(_opts(None))
    assert record["model"] is None
    mechanical = [
        r for r in gpyguide_review.load_rules() if r.kind == "mechanical"
    ]
    assert record["cases"] == 2 * len(mechanical)
    for score in record["rules"].values():
        assert (score["precision"], score["recall"]) == (1.0, 1.0)


def test_scores_soft_rules(fake_llm):
    rules = gpyguide_review.load_rules()
    bad = {r.bad: r.id for r in rules}

    def answer(prompt):
        code = "\n".join(re.findall(r"^ +\d+  (.*)$", prompt, re.MULTILINE))
        return [conftest.finding(bad.get(code, "PYG-3.8.3-why"), 1)]

    record = evaluate.run(
        dataclasses.replace(_opts(fake_llm(answer)), max_findings=1),
        ["PYG-3.8.3-why", "PYG-3.18-function-length"],
    )
    assert record["model"] == "m"
    assert record["usage"]["prompt_tokens"] == 400
    assert record["rules"]["PYG-3.18-function-length"]["precision"] == 1.0
    why = record["rules"]["PYG-3.8.3-why"]
    assert (why["tp"], why["fp"], why["fn"]) == (1, 2, 0)
    assert why["fp_cases"] == [
        "PYG-3.18-function-length:good",
        "PYG-3.8.3-why:good",
    ]
    assert "PYG-3.18-function-length" in evaluate.render(record)
