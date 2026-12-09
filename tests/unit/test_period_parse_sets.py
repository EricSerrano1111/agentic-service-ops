"""The converted G3 parse sets (ADR-128, step 10): each differs from its original only in the
period, the originals are untouched, and every expression is valid. Offline."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import TypeAdapter
from schemas import PeriodExpression

ROOT = Path(__file__).resolve().parents[2]
PAIRS = {
    "reporting": (
        ROOT / "evals" / "reporting_parse" / "parse_v4.jsonl",
        ROOT / "evals" / "reporting_parse" / "reporting_parse_v4_period.jsonl",
    ),
    "sentiment": (
        ROOT / "evals" / "sentiment_parse" / "parse_v1.jsonl",
        ROOT / "evals" / "sentiment_parse" / "sentiment_parse_v1_period.jsonl",
    ),
}
EXPRESSION = TypeAdapter(PeriodExpression)


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text("utf-8").splitlines() if line]


@pytest.mark.parametrize("domain", PAIRS)
def test_a_converted_item_differs_from_its_original_only_in_the_period(domain):
    old, new = (load(p) for p in PAIRS[domain])
    assert [i["id"] for i in old] == [i["id"] for i in new]
    for before, after in zip(old, new, strict=True):
        assert {k: v for k, v in before.items() if k != "expected"} == {
            k: v for k, v in after.items() if k != "expected"
        }
        kept = {k: v for k, v in before["expected"].items() if k not in ("start", "end")}
        assert {
            k: v for k, v in after["expected"].items() if k not in ("period", "spec_gap")
        } == kept
        assert "start" not in after["expected"] and "end" not in after["expected"]


@pytest.mark.parametrize("domain", PAIRS)
def test_every_expression_is_valid_and_only_the_spec_gap_has_none(domain):
    for item in load(PAIRS[domain][1]):
        expected = item["expected"]
        if expected["period"] is None:
            assert item["id"] == "p13" and expected["spec_gap"]
        else:
            EXPRESSION.validate_python(expected["period"])


def test_the_original_sets_still_hold_dates_and_no_period():
    for original, _ in PAIRS.values():
        for item in load(original):
            assert "period" not in item["expected"]


def test_the_r1_sentiment_set_changes_only_p13_to_unrecognised():
    """Owner ruling 2026-12-09 (Q3): "in the spring" is `unrecognised`, so it declines as
    `period_not_supported`. The hashed original is not edited; this file sits beside it."""
    original = load(PAIRS["sentiment"][1])
    r1 = load(ROOT / "evals" / "sentiment_parse" / "sentiment_parse_v1_period_r1.jsonl")
    assert [i["id"] for i in original] == [i["id"] for i in r1]
    changed = [a["id"] for a, b in zip(original, r1, strict=True) if a != b]
    assert changed == ["p13"]
    p13 = next(i for i in r1 if i["id"] == "p13")
    assert p13["expected"]["period"] == {"kind": "unrecognised"}
    assert "spec_gap" not in p13["expected"]
    assert all(i["expected"]["period"] is not None for i in r1), (
        "every item of the r1 set is scorable"
    )
