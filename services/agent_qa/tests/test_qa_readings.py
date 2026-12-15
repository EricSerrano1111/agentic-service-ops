"""ADR-130's reading variants: what the interpretation check is shown, for each prompt
`QA_INTERP_PROMPT` can name. `qa_interp_v2`'s reading is pinned to what the code built before
ADR-130, so falling back to it is falling back to the same input."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from agent_qa.config import Settings, _interp_prompt
from agent_qa.interpretation import (
    NONE_PERIOD_SOURCE,
    PROMPT_NAME,
    READING_VARIANTS,
    Interpreter,
    load_interp_prompt,
)
from agent_qa.verify import Verifier, reading_for_request
from qa_fakes import AS_OF, SETTINGS, FakeLLM
from qa_reading_cases import CASES, verification_request

PINNED = json.loads((Path(__file__).parent / "qa_v2_readings.json").read_text("utf-8"))
DATE = re.compile(r"\d{4}-\d{2}(-\d{2})?")


def reading(prompt: str, name: str) -> str:
    """What `Verifier` hands the model for case `name` when the service runs `prompt`."""
    request, parsed = verification_request(name)
    verifier = Verifier.__new__(Verifier)
    verifier.settings = SETTINGS
    verifier.interpreter = Interpreter(FakeLLM(), load_interp_prompt(prompt))
    if parsed is not None:
        verifier._parse_answer = lambda _req: parsed
    return verifier._reading_of(request)


# ---------------------------------------------------------------- v2: unchanged


@pytest.mark.parametrize("name", sorted(CASES))
def test_the_v2_reading_is_byte_for_byte_what_it_was_before_adr_130(name):
    assert sorted(PINNED) == sorted(CASES)
    assert reading("qa_interp_v2", name) == PINNED[name]


def test_the_v2_reading_still_states_a_trim():
    assert "trimmed to the data, the question asked for" in PINNED["reporting_answer_trimmed"]


# ---------------------------------------------------------------- v4 and v4c: exact JSON

FIELDS = {
    "technician_name": None,
    "region": None,
    "account_name": None,
}
YEARLESS_AUGUST = {"kind": "named", "unit": "month", "month": 8, "quarter": None, "year": None}


def reporting(period, **fields) -> dict:
    out = {"metric": "incident_count", "breakdown": None, **FIELDS, **fields}
    if period is not None:
        out["period"] = period
    return out


def sentiment(period, bucket, **fields) -> dict:
    out = {"route": "sentiment", "region": fields.pop("region", None)}
    if period is not None:
        out["period"] = period
    return out | {
        "bucket": bucket,
        "wants_trend": fields.pop("wants_trend", False),
        "wants_example_comments": fields.pop("wants_examples", False),
        "example_comment_label": fields.pop("label", None),
        "unsupported_breakdown": fields.pop("unsupported", None),
    }


NONE = {"kind": "none", "source": NONE_PERIOD_SOURCE}

#: case -> (the period the v4 reading carries, a builder of the rest)
EXPECTED = {
    "reporting_answer": (
        {"kind": "previous", "unit": "month"},
        lambda p: reporting(p, metric="sla_compliance", breakdown="region"),
    ),
    "reporting_answer_none": (NONE, lambda p: reporting(p, region="west")),
    "reporting_answer_trimmed": (
        YEARLESS_AUGUST,
        lambda p: reporting(p, account_name="Meridian Foods"),
    ),
    "reporting_decline_none": (NONE, lambda p: reporting(p, region="unsupported")),
    "reporting_decline_period_would_decline": (
        {"kind": "next", "unit": "month", "n": 1},
        lambda p: reporting(p, metric="unsupported"),
    ),
    "sentiment_answer_trend_none": (
        NONE,
        # the bucket the answer used (monthly whatever was asked), not the parsed one
        lambda p: sentiment(p, "month", wants_trend=True),
    ),
    "sentiment_answer_trimmed": (
        YEARLESS_AUGUST,
        lambda p: sentiment(p, "month", region="west", wants_examples=True, label="negative"),
    ),
    "sentiment_answer": (
        {"kind": "previous", "unit": "month"},
        lambda p: sentiment(p, "month"),
    ),
    "sentiment_decline_named": (
        {"kind": "previous", "unit": "month"},
        lambda p: sentiment(p, "month", unsupported="account"),
    ),
    "sentiment_decline_trend_none": (
        NONE,
        lambda p: sentiment(p, "quarter", wants_trend=True, unsupported="technician"),
    ),
}


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_the_v4_reading_carries_the_period_expression_and_the_v4c_reading_none(name):
    period, build = EXPECTED[name]
    assert reading("qa_interp_v4", name) == json.dumps(build(period), indent=1)
    assert reading("qa_interp_v4c", name) == json.dumps(build(None), indent=1)


def test_a_range_is_carried_as_its_points():
    got = json.loads(reading("qa_interp_v4", "reporting_decline_named"))["period"]
    assert got["kind"] == "range"
    assert got["start"] == {
        "granularity": "day",
        "year": 2026,
        "quarter": None,
        "month": 3,
        "day": 1,
    }


@pytest.mark.parametrize("prompt", [p for p, v in READING_VARIANTS.items() if v != "dates"])
@pytest.mark.parametrize("name", sorted(n for n, c in CASES.items() if c[0] != "forecast"))
def test_no_reading_but_v2s_holds_a_date_an_as_of_or_a_trim_note(prompt, name):
    text = reading(prompt, name)
    assert not DATE.search(text)
    assert "as_of" not in text and "date_range" not in text and "trimmed" not in text


@pytest.mark.parametrize("prompt", sorted(READING_VARIANTS))
@pytest.mark.parametrize("name", ["forecast_answer", "forecast_decline"])
def test_the_forecast_reading_is_the_same_in_every_variant(prompt, name):
    assert reading(prompt, name) == PINNED[name]


def test_the_shared_function_refuses_the_dates_variant_outside_forecast():
    request = CASES["reporting_answer"][2]
    with pytest.raises(ValueError, match="needs the resolved dates"):
        reading_for_request("dates", "reporting", request, as_of=AS_OF)


# ---------------------------------------------------------------- the setting


def environment(monkeypatch, prompt: str) -> None:
    for name in ("POSTGRES_HOST", "POSTGRES_DB", "DB_ROLE_QA_USER", "DB_ROLE_QA_PASSWORD"):
        monkeypatch.setenv(name, "x")
    monkeypatch.delenv("CLOUD_SQL_INSTANCE", raising=False)
    monkeypatch.setenv("QA_INTERP_PROMPT", prompt)


def test_the_default_is_v4c_and_the_setting_names_the_prompt_and_its_reading():
    assert PROMPT_NAME == "qa_interp_v4c" == Settings.interp_prompt
    assert _interp_prompt(None) == _interp_prompt("") == PROMPT_NAME
    for name, variant in READING_VARIANTS.items():
        assert _interp_prompt(name) == name
        interpreter = Interpreter(FakeLLM(), load_interp_prompt(name))
        assert (interpreter.prompt.version, interpreter.variant) == (name, variant)


@pytest.mark.parametrize("raw", ["qa_interp_v1", "qa_interp_v3", "v4", "QA_INTERP_V4"])
def test_an_unknown_value_refuses_start_up(monkeypatch, raw):
    environment(monkeypatch, raw)
    with pytest.raises(ValueError, match="QA_INTERP_PROMPT must be one of"):
        Settings.from_env()


def test_a_known_value_is_read_from_the_environment(monkeypatch):
    environment(monkeypatch, "qa_interp_v4c")
    assert Settings.from_env().interp_prompt == "qa_interp_v4c"


@pytest.mark.parametrize("name", ["qa_interp_v4", "qa_interp_v5", "qa_interp_v4c"])
def test_the_period_prompts_give_no_date_instruction_for_reporting_or_sentiment(name):
    """ADR-130, decision 3: v2's date rules are gone. `as_of` is named only by the forecast
    section, whose rules need it."""
    text = load_interp_prompt(name).text
    before_forecast, forecast = text.split("The forecast domain", 1)
    assert "as_of" not in before_forecast and "as_of" in forecast
    for phrase in ("Work the dates out", "with the dates you worked out", "Dates in the reading"):
        assert phrase not in before_forecast
    assert '"meaning"' in text and "ignore them" in text
    text.index('"dates" means the period')


def test_v4c_is_v4_with_only_the_period_section_replaced():
    v4, v4c = (load_interp_prompt(n).text for n in ("qa_interp_v4", "qa_interp_v4c"))
    head, tail = "The period, in the reporting", "The reporting domain\n"
    assert v4.split(head)[0] == v4c.split(head)[0]
    assert v4.split(tail)[1] == v4c.split(tail)[1]
    section = v4c.split(head)[1].split(tail)[0]
    assert "do not judge the period" in section and "never put" in section
