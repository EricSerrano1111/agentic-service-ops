"""The agents' resolver package and QA's own resolver agree on the fixed texts and on what is a
decline (ADR-128). The two share the fixture and nothing else; this test is the only place that
imports both, and it is a test, not source (the independence guard scans `agent_qa`'s source)."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import pytest
from agent_qa import period as qa_period
from periods import decline_text, resolve_period, trim_sentence
from pydantic import TypeAdapter
from schemas import PeriodDecline, PeriodExpression

FIXTURE = json.loads(
    (Path(__file__).resolve().parents[1] / "fixtures" / "period_worked_examples.json").read_text(
        "utf-8"
    )
)
AS_OF = dt.date.fromisoformat(FIXTURE["as_of"])
W = dt.date.fromisoformat(FIXTURE["window_start"])
EXPRESSION = TypeAdapter(PeriodExpression)
ROWS = FIXTURE["rows"]


def test_the_two_trim_sentences_are_the_same_string():
    args = (W, AS_OF, dt.date(2026, 8, 1), AS_OF)
    assert trim_sentence(*args) == qa_period.trim_sentence(*args)


def test_the_backwards_decline_text_is_the_approved_wording():
    """Approved 2026-12-09 (owner), range_backwards shortened (data dictionary section 6, R7)."""
    decline = PeriodDecline(
        reason="range_backwards",
        requested_start=dt.date(2026, 8, 1),
        requested_end=dt.date(2026, 1, 1),
    )
    assert decline_text(decline, W, AS_OF) == (
        "That period ends before it starts: the question asks for 2026-08-01 to 2026-01-01. "
        "Please ask again with the earlier date first."
    )


@pytest.mark.parametrize(
    "row", [r for r in ROWS if r["expected"]["outcome"] == "declined"], ids=lambda r: r["id"]
)
def test_the_agents_decline_text_passes_qas_text_check(row):
    expr = EXPRESSION.validate_python(row["expression"])
    decline = resolve_period(expr, window_start=W, as_of=AS_OF)
    assert isinstance(decline, PeriodDecline)
    text = decline_text(decline, W, AS_OF)
    assert (
        qa_period.decline_problems(
            expr,
            decline,
            domain="reporting",
            want_trend=False,
            as_of=AS_OF,
            window_start=W,
            text=text,
        )
        == []
    )


@pytest.mark.parametrize(
    "row", [r for r in ROWS if r["expected"]["outcome"] == "resolved"], ids=lambda r: r["id"]
)
def test_the_agents_answer_passes_qas_answer_check(row):
    expr = EXPRESSION.validate_python(row["expression"])
    domain = row.get("domain", "reporting")
    trend = row.get("want_trend", False)
    got = resolve_period(expr, window_start=W, as_of=AS_OF, domain=domain, want_trend=trend)
    text = "As of 2026-08-30: 1 incident."
    if got.range_trimmed:
        text += " " + trim_sentence(W, AS_OF, got.start, got.end)
    assert (
        qa_period.answer_problems(
            expr,
            domain=domain,
            want_trend=trend,
            as_of=AS_OF,
            window_start=W,
            start=got.start,
            end=got.end,
            assumed=got.range_assumed,
            trimmed=got.range_trimmed,
            requested_start=got.requested_start if got.range_trimmed else None,
            requested_end=got.requested_end if got.range_trimmed else None,
            text=text,
        )
        == []
    )
