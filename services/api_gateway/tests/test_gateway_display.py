"""The "Interpreted as:" line, the qa_status words and the response mapping (data dictionary §6,
"Answer display (UI)")."""

from __future__ import annotations

import logging

import httpx
import pytest
from api_gateway.interpret import (
    answer_without_warning,
    headline,
    interpreted_as,
    qa_text,
    view,
)
from gateway_testkit import Kit, answered


@pytest.fixture
def kit(tmp_path) -> Kit:
    return Kit(tmp_path)


def reporting(**request) -> dict:
    body = answered()
    body["reporting"]["request"] |= request
    return body


def test_a_reporting_answer_shows_measure_resolved_dates_and_region():
    assert interpreted_as(answered()) == (
        "Area: incident reporting · Measure: SLA compliance · "
        "Period: 2026-08-01 to 2026-08-30 · Region: Northeast"
    )


def test_resolved_dates_come_from_the_answer_not_the_requests_period_expression():
    body = answered()
    # ADR-128: the request holds a period expression ("August 2026"), never dates; the line
    # shows the answer's resolved dates.
    assert "start" not in body["reporting"]["request"]
    assert "Period: 2026-08-01 to 2026-08-30" in interpreted_as(body)


def test_an_assumed_range_says_so():
    body = answered()
    body["reporting"]["range_assumed"] = True
    assert interpreted_as(body).endswith(
        "(assumed: the question named no dates) · Region: Northeast"
    )


def test_no_region_is_all_regions_and_other_fields_appear_only_when_present():
    line = interpreted_as(reporting(region=None, group_by="service_type", account_name="Acme"))
    assert line == (
        "Area: incident reporting · Measure: SLA compliance · Period: 2026-08-01 to 2026-08-30"
        " · Region: all regions · Account: Acme · Breakdown: service type"
    )
    assert "Technician" not in line


def test_a_technician_is_shown_as_typed():
    assert "Technician: Priya N." in interpreted_as(reporting(technician_name="Priya N."))


def test_a_decline_with_an_unsupported_region_says_region_not_recognised():
    body = {
        "answer": "I can only restrict a question to one of four regions.",
        "outcome": "not_available",
        "route": {"route": "reporting"},
        "reporting": None,
        "parsed_request": {
            "metric": "sla_compliance",
            "region": "unsupported",
            "period": {"kind": "named", "unit": "month", "month": 8, "year": 2026},
        },
    }
    # ADR-128: the request carries a period expression, not dates, and a decline of another
    # kind has no resolved range, so the Period part is omitted (data dictionary section 6,
    # "Answer display (UI)", rule 2).
    assert interpreted_as(body) == (
        "Area: incident reporting · Measure: SLA compliance · Region: not recognised"
    )


def test_a_decline_for_an_unsupported_metric_says_measure_not_recognised_once():
    """L-110, data dictionary section 6 rule 2's table: the value is "not recognised", so the
    part reads "Measure: not recognised", not "Measure: measure not recognised"."""
    body = {
        "answer": "I can't report that measure.",
        "outcome": "not_available",
        "route": {"route": "reporting"},
        "reporting": None,
        "parsed_request": {"metric": "unsupported"},
    }
    line = interpreted_as(body)
    assert line == "Area: incident reporting · Measure: not recognised · Region: all regions"
    assert "measure not recognised" not in line


def test_a_sentiment_answer():
    body = {
        "route": {"route": "sentiment"},
        "sentiment": {
            "request": {
                "region": None,
                "bucket": "month",
                "want_trend": True,
                "want_examples": False,
                "unsupported": None,
            },
            "start": "2026-05-01",
            "end": "2026-07-31",
            "range_assumed": False,
        },
    }
    assert interpreted_as(body) == (
        "Area: customer sentiment · Measure: sentiment trend · "
        "Period: 2026-05-01 to 2026-07-31 · Region: all regions · Breakdown: month"
    )


def test_a_forecast_answer_shows_the_resolved_weeks_and_the_horizon():
    body = {
        "route": {"route": "forecast"},
        "forecast": {
            "request": {"slice": "total", "horizon_weeks": 8, "want_history": False},
            "requested_first_week": "2026-08-31",
            "requested_last_week": "2026-10-19",
            "range_assumed": False,
        },
    }
    assert interpreted_as(body) == (
        "Area: volume forecast · Measure: weekly service request volume · "
        "Slice: all service types · Period: weeks starting 2026-08-31 to 2026-10-19 · "
        "Horizon: next 8 weeks"
    )


@pytest.mark.parametrize("route", ["multi_domain", "out_of_scope", "ambiguous", None])
def test_no_line_when_no_specialist_read_the_question(route):
    assert interpreted_as({"route": {"route": route} if route else {}}) is None


def test_a_decline_without_a_valid_parsed_request_has_no_line():
    assert interpreted_as({"route": {"route": "reporting"}, "parsed_request": None}) is None


# ---------------------------------------------------------------- qa_status words


def test_verified_never_reads_as_verified_correct():
    words = qa_text("verified")
    assert words.startswith("Figures checked for the request as interpreted")
    assert "correct" not in words.lower()


def test_every_qa_status_has_the_documented_words_and_not_applicable_has_none():
    assert qa_text("failed").startswith("Not verified")
    assert qa_text("unavailable").startswith("Not verified")
    assert qa_text("not_checked").startswith("Not checked")
    assert qa_text("not_applicable") is None


@pytest.mark.parametrize(
    ("outcome", "reason"),
    [
        ("needs_clarification", "technician_ambiguous"),
        ("needs_clarification", "intent_ambiguous"),
        ("not_available", None),  # a specialist's decline (`not_supported`)
    ],
)
def test_no_verification_line_when_the_response_carries_no_figures(kit, outcome, reason):
    kit.upstream.body = answered(outcome=outcome, reason=reason, qa_status="verified")
    kit.sign_in()
    body = kit.ask().json()
    assert body["qa_status"] == "verified" and body["qa_text"] is None
    assert body["interpreted_as"] == (
        "Area: incident reporting · Measure: SLA compliance · "
        "Period: 2026-08-01 to 2026-08-30 · Region: Northeast"
    )  # the "Interpreted as:" line is unchanged


def test_an_answered_response_with_figures_still_shows_the_verified_words(kit):
    kit.sign_in()
    assert kit.ask().json()["qa_text"] == (
        "Figures checked for the request as interpreted. "
        "Check that the “Interpreted as” line matches your question."
    )


def test_the_other_statuses_are_unchanged_by_the_outcome_condition():
    for status, start in (("failed", "Not verified"), ("unavailable", "Not verified")):
        assert qa_text(status, "degraded").startswith(start)
    assert qa_text("not_checked", "degraded").startswith("Not checked")
    assert qa_text("not_checked", "answered").startswith("Not checked")
    assert qa_text("not_applicable", "declined") is None


# ---------------------------------------------------------------- response mapping


def test_the_view_carries_only_the_displayed_fields(kit):
    kit.sign_in()
    r = kit.ask("How is SLA?")
    assert r.status_code == 200
    body = r.json()
    assert set(body) == {
        "question",
        "answer",
        "outcome",
        "headline",
        "interpreted_as",
        "qa_status",
        "qa_text",
        "escalate",
        "warning",
        "trace_id",
        "journey",
    }
    assert body["question"] == "How is SLA?"
    assert body["interpreted_as"].startswith("Area: incident reporting · Measure: SLA compliance")
    assert body["qa_text"].startswith("Figures checked")
    assert "route" not in body and "reporting" not in body and "task_id" not in body


def test_a_degraded_answer_shows_the_warning_once(kit):
    warning = (
        "Verification (QA) is temporarily unavailable, so this answer could not be "
        "checked and is not verified."
    )
    kit.upstream.body = answered(
        outcome="degraded",
        escalate=True,
        warning=warning,
        qa_status="unavailable",
        answer=warning + "\n\nNot verified: SLA compliance was 94.1%.",
    )
    kit.sign_in()
    body = kit.ask().json()
    assert body["escalate"] is True and body["warning"] == warning
    assert body["answer"] == "Not verified: SLA compliance was 94.1%."
    assert body["qa_text"].startswith("Not verified")


def test_answer_without_warning_leaves_other_text_alone():
    assert answer_without_warning("plain", None) == "plain"
    assert answer_without_warning("plain", "other") == "plain"


UPSTREAM_DETAIL = "http://mcp-incidents:8101 SELECT secret FROM incidents failed: trace 0xBEEF"
DATA_MSG = "The data service is unavailable right now. Please try again later."
MAPPED = [
    ("agent_task_failed", 502, DATA_MSG),
    ("agent_unavailable", 502, DATA_MSG),
    ("predictions_incomplete", 502, DATA_MSG),
    ("unclear_question", 422, "I couldn't interpret the question. Please rephrase it."),
    (
        "invalid_range",
        422,
        "The date range in the question can't be answered. Please check the dates and try again.",
    ),
    (
        "rate_limited",
        429,
        "The language model is rate-limited right now. Please try again in about a minute.",
    ),
    (
        "daily_quota_exhausted",
        503,
        "The language model's daily quota is used up. It resets at midnight Pacific time.",
    ),
    (
        "model_unavailable",
        503,
        "The language model is temporarily unavailable. Please try again shortly.",
    ),
    ("internal_error", 500, "Something went wrong on our side. Please try again."),
]


@pytest.mark.parametrize(("code", "status", "message"), MAPPED, ids=[m[0] for m in MAPPED])
def test_each_known_upstream_error_code_maps_to_one_fixed_message(kit, code, status, message):
    kit.upstream.status = status
    kit.upstream.body = {"error": code, "detail": UPSTREAM_DETAIL, "trace_id": "t"}
    kit.sign_in()
    r = kit.ask()
    assert r.status_code == status
    assert r.json() == {"error": code, "detail": message}


def test_an_unknown_upstream_code_gets_the_one_generic_message(kit):
    kit.upstream.status = 502
    kit.upstream.body = {"error": "made_up_code", "detail": UPSTREAM_DETAIL, "trace_id": "t"}
    kit.sign_in()
    r = kit.ask()
    assert r.status_code == 502
    assert r.json() == {
        "error": "upstream_error",
        "detail": "The service could not answer. Please try again.",
    }


def test_a_known_code_on_an_unexpected_status_is_the_generic_message(kit):
    kit.upstream.status = 418
    kit.upstream.body = {"error": "rate_limited", "detail": UPSTREAM_DETAIL}
    kit.sign_in()
    r = kit.ask()
    assert r.status_code == 502 and r.json()["error"] == "upstream_error"


@pytest.mark.parametrize(
    "code", [m[0] for m in MAPPED] + ["made_up_code", "x" * 80], ids=lambda c: c[:24]
)
def test_no_upstream_detail_string_reaches_the_response(kit, code):
    kit.upstream.status = 502
    kit.upstream.body = {"error": code, "detail": UPSTREAM_DETAIL, "trace_id": "t"}
    kit.sign_in()
    r = kit.ask()
    for fragment in ("mcp-incidents", "SELECT", "0xBEEF", "8101", UPSTREAM_DETAIL, "x" * 41):
        assert fragment not in r.text
    assert set(r.json()) == {"error", "detail"}


def test_the_upstream_detail_is_fingerprinted_in_the_log_and_not_returned(kit):
    import logging

    class Records(logging.Handler):
        def __init__(self) -> None:
            super().__init__(logging.DEBUG)
            self.records: list[logging.LogRecord] = []

        def emit(self, record: logging.LogRecord) -> None:
            self.records.append(record)

    handler, logger = Records(), logging.getLogger("gateway")
    logger.addHandler(handler)
    previous, was_disabled = logger.level, logger.disabled
    logger.setLevel(logging.INFO)
    logger.disabled = False  # a dictConfig in another test can leave it disabled
    try:
        kit.upstream.status = 502
        kit.upstream.body = {
            "error": "agent_task_failed",
            "detail": "The incidents query failed.",
            "trace_id": "trace-123",
        }
        kit.sign_in()
        r = kit.ask()
    finally:
        logger.removeHandler(handler)
        logger.setLevel(previous)
        logger.disabled = was_disabled
    assert "incidents query" not in r.text
    record = next(x for x in handler.records if x.getMessage() == "ask refused upstream")
    # The sentence can name what the user typed, so only its length and hash are logged (ADR-108).
    assert not hasattr(record, "upstream_detail")
    assert record.upstream_detail_chars == len("The incidents query failed.")
    assert len(record.upstream_detail_sha) == 12
    assert record.upstream_trace_id == "trace-123"


def test_a_timeout_waiting_for_the_orchestrator_is_a_fixed_504(kit):
    kit.upstream.raise_error = httpx.ReadTimeout("timed out talking to http://orchestrator:8000")
    kit.sign_in()
    r = kit.ask()
    assert r.status_code == 504
    assert r.json() == {
        "error": "deadline_exceeded",
        "detail": (
            "The question took too long to answer. Please try again, or ask for a shorter period."
        ),
    }
    assert "orchestrator" not in r.text


def test_an_unexpected_upstream_status_is_a_generic_502(kit):  # 418: not one it passes on
    kit.upstream.status = 418
    kit.upstream.body = {"error": "x", "detail": "http://internal-host:8000 exploded"}
    kit.sign_in()
    r = kit.ask()
    assert r.status_code == 502
    assert "internal-host" not in r.text


def test_an_unreachable_orchestrator_is_a_503_with_no_cause(kit):
    kit.upstream.raise_error = httpx.ConnectError("connect to http://orchestrator:8000 failed")
    kit.sign_in()
    r = kit.ask()
    assert r.status_code == 503
    assert "orchestrator" not in r.text and "connect" not in r.text.lower()


HTML_500 = (
    "<html><body><h1>500 Internal Server Error</h1><p>http://internal-host:8000</p></body></html>"
)
HTML_503 = "<!doctype html><title>503 Service Unavailable</title><p>The service is unavailable.</p>"


@pytest.mark.parametrize(
    ("status", "page"),
    [(500, HTML_500), (503, HTML_503), (429, HTML_503)],
    ids=["500", "503", "429"],
)
def test_an_orchestrator_reply_that_is_not_json_is_an_upstream_error_not_unreachable(
    kit, caplog, monkeypatch, status, page
):
    """L-108, data dictionary section 6 rule 5: the orchestrator answered, so it is not
    "unreachable" (503); an unrecognised reply gets the generic sentence, as 502."""
    # An earlier Alembic `fileConfig` in the same session disables existing loggers.
    monkeypatch.setattr(logging.getLogger("gateway.upstream"), "disabled", False)
    kit.upstream.status = status
    kit.upstream.raw_html = page
    kit.sign_in()
    with caplog.at_level("WARNING", logger="gateway.upstream"):
        r = kit.ask()
    assert r.status_code == 502
    assert r.json() == {
        "error": "upstream_error",
        "detail": "The service could not answer. Please try again.",
    }
    assert "internal-host" not in r.text
    lines = [rec for rec in caplog.records if rec.name == "gateway.upstream"]
    assert [(rec.status, rec.error) for rec in lines] == [(status, "non_json_body")]
    assert "internal-host" not in caplog.text and "Internal Server Error" not in caplog.text


def test_a_200_whose_body_is_not_json_is_not_shown_as_an_empty_answer(kit):
    """A 200 with an HTML body used to be `unreachable` (503); with `(200, {})` it would be an
    empty answer card. It is an unrecognised reply, so it takes the generic 502."""
    kit.upstream.raw_html = HTML_503
    kit.sign_in()
    r = kit.ask()
    assert r.status_code == 502
    assert r.json()["error"] == "upstream_error"


def test_a_connection_failure_is_still_a_503_after_the_non_json_change(kit):
    kit.upstream.raise_error = httpx.ConnectError("connect to http://orchestrator:8000 failed")
    kit.sign_in()
    r = kit.ask()
    assert r.status_code == 503
    assert r.json()["error"] == "service_unavailable"


def test_one_post_and_no_retry_per_question(kit):
    kit.upstream.status = 503
    kit.upstream.body = {"error": "model_unavailable", "detail": "Please try again shortly."}
    kit.sign_in()
    kit.ask()
    assert len(kit.upstream.requests) == 1
    assert kit.upstream.requests[0].url.path == "/ask"


# ---------------------------------------------------------------- the headline figure (rule 8)

SLA_TEXT = (
    "As of 2026-08-30: For the northeast region, SLA compliance was 88.13% from 2026-08-01 to "
    "2026-08-30 (inclusive, UTC), based on 160 dispatched requests: 141 completed within their "
    "SLA window."
)
SHARE_FIGURES = {
    "metric": "sla_compliance",
    "group_by": None,
    "numerator": 141,
    "denominator": 160,
    "rate": "0.8813",
}


def sla_body(**top) -> dict:
    body = answered(answer=SLA_TEXT)
    body["reporting"]["figures"] = dict(SHARE_FIGURES)
    return body | top


def count_body() -> dict:
    text = "As of 2026-08-30: 1,204 incidents reported from 2026-08-01 to 2026-08-30."
    body = answered(answer=text)
    body["reporting"]["request"] |= {"metric": "incident_count", "region": None}
    body["reporting"]["figures"] = {
        "metric": "incident_count",
        "group_by": None,
        "incident_count": 1204,
    }
    return body


def test_an_sla_answer_gets_the_figure_as_printed_and_a_caption():
    body = sla_body()
    assert headline(body, SLA_TEXT) == {
        "figure": "88.13%",
        "caption": "SLA compliance, Northeast · 141 of 160 dispatched requests",
    }


def test_a_count_gets_its_figure_and_a_caption_with_no_denominator():
    body = count_body()
    assert headline(body, body["answer"]) == {
        "figure": "1,204",
        "caption": "incident count, all regions",
    }


def test_a_first_time_fix_rate_uses_completed_requests_and_the_singular_for_one():
    body = sla_body()
    body["reporting"]["request"]["metric"] = "first_time_fix_rate"
    body["reporting"]["figures"] |= {
        "metric": "first_time_fix_rate",
        "numerator": 1,
        "denominator": 1,
        "rate": "1.0000",
    }
    text = "The first-time fix rate was 100.00% based on 1 completed request: 1 needed no return."
    assert headline(body, text) == {
        "figure": "100.00%",
        "caption": "first-time fix rate, Northeast · 1 of 1 completed request",
    }


def test_an_incident_rate_gets_no_headline():
    body = sla_body()
    body["reporting"]["request"]["metric"] = "incident_rate"
    body["reporting"]["figures"] = {
        "metric": "incident_rate",
        "group_by": None,
        "numerator": 12,
        "denominator": 300,
        "rate": "4.0000",
    }
    text = "4.0000 incidents per 100 completed requests: 12 incidents over 300 completed requests."
    assert headline(body, text) is None


@pytest.mark.parametrize(
    "change",
    [
        {"outcome": "degraded"},
        {"outcome": "needs_clarification"},
        {"qa_status": "failed"},
        {"qa_status": "unavailable"},
        {"qa_status": "not_checked"},
        {"qa_status": "not_applicable"},
        {"route": {"route": "sentiment"}},
        {"route": None},
    ],
)
def test_each_condition_on_its_own_removes_the_headline(change):
    assert headline(sla_body(**change), SLA_TEXT) is None


def test_a_breakdown_removes_the_headline():
    body = sla_body()
    body["reporting"]["request"]["group_by"] = "region"
    assert headline(body, SLA_TEXT) is None
    body = sla_body()
    body["reporting"]["figures"]["group_by"] = "region"
    assert headline(body, SLA_TEXT) is None


def test_a_metric_outside_the_list_has_no_headline():
    body = sla_body()
    body["reporting"]["request"]["metric"] = "repeat_visit_drivers"
    body["reporting"]["figures"]["metric"] = "repeat_visit_drivers"
    assert headline(body, SLA_TEXT) is None


@pytest.mark.parametrize("field", ["technician_name", "account_name"])
def test_a_technician_or_account_filter_removes_the_headline(field):
    body = sla_body()
    body["reporting"]["request"][field] = "Someone"
    assert headline(body, SLA_TEXT) is None


def test_a_figure_that_is_not_in_the_answer_text_gives_no_headline():
    body = sla_body()
    assert headline(body, SLA_TEXT.replace("88.13%", "88.1%")) is None
    assert headline(body, SLA_TEXT.replace("160 dispatched", "161 dispatched")) is None
    assert headline(count_body(), "No incidents are shown here.") is None


@pytest.mark.parametrize(
    "change",
    [
        {"rate": None},
        {"denominator": 0},
        {"numerator": "x"},
        {"rate": "oops"},
        {"numerator": True},
    ],
)
def test_missing_or_malformed_figures_give_none_never_an_error(change):
    body = sla_body()
    body["reporting"]["figures"] |= change
    assert headline(body, SLA_TEXT) is None


@pytest.mark.parametrize("figures", [None, {}, "x"])
def test_absent_figures_give_none(figures):
    body = sla_body()
    body["reporting"]["figures"] = figures
    assert headline(body, SLA_TEXT) is None
    assert headline({"outcome": "answered", "qa_status": "verified", "reporting": "x"}, "t") is None


def test_the_ask_response_carries_the_headline(kit):
    kit.upstream.body = sla_body()
    kit.sign_in()
    body = kit.ask().json()
    assert body["headline"]["figure"] == "88.13%"
    assert body["answer"] == SLA_TEXT


def test_an_answer_without_a_single_figure_carries_headline_null(kit):
    kit.sign_in()
    assert kit.ask().json()["headline"] is None  # the stock answer's figures hold no numbers


# --------------------------------------------------------------------------- ADR-128: the period


def trimmed(**more) -> dict:
    body = answered()
    body["reporting"] |= {
        "range_trimmed": True,
        "requested_start": "2026-08-01",
        "requested_end": "2026-08-31",
    } | more
    return body


def test_a_trimmed_answer_says_what_the_data_covers():
    assert (
        "Period: 2026-08-01 to 2026-08-30 (trimmed: the data covers 2023-09-04 to 2026-08-30)"
        in (interpreted_as(trimmed()))
    )


def test_an_untrimmed_answer_has_no_trim_suffix():
    assert "trimmed" not in interpreted_as(answered())


def test_the_window_start_here_is_the_contract_constant():
    """The gateway installs no contract package, so it repeats the first day of the data window;
    this test holds the copy to the constant the agents and QA use."""
    from api_gateway.interpret import DATA_WINDOW_START
    from schemas import DATASET_WINDOW_START

    assert DATASET_WINDOW_START.isoformat() == DATA_WINDOW_START


def declined(reason: str, start=None, end=None) -> dict:
    return {
        "answer": "That period cannot be answered.",
        "outcome": "not_available",
        "route": {"route": "reporting"},
        "reporting": None,
        "parsed_request": {
            "metric": "incident_count",
            "period": {"kind": "named", "unit": "year", "year": 2019},
        },
        "period_decline": {"reason": reason, "requested_start": start, "requested_end": end},
    }


def test_a_backwards_range_shows_the_requested_dates_and_why():
    line = interpreted_as(declined("range_backwards", "2026-08-01", "2026-01-01"))
    assert line == (
        "Area: incident reporting · Measure: incident count · "
        "Period: 2026-08-01 to 2026-01-01 (end before start) · Region: all regions"
    )


def test_a_range_outside_the_data_shows_the_requested_dates_and_why():
    line = interpreted_as(declined("range_outside_data", "2019-01-01", "2019-12-31"))
    assert "Period: 2019-01-01 to 2019-12-31 (outside the data)" in line


def test_a_period_that_is_not_supported_has_no_period_part():
    line = interpreted_as(declined("period_not_supported"))
    assert line == "Area: incident reporting · Measure: incident count · Region: all regions"


def test_a_sentiment_period_decline_reads_the_same_way():
    body = declined("range_outside_data", "2019-01-01", "2019-12-31") | {
        "route": {"route": "sentiment"},
        "reporting": None,
        "sentiment": None,
        "parsed_request": {"period": {"kind": "named", "unit": "year", "year": 2019}},
    }
    assert "Period: 2019-01-01 to 2019-12-31 (outside the data)" in interpreted_as(body)


@pytest.mark.parametrize(
    ("status", "words"),
    [
        ("failed", "Not verified: the answer failed verification and is not shown."),
        ("unavailable", "Not verified: the checking service was unavailable."),
    ],
)
def test_a_degraded_period_decline_shows_interpreted_as_and_the_existing_verification_line(
    status, words
):
    """D15a, data dictionary section 6 rule 2 (note of 2026-12-15): the line is built from the
    degraded response's `parsed_request` and `period_decline` as for any period decline, and the
    verification line follows the wording of rule 3."""
    body = declined("range_outside_data", "2019-01-01", "2019-12-31") | {
        "outcome": "degraded",
        "escalate": True,
        "warning": "The answer failed verification (checks: x) and is not shown.",
        "answer": "The answer failed verification (checks: x) and is not shown.",
        "qa_status": status,
    }
    shown = view("When?", body)
    assert shown["interpreted_as"] == (
        "Area: incident reporting · Measure: incident count · "
        "Period: 2019-01-01 to 2019-12-31 (outside the data) · Region: all regions"
    )
    assert shown["qa_text"] == words
    assert shown["headline"] is None


def test_no_verification_line_on_a_period_decline():
    """L-99, unchanged: a decline carries no figures, so there is nothing for a "figures
    checked" line to claim."""
    body = declined("range_backwards", "2026-08-01", "2026-01-01")
    assert qa_text("verified", body["outcome"]) is None
