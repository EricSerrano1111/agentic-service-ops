"""QA's verdict on a period decline (ADR-128, build ruling R1): the figures check
`period_matches_definition` only, from the decline's reason and dates and QA's own resolver. No
interpretation call, no model call, no database read."""

from __future__ import annotations

import datetime as dt

import pytest
import test_qa_service as base
from schemas import PeriodNamed, PeriodRange, PeriodUnrecognised, ReportingRequest, SentimentRequest
from test_qa_service import FakeLLM, FakeSource, app_for, send, verdict_of

anyio_backend = base.anyio_backend

TEXT_BACKWARDS = (
    "That period ends before it starts: the question asks for 2026-08-01 to 2026-01-01, and the "
    "end date is earlier than the start date. Please ask again with the earlier date first."
)
BACKWARDS = {
    "reason": "range_backwards",
    "requested_start": "2026-08-01",
    "requested_end": "2026-01-01",
}


def decline_data(domain="reporting", period=None, decline=BACKWARDS, text=TEXT_BACKWARDS):
    period = period or PeriodRange.of_days(dt.date(2026, 8, 1), dt.date(2026, 1, 1))
    request = (
        ReportingRequest(metric="incident_count", period=period)
        if domain == "reporting"
        else SentimentRequest(period=period)
    )
    return {
        "domain": domain,
        "kind": "decline",
        "question": "Incidents from August 2026 back to January 2026?",
        "text": text,
        "error_code": "not_supported",
        "parsed_request": request.model_dump(mode="json"),
        "period_decline": decline,
    }


@pytest.mark.anyio
@pytest.mark.parametrize("domain", ["reporting", "sentiment"])
async def test_a_correct_period_decline_passes_on_the_one_check_with_no_model_or_database(domain):
    llm = FakeLLM()
    app, source = app_for(llm, FakeSource())
    verdict = verdict_of(await send(app, data=decline_data(domain)))
    assert verdict.verdict == "pass" and not verdict.advisories
    assert [c.code for c in verdict.checks] == ["period_matches_definition"]
    assert llm.prompts == [] and source.calls == []


@pytest.mark.anyio
@pytest.mark.parametrize(
    "change",
    [
        {"reason": "range_outside_data"},
        {"requested_start": "2026-08-02"},
        {"requested_end": "2026-01-02"},
    ],
)
async def test_a_wrong_reason_or_date_fails_the_check(change):
    app, _ = app_for(FakeLLM(), FakeSource())
    verdict = verdict_of(await send(app, data=decline_data(decline=BACKWARDS | change)))
    assert verdict.verdict == "fail" and verdict.figures_failed
    assert [c.code for c in verdict.failed] == ["period_matches_definition"]


@pytest.mark.anyio
async def test_a_period_that_can_be_answered_is_not_declined():
    named = PeriodNamed(kind="named", unit="month", month=6, year=2026)
    app, _ = app_for(FakeLLM(), FakeSource())
    verdict = verdict_of(await send(app, data=decline_data(period=named)))
    assert verdict.verdict == "fail"


@pytest.mark.anyio
async def test_an_unrecognised_period_is_a_period_not_supported_decline():
    from periods import NOT_SUPPORTED_TEXT

    decline = {"reason": "period_not_supported", "requested_start": None, "requested_end": None}
    data = decline_data(
        period=PeriodUnrecognised(kind="unrecognised"), decline=decline, text=NOT_SUPPORTED_TEXT
    )
    app, _ = app_for(FakeLLM(), FakeSource())
    assert verdict_of(await send(app, data=data)).verdict == "pass"


@pytest.mark.anyio
@pytest.mark.parametrize("bad", [{"reason": "made_up"}, {**BACKWARDS, "x": 1}])
async def test_a_malformed_period_decline_fails_with_a_fixed_code(bad):
    data = decline_data() | {"period_decline": bad}
    app, _ = app_for(FakeLLM(), FakeSource())
    verdict = verdict_of(await send(app, data=data))
    assert verdict.verdict == "fail"
    assert [c.code for c in verdict.failed] == ["period_decline_malformed"]


@pytest.mark.anyio
async def test_a_period_decline_that_is_not_an_object_is_a_bad_request():
    app, _ = app_for(FakeLLM(), FakeSource())
    task = await send(app, data=decline_data() | {"period_decline": "text"})
    assert base.failure_of(task)[0] == "bad_request"


@pytest.mark.anyio
async def test_a_decline_without_a_period_decline_runs_its_own_checks_instead():
    data = decline_data()
    data.pop("period_decline")
    app, _ = app_for(FakeLLM(), FakeSource())
    codes = {c.code for c in verdict_of(await send(app, data=data)).checks}
    assert "period_matches_definition" not in codes
