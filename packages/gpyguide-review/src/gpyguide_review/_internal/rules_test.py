"""Tests for the rule loader and the shipped catalog."""

import pathlib
import re

import pytest
from pylint import lint

import gpyguide_review
from gpyguide_review._internal import mechanical
from gpyguide_review._internal import rules

_RULE = """\
---
id: P3
source: https://example.com/p3
kind: soft
check: llm
scope: {nodes: [function]}
severity: nit
status: enabled
---
Statement: say why.

Question: does it say why?

Bad:
    x = 1

Good:
    y = 2
"""


def _write(directory: pathlib.Path, text: str, name: str = "p3.md") -> None:
    directory.mkdir(exist_ok=True)
    (directory / name).write_text(text)


def test_catalog_covers_the_guide():
    catalog = gpyguide_review.load_rules()
    kinds = [r.kind for r in catalog]
    assert (kinds.count("mechanical"), kinds.count("soft")) == (61, 39)
    for rule in catalog:
        assert re.match(r"^PYG-\d+(\.\d+)*-[a-z-]+$", rule.id), rule.id
        assert rule.file.name == f"{rule.id}.md"
        assert rule.source.startswith("https://google.github.io/styleguide/")


def test_each_message_id_maps_to_one_rule():
    msg_ids = []
    for rule in gpyguide_review.load_rules():
        if rule.kind == "mechanical":
            msg_ids.extend(rule.check)
    assert len(msg_ids) == len(set(msg_ids))


def test_mechanical_checks_are_real_pylint_message_ids():
    linter = lint.PyLinter()
    linter.load_default_plugins()
    linter.load_plugin_modules(mechanical.PLUGINS.split(","))
    for rule in gpyguide_review.load_rules():
        if rule.kind == "mechanical":
            for msg_id in rule.check:
                defs = linter.msgs_store.get_message_definitions(msg_id)
                assert defs[0].msgid == msg_id


def test_parses_sections(tmp_path):
    _write(tmp_path, _RULE)
    rule = rules.parse(tmp_path / "p3.md")
    assert rule.check == ("llm",)
    assert rule.nodes == ("function",)
    assert rule.paths == ("**/*.py",)
    assert (rule.statement, rule.bad, rule.good) == (
        "say why.",
        "x = 1",
        "y = 2",
    )


def test_overlay_adds_rules_and_config_disables(tmp_path):
    _write(tmp_path, _RULE)
    ids = [r.id for r in gpyguide_review.load_rules(tmp_path)]
    assert "P3" in ids
    ids = [
        r.id
        for r in gpyguide_review.load_rules(tmp_path, ["PYG-3.8.3-why", "P3"])
    ]
    assert "P3" not in ids
    assert "PYG-3.8.3-why" not in ids


@pytest.mark.parametrize(
    ("old", "new", "error"),
    [
        ("kind: soft", "kind: hard", "kind is 'hard'"),
        ("severity: nit\n", "", "missing front matter keys ['severity']"),
        ("Question: does it say why?", "", "missing body sections"),
        ("check: llm", "check: C0116", "soft rules need check: llm"),
        ("id: P3", "id: 'bad id'", "bad id"),
        ("---\nid", "id", "no YAML front matter"),
        ("status: enabled", "status: enabled\nowner: me", "unknown front"),
    ],
)
def test_rejects_malformed_rules(tmp_path, old, new, error):
    _write(tmp_path, _RULE.replace(old, new, 1))
    with pytest.raises(ValueError, match=re.escape(error)):
        gpyguide_review.load_rules(tmp_path)


def test_rejects_duplicate_and_unknown_disabled_ids(tmp_path):
    _write(tmp_path, _RULE.replace("id: P3", "id: PYG-3.8.3-why"))
    with pytest.raises(ValueError, match="duplicate rule id"):
        gpyguide_review.load_rules(tmp_path)
    with pytest.raises(ValueError, match="not found"):
        gpyguide_review.load_rules(None, ["NOPE"])
