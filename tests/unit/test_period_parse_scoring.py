"""The period parse scorer (ADR-128, R3). Offline. It is committed before any gate run and the
plan records its commit, so the gate runs score with exactly this code."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

SCORE = Path(__file__).resolve().parents[2] / "evals" / "period_parse" / "score.py"
spec = importlib.util.spec_from_file_location("period_parse_score", SCORE)
score = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = score
spec.loader.exec_module(score)

JULY = {"kind": "previous", "unit": "month"}
JULY_NAMED = {"kind": "named", "unit": "month", "month": 7, "year": 2026}
JULY_RANGE = {
    "kind": "range",
    "start": {"granularity": "month", "year": 2026, "month": 7},
    "end": {"granularity": "month", "year": 2026, "month": 7},
}


def ok(expected, got, **kw):
    return score.period_correct(expected, got, domain="reporting", want_trend=False, **kw)


def test_the_as_of_date_and_window_are_pinned_not_read_from_the_environment(monkeypatch):
    monkeypatch.setenv("REPORTING_AS_OF_DATE", "2024-01-15")
    assert (
        score.AS_OF.isoformat() == "2026-08-30" and score.WINDOW_START.isoformat() == "2023-09-04"
    )
    assert score.outcome(JULY, domain="reporting", want_trend=False)["start"] == "2026-07-01"


def test_two_expressions_with_the_same_dates_are_both_correct():
    assert ok(JULY, JULY_NAMED) and ok(JULY, JULY_RANGE) and ok(JULY_NAMED, JULY_RANGE)


@pytest.mark.parametrize(
    "got",
    [
        {"kind": "previous", "unit": "quarter"},  # other dates
        {"kind": "named", "unit": "month", "month": 8, "year": 2026},  # trimmed, other dates
        {"kind": "none"},  # the default is the same dates but `range_assumed` differs
        {"kind": "unrecognised"},  # a decline, not dates
        {"kind": "past", "unit": "month", "n": 0},  # fails validation: never repaired
        {"kind": "bogus"},
        None,
        "July",
    ],
)
def test_a_period_that_differs_in_any_field_is_wrong(got):
    assert not ok(JULY, got)


def test_range_assumed_alone_is_enough_to_differ():
    # `none` resolves to the previous month, 2026-07-01 to 2026-07-31, flagged assumed.
    assert score.outcome({"kind": "none"}, domain="reporting", want_trend=False)["range_assumed"]
    assert not ok({"kind": "none"}, JULY) and not ok(JULY, {"kind": "none"})


def test_range_trimmed_and_the_requested_dates_alone_are_enough_to_differ():
    august_named = {"kind": "named", "unit": "month", "month": 8, "year": 2026}
    august_so_far = {"kind": "current", "unit": "month"}
    # Same resolved dates (2026-08-01 to 2026-08-30); one was trimmed from 08-31, the other not.
    a = score.outcome(august_named, domain="reporting", want_trend=False)
    b = score.outcome(august_so_far, domain="reporting", want_trend=False)
    assert (a["start"], a["end"]) == (b["start"], b["end"])
    assert a["range_trimmed"] is True and b["range_trimmed"] is False
    assert not ok(august_named, august_so_far)


def test_declines_agree_on_reason_and_requested_dates():
    backwards = {
        "kind": "range",
        "start": {"granularity": "month", "year": 2026, "month": 8},
        "end": {"granularity": "month", "year": 2026, "month": 1},
    }
    other = {
        "kind": "range",
        "start": {"granularity": "month", "year": 2026, "month": 8},
        "end": {"granularity": "month", "year": 2026, "month": 2},
    }
    assert ok(backwards, backwards) and not ok(backwards, other)
    outside = {"kind": "named", "unit": "year", "year": 2019}
    assert not ok(backwards, outside)


def test_the_trend_flag_is_the_items_not_the_models():
    none = {"kind": "none"}
    trend = score.outcome(none, domain="sentiment", want_trend=True)
    plain = score.outcome(none, domain="sentiment", want_trend=False)
    assert trend["start"] == "2026-03-01" and plain["start"] == "2026-07-01"
    got = {
        "period": none,
        "want_trend": False,
        "region": None,
        "bucket": "month",
        "want_examples": False,
        "example_label": None,
        "unsupported": None,
    }
    expected = got | {"want_trend": True}
    result = score.score_g3("sentiment", expected, got)
    # the trend miss is charged to `want_trend` only; the period resolves the same for both
    assert result["period"] is True and result["fields"]["want_trend"] is False
    assert result["exact"] is False


def test_each_other_field_failing_alone_makes_the_item_inexact():
    expected = {
        "metric": "incident_count",
        "group_by": None,
        "technician_name": "Priya",
        "region": "west",
        "account_name": None,
        "period": JULY,
    }
    assert score.score_g3("reporting", expected, dict(expected))["exact"] is True
    for field, wrong in [
        ("metric", "sla_compliance"),
        ("group_by", "region"),
        ("technician_name", "Ben"),
        ("region", "east"),
        ("account_name", "X"),
    ]:
        r = score.score_g3("reporting", expected, expected | {field: wrong})
        assert r["period"] is True and r["fields"][field] is False and r["exact"] is False, field
    assert score.score_g3("reporting", expected, expected | {"technician_name": " PRIYA "})["exact"]
    r = score.score_g3(
        "reporting", expected, expected | {"period": {"kind": "previous", "unit": "year"}}
    )
    assert r["period"] is False and all(r["fields"].values()) and r["exact"] is False


def test_a_failed_parse_is_wrong_on_everything():
    expected = {"metric": "incident_count", "period": JULY}
    r = score.score_g3("reporting", expected, None)
    assert r["period"] is False and not any(r["fields"].values()) and r["exact"] is False


LABEL = {"period_start": "2026-07-01", "period_end": "2026-07-31", "period_stated": True}


def test_g4_compares_resolved_dates_and_the_assumed_flag_to_the_label():
    assert score.score_g4("FIL-01", LABEL, JULY)["ok"] is True
    assert score.score_g4("FIL-01", LABEL, JULY_RANGE)["ok"] is True
    assert score.score_g4("FIL-01", LABEL, {"kind": "previous", "unit": "year"})["ok"] is False
    # a period the question did not state resolves to the default, flagged assumed
    unstated = LABEL | {"period_stated": False}
    assert score.score_g4("FIL-01", unstated, {"kind": "none"})["ok"] is True
    assert score.score_g4("FIL-01", unstated, JULY)["ok"] is False  # stated != not stated
    assert score.score_g4("FIL-01", LABEL, {"kind": "none"})["ok"] is False
    assert score.score_g4("FIL-01", LABEL, {"kind": "unrecognised"})["ok"] is False
    assert score.score_g4("FIL-01", LABEL, None)["ok"] is False


@pytest.mark.parametrize(
    ("item", "start"),
    [("FIL-04", "2026-08-01"), ("FIL-07", "2026-07-20"), ("FIL-15", "2026-08-17")],
)
def test_g4_compares_the_three_counting_rule_items_to_section_6_and_shows_both(item, start):
    label = {"period_start": "2026-07-31", "period_end": "2026-08-30", "period_stated": True}
    past_30_days = {"kind": "past", "unit": "day", "n": 30}
    got = score.score_g4(item, label, past_30_days)
    assert got["compared"]["start"] == start and got["labelled"]["start"] == "2026-07-31"
    assert got["ok"] is (start == "2026-08-01")  # section 6: 30 days to 08-30 start 08-01
    # an item not in the three is compared to its own label
    assert score.score_g4("FIL-99", label, past_30_days)["ok"] is False
