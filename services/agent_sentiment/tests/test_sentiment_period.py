"""The sentiment agent resolves the question's period in code (ADR-128; data dictionary
section 6): the model returns an expression, the agent queries the resolved dates, says so on
its own line when it trimmed, and declines without a query when the period cannot be answered."""

from __future__ import annotations

import datetime as dt

import pytest
import test_agent_sentiment as base
from agent_sentiment.app import create_app
from agent_sentiment.render import render_answer
from google.protobuf.json_format import MessageToDict
from llm import LLMOutputInvalid
from periods import NOT_SUPPORTED_TEXT
from schemas import (
    PeriodCurrent,
    PeriodNamed,
    PeriodNone,
    PeriodRange,
    PeriodUnrecognised,
    SentimentAnswer,
    SentimentRequest,
)
from test_agent_sentiment import AS_OF, SETTINGS, FakeLLM, _failure, _send, bucket, summary

anyio_backend = base.anyio_backend
mcp_calls = base.mcp_calls

SENTENCE = (
    "The data covers 2023-09-04 to 2026-08-30, so this answer covers 2026-08-01 to 2026-08-30."
)


def request(period, **fields) -> SentimentRequest:
    return SentimentRequest(period=period, **fields)


def answer_of(task) -> SentimentAnswer:
    _, data = task.artifacts[0].parts
    return SentimentAnswer.model_validate(MessageToDict(data.data))


def decline_of(task) -> dict:
    return MessageToDict(task.status.message.metadata)["period_decline"]


@pytest.mark.anyio
async def test_a_range_past_the_as_of_date_is_trimmed_queried_trimmed_and_says_so(mcp_calls):
    llm = FakeLLM(request(PeriodNamed(kind="named", unit="month", month=8)))
    task = await _send(create_app(SETTINGS, llm), text="How did customers feel in August?")
    assert task.status.state == base.TaskState.TASK_STATE_COMPLETED
    assert (mcp_calls[0]["start"], mcp_calls[0]["end"]) == ("2026-08-01", "2026-08-30")
    got = answer_of(task)
    assert (got.range_trimmed, got.range_assumed) == (True, False)
    assert (got.requested_start, got.requested_end) == (dt.date(2026, 8, 1), dt.date(2026, 8, 31))
    text = task.artifacts[0].parts[0].text
    assert SENTENCE in text.splitlines()  # its own line
    assert "no period was named" not in text


@pytest.mark.anyio
async def test_a_current_week_is_resolved_by_code(mcp_calls):
    llm = FakeLLM(request(PeriodCurrent(kind="current", unit="week")))
    await _send(create_app(SETTINGS, llm), text="Sentiment this week?")
    assert (mcp_calls[0]["start"], mcp_calls[0]["end"]) == ("2026-08-24", "2026-08-30")


@pytest.mark.anyio
async def test_no_period_keeps_the_defaults_flagged_and_untrimmed(mcp_calls):
    trend = await _send(
        create_app(SETTINGS, FakeLLM(request(PeriodNone(kind="none"), want_trend=True)))
    )
    assert (mcp_calls[0]["start"], mcp_calls[0]["end"]) == ("2026-03-01", "2026-08-30")
    got = answer_of(trend)
    assert (got.range_assumed, got.range_trimmed) == (True, False)
    text = trend.artifacts[0].parts[0].text
    assert "no period was named" in text and "The data covers" not in text

    plain = await _send(create_app(SETTINGS, FakeLLM(request(PeriodNone(kind="none")))))
    assert (mcp_calls[1]["start"], mcp_calls[1]["end"]) == ("2026-07-01", "2026-07-31")
    assert answer_of(plain).range_assumed is True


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
    task = await _send(create_app(SETTINGS, FakeLLM(request(period))))
    code, text = _failure(task)
    assert code == "not_supported" and not task.artifacts and mcp_calls == []
    assert decline_of(task) == {
        "reason": reason,
        "requested_start": asked[0],
        "requested_end": asked[1],
    }
    assert all(date in text for date in asked)
    parsed = MessageToDict(task.status.message.metadata)["parsed_request"]
    assert "start" not in parsed and parsed["period"]["kind"] in ("range", "named")


@pytest.mark.anyio
async def test_an_unrecognised_period_is_declined_with_the_supported_wording(mcp_calls):
    llm = FakeLLM(request(PeriodUnrecognised(kind="unrecognised")))
    task = await _send(create_app(SETTINGS, llm), text="Sentiment around the holidays?")
    code, text = _failure(task)
    assert code == "not_supported" and text == NOT_SUPPORTED_TEXT and mcp_calls == []
    assert decline_of(task)["reason"] == "period_not_supported"


@pytest.mark.anyio
async def test_an_unsupported_dimension_is_declined_before_the_period(mcp_calls):
    llm = FakeLLM(request(PeriodNamed(kind="named", unit="year", year=2019), unsupported="account"))
    task = await _send(create_app(SETTINGS, llm))
    assert "period_decline" not in MessageToDict(task.status.message.metadata)
    assert mcp_calls == []


@pytest.mark.anyio
async def test_a_period_that_fails_validation_takes_the_parse_failure_path(mcp_calls):
    """R6: nothing is coerced or repaired; the parse's existing failure path answers."""
    llm = FakeLLM(error=LLMOutputInvalid("bad", raw_text='{"period": {"kind": "past", "n": 999}}'))
    task = await _send(create_app(SETTINGS, llm))
    assert task.status.state == base.TaskState.TASK_STATE_FAILED
    assert _failure(task)[0] == "unclear_question" and mcp_calls == []


def test_the_trim_line_is_rendered_only_when_trimmed():
    s = summary([bucket("2026-08", 40, 8)], start=dt.date(2026, 8, 1), end=AS_OF)
    asked = {"requested_start": dt.date(2026, 8, 1), "requested_end": dt.date(2026, 8, 31)}
    named = request(PeriodNamed(kind="named", unit="month", month=8))
    trimmed = SentimentAnswer(
        request=named,
        start=dt.date(2026, 8, 1),
        end=AS_OF,
        range_assumed=False,
        range_trimmed=True,
        as_of=AS_OF,
        summary=s,
        **asked,
    )
    plain = trimmed.model_copy(update={"range_trimmed": False, "requested_start": None})
    assert SENTENCE in render_answer(trimmed).splitlines()
    assert "The data covers" not in render_answer(plain.model_copy(update={"requested_end": None}))
