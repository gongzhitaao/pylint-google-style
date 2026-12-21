"""Keeps RULES.md in sync with the rule catalog.

Run with GPYGUIDE_UPDATE_RULES_MD=1 to rewrite the generated table.
"""

import os
import pathlib
import re

import gpyguide_review
from gpyguide_review import types

_RULES_MD = pathlib.Path(__file__).parents[3] / "RULES.md"
_BLOCK_RE = re.compile(
    r"(<!-- rules:begin -->\n).*?(<!-- rules:end -->)", re.DOTALL
)
_HEADER = (
    "| Rule | Guide | Statement | Kind | Check | Status |\n"
    "|------|-------|-----------|------|-------|--------|\n"
)


def _row(rule: types.Rule) -> str:
    """Renders one rule as a table row."""
    section = rule.id.split("-")[1]
    statement = rule.statement.replace("|", "\\|")
    check = ", ".join(rule.check)
    return (
        f"| {rule.id} | [{section}]({rule.source}) | {statement} "
        f"| {rule.kind} | {check} | {rule.status} |\n"
    )


def _table() -> str:
    """Renders the checked-rules table, ordered by guide section."""
    rules = sorted(
        gpyguide_review.load_rules(),
        key=lambda r: ([int(n) for n in r.id.split("-")[1].split(".")], r.id),
    )
    return _HEADER + "".join(_row(r) for r in rules)


def test_rules_md_lists_every_rule():
    text = _RULES_MD.read_text(encoding="utf-8")
    want = _BLOCK_RE.sub(
        lambda m: m.group(1) + _table() + m.group(2), text, count=1
    )
    if os.environ.get("GPYGUIDE_UPDATE_RULES_MD"):
        _RULES_MD.write_text(want, encoding="utf-8")
    assert text == want, (
        "RULES.md is stale; rerun with GPYGUIDE_UPDATE_RULES_MD=1"
    )


def test_not_checked_items_name_no_catalog_rule_ids_that_do_not_exist():
    text = _RULES_MD.read_text(encoding="utf-8").split("## Not checked")[1]
    ids = {r.id for r in gpyguide_review.load_rules()}
    assert set(re.findall(r"PYG-[\w.-]+[a-z]", text)) <= ids
