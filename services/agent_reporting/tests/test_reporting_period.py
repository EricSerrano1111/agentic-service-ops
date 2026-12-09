"""The reporting agent resolves the question's period in code (ADR-128; data dictionary
section 6, "Resolving the question's period"): the model returns an expression, the agent
queries the resolved dates, says so when it trimmed, and declines without a query when the
period cannot be answered."""

from __future__ import annotations

import datetime as dt

import pytest
import test_agent_reporting as base
from agent_reporting.app import create_app
from agent_reporting.render import render_answer
from google.protobuf.json_format import MessageToDict
from llm import LLMOutputInvalid
from periods import NOT_SUPPORTED_TEXT
from schemas import (
    PeriodAllTime,
    PeriodNamed,
    PeriodNone,
    PeriodRange,
    PeriodUnrecognised,
    ReportingAnswer,
    ReportingRequest,
)
from test_agent_reporting import AS_OF, SETTINGS, FakeLLM, _failure, _send, req, summary

anyio_backend = base.anyio_backend
mcp_calls = base.mcp_calls

WINDOW_START = dt.date(2023, 9, 4)


def reporting_request(period) -> ReportingRequest:
    return ReportingRequest(metric="incident_count", period=period)


def answer_of(task) -> ReportingAnswer:
    _, data = task.artifacts[0].parts
    return ReportingAnswer.model_validate(MessageToDict(data.data))


def decline_of(task) -> dict:
    return MessageToDict(task.status.message.metadata)["period_decline"]


@pytest.mark.anyio
async def test_a_named_month_is_queried_as_the_resolved_dates(mcp_calls):
    llm = FakeLLM(reporting_request(PeriodNamed(kind="named", unit="month", month=9)))
    task = await _send(create_app(SETTINGS, llm), text="Incidents in September?")
    assert (mcp_calls[0]["start"], mcp_calls[0]["end"]) == (
        dt.date(2025, 9, 1),
        dt.date(2025, 9, 30),
    )
    got = answer_of(task)
    assert (got.range_assumed, got.range_trimmed) == (False, False)
    assert (got.requested_start, got.requested_end) == (None, None)


@pytest.mark.anyio
async def test_a_range_that_runs_past_the_data_is_trimmed_and_says_so(mcp_calls):
    # "in August" with no year: August 2026 is cut to the as-of date.
    llm = FakeLLM(reporting_request(PeriodNamed(kind="named", unit="month", month=8)))
    task = await _send(create_app(SETTINGS, llm), text="Incidents in August?")
    assert task.status.state == base.TaskState.TASK_STATE_COMPLETED
    assert (mcp_calls[0]["start"], mcp_calls[0]["end"]) == (dt.date(2026, 8, 1), AS_OF)
    got = answer_of(task)
    assert got.range_trimmed is True and got.range_assumed is False
    assert (got.requested_start, got.requested_end) == (dt.date(2026, 8, 1), dt.date(2026, 8, 31))
    text = task.artifacts[0].parts[0].text
    assert (
        "The data covers 2023-09-04 to 2026-08-30, so this answer covers 2026-08-01 to 2026-08-30."
        in text
    )
    assert "named no dates" not in text


@pytest.mark.anyio
async def test_full_history_is_the_whole_window_and_is_not_a_default(mcp_calls):
    task = await _send(
        create_app(SETTINGS, FakeLLM(reporting_request(PeriodAllTime(kind="all_time"))))
    )
    assert (mcp_calls[0]["start"], mcp_calls[0]["end"]) == (WINDOW_START, AS_OF)
    got = answer_of(task)
    assert (got.range_assumed, got.range_trimmed) == (False, False)
    assert "named no dates" not in task.artifacts[0].parts[0].text


@pytest.mark.anyio
async def test_no_period_is_the_flagged_default_and_never_trimmed(mcp_calls):
    task = await _send(create_app(SETTINGS, FakeLLM(req())), text="Any incidents?")
    got = answer_of(task)
    assert (got.range_assumed, got.range_trimmed) == (True, False)
    text = task.artifacts[0].parts[0].text
    assert "named no dates" in text and "The data covers" not in text


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("period", "reason", "asked"),
    [
        (
            PeriodRange.of_days(dt.date(2026, 8, 1), dt.date(2026, 1, 1)),
            "range_backwards",
            ("2026-08-01", "2026-01-01"),
        ),
        (
            PeriodNamed(kind="named", unit="year", year=2019),
            "range_outside_data",
            ("2019-01-01", "2019-12-31"),
        ),
    ],
)
async def test_a_period_decline_runs_no_query_and_carries_its_reason(
    mcp_calls, period, reason, asked
):
    task = await _send(create_app(SETTINGS, FakeLLM(reporting_request(period))))
    assert task.status.state == base.TaskState.TASK_STATE_FAILED
    code, text = _failure(task)
    assert code == "not_supported" and not task.artifacts
    assert mcp_calls == []
    assert decline_of(task) == {
        "reason": reason,
        "requested_start": asked[0],
        "requested_end": asked[1],
    }
    assert all(date in text for date in asked)
    assert "2023-09-04 to 2026-08-30" in text or reason == "range_backwards"
    # The parsed request travels with the decline, as for every other decline.
    parsed = MessageToDict(task.status.message.metadata)["parsed_request"]
    assert parsed["metric"] == "incident_count" and "start" not in parsed


@pytest.mark.anyio
async def test_an_unrecognised_period_is_declined_with_the_supported_wording(mcp_calls):
    llm = FakeLLM(reporting_request(PeriodUnrecognised(kind="unrecognised")))
    task = await _send(create_app(SETTINGS, llm), text="Incidents during the holidays?")
    code, text = _failure(task)
    assert code == "not_supported" and text == NOT_SUPPORTED_TEXT and mcp_calls == []
    assert decline_of(task) == {
        "reason": "period_not_supported",
        "requested_start": None,
        "requested_end": None,
    }


@pytest.mark.anyio
async def test_a_request_decline_comes_before_a_period_decline(mcp_calls):
    """The request's own rules (here an unsupported metric) are checked first, so the user is
    not told about a period for a question that could not be answered anyway."""
    llm = FakeLLM(
        ReportingRequest(
            metric="unsupported", period=PeriodNamed(kind="named", unit="year", year=2019)
        )
    )
    task = await _send(create_app(SETTINGS, llm))
    assert "period_decline" not in MessageToDict(task.status.message.metadata)
    assert mcp_calls == []


@pytest.mark.anyio
async def test_a_period_expression_that_fails_validation_takes_the_parse_failure_path(mcp_calls):
    """R6: `past` with n outside 1 to 120 is not repaired or coerced. The model client raises
    LLMOutputInvalid for output that does not validate; the agent's existing path answers
    `unclear_question` and queries nothing."""
    with pytest.raises(ValueError):
        PeriodNamed(kind="named", unit="month", month=13)
    llm = FakeLLM(error=LLMOutputInvalid("bad", raw_text='{"period": {"kind": "past", "n": 0}}'))
    task = await _send(create_app(SETTINGS, llm))
    assert task.status.state == base.TaskState.TASK_STATE_FAILED
    assert _failure(task)[0] == "unclear_question" and mcp_calls == []


def test_the_trim_sentence_is_in_the_rendered_answer_only_when_trimmed():
    figures = summary(dt.date(2026, 8, 1), AS_OF)
    kwargs = dict(request=req(), start=dt.date(2026, 8, 1), end=AS_OF, as_of=AS_OF, figures=figures)
    request = reporting_request(PeriodNamed(kind="named", unit="month", month=8))
    trimmed = ReportingAnswer(
        **{**kwargs, "request": request},
        range_assumed=False,
        range_trimmed=True,
        requested_start=dt.date(2026, 8, 1),
        requested_end=dt.date(2026, 8, 31),
    )
    plain = ReportingAnswer(**{**kwargs, "request": request}, range_assumed=False)
    sentence = "The data covers 2023-09-04 to 2026-08-30, so this answer covers 2026-08-01 to"
    assert sentence in render_answer(trimmed)
    assert "The data covers" not in render_answer(plain)
    default = ReportingAnswer(**kwargs, range_assumed=True)
    assert "The data covers" not in render_answer(default)


def test_an_answer_cannot_claim_a_trim_without_the_requested_dates():
    figures = summary(dt.date(2026, 8, 1), AS_OF)
    with pytest.raises(ValueError):
        ReportingAnswer(
            request=reporting_request(PeriodNamed(kind="named", unit="month", month=8)),
            start=dt.date(2026, 8, 1),
            end=AS_OF,
            range_assumed=False,
            range_trimmed=True,
            as_of=AS_OF,
            figures=figures,
        )
    with pytest.raises(ValueError):  # and `range_assumed` is true only for `none`
        ReportingAnswer(
            request=reporting_request(PeriodAllTime(kind="all_time")),
            start=WINDOW_START,
            end=AS_OF,
            range_assumed=True,
            as_of=AS_OF,
            figures=summary(WINDOW_START, AS_OF),
        )
    assert PeriodNone(kind="none").kind == "none"
