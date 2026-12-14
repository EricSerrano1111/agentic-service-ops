"""Fixed inputs for the interpretation readings (ADR-089, ADR-130).

Each case is what `Verifier._reading_of` is given: a domain, a kind, the parsed request and,
for an answer, the fields of the answer that the reading may use. `qa_v2_readings.json` holds
what the pre-ADR-130 code built from these cases; it was captured before that code was changed
and is never regenerated."""

from __future__ import annotations

import datetime as dt
from types import SimpleNamespace

from schemas import (
    ForecastRequest,
    PeriodRange,
    ReportingRequest,
    SentimentRequest,
    VerificationRequest,
)


def _d(value: str) -> dt.date:
    return dt.date.fromisoformat(value)


def _reporting(period: dict, **fields) -> ReportingRequest:
    return ReportingRequest(**{"metric": "incident_count", **fields}, period=period)


def _sentiment(period: dict, **fields) -> SentimentRequest:
    return SentimentRequest(period=period, **fields)


def _answer(request, start, end, *, assumed=False, asked=None, bucket=None):
    return SimpleNamespace(
        request=request,
        start=_d(start),
        end=_d(end),
        range_assumed=assumed,
        range_trimmed=asked is not None,
        requested_start=_d(asked[0]) if asked else None,
        requested_end=_d(asked[1]) if asked else None,
        summary=SimpleNamespace(bucket=bucket),
    )


NONE = {"kind": "none"}
PREVIOUS_MONTH = {"kind": "previous", "unit": "month"}
AUGUST = {"kind": "named", "unit": "month", "month": 8}
NEXT_MONTH = {"kind": "next", "unit": "month"}
DAYS = PeriodRange.of_days(_d("2026-03-01"), _d("2026-06-30")).model_dump(mode="json")

#: name -> (domain, kind, request, parsed answer or None)
CASES: dict[str, tuple] = {
    "reporting_answer": (
        "reporting",
        "answer",
        _reporting(PREVIOUS_MONTH, metric="sla_compliance", group_by="region"),
        ("2026-07-01", "2026-07-31", {}),
    ),
    "reporting_answer_none": (
        "reporting",
        "answer",
        _reporting(NONE, region="west"),
        ("2026-07-01", "2026-07-31", {"assumed": True}),
    ),
    "reporting_answer_trimmed": (
        "reporting",
        "answer",
        _reporting(AUGUST, account_name="Meridian Foods"),
        ("2026-08-01", "2026-08-30", {"asked": ("2026-08-01", "2026-08-31")}),
    ),
    "reporting_decline_named": (
        "reporting",
        "decline",
        _reporting(DAYS, metric="unsupported"),
        None,
    ),
    "reporting_decline_none": (
        "reporting",
        "decline",
        _reporting(NONE, region="unsupported"),
        None,
    ),
    "reporting_decline_period_would_decline": (
        "reporting",
        "decline",
        _reporting(NEXT_MONTH, metric="unsupported"),
        None,
    ),
    "sentiment_answer_trend_none": (
        "sentiment",
        "answer",
        _sentiment(NONE, want_trend=True, bucket="quarter"),
        ("2026-03-01", "2026-08-30", {"assumed": True, "bucket": "month"}),
    ),
    "sentiment_answer_trimmed": (
        "sentiment",
        "answer",
        _sentiment(AUGUST, region="west", want_examples=True, example_label="negative"),
        ("2026-08-01", "2026-08-30", {"asked": ("2026-08-01", "2026-08-31"), "bucket": "month"}),
    ),
    "sentiment_answer": (
        "sentiment",
        "answer",
        _sentiment(PREVIOUS_MONTH),
        ("2026-07-01", "2026-07-31", {"bucket": "month"}),
    ),
    "sentiment_decline_named": (
        "sentiment",
        "decline",
        _sentiment(PREVIOUS_MONTH, unsupported="account"),
        None,
    ),
    "sentiment_decline_trend_none": (
        "sentiment",
        "decline",
        _sentiment(NONE, want_trend=True, bucket="quarter", unsupported="technician"),
        None,
    ),
    "forecast_answer": (
        "forecast",
        "answer",
        ForecastRequest(slice="install", horizon_weeks=10),
        ("2026-08-31", "2026-11-08", {}),
    ),
    "forecast_decline": (
        "forecast",
        "decline",
        ForecastRequest(unsupported="region"),
        None,
    ),
}


def verification_request(name: str) -> tuple[VerificationRequest, object]:
    """(the request QA is sent, the parsed answer it stands for, or None for a decline)."""
    domain, kind, request, answered = CASES[name]
    if kind == "answer":
        start, end, extra = answered
        parsed = _answer(request, start, end, **extra)
        return (
            VerificationRequest(domain=domain, kind=kind, question="q", text="t", answer={}),
            parsed,
        )
    return (
        VerificationRequest(
            domain=domain,
            kind=kind,
            question="q",
            text="t",
            error_code="not_supported",
            parsed_request=request.model_dump(mode="json"),
        ),
        None,
    )
