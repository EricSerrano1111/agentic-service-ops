"""The interpretation check (ADR-087, ADR-089): does the specialist's reading of the question
match the question? The one language-model call in QA.

Containment (the question is untrusted text): the call has no tools and its output is
schema-constrained to a boolean, a list drawn from a closed set of field names and one short
note, so at worst an injected question can flip this check's verdict. It cannot make QA run a
query, skip a deterministic check or change a figure, and the deterministic checks run whatever
this returns. The note is cleaned and capped before it leaves QA (the orchestrator treats it as
untrusted again).

The same `reading_*` functions build the model's input in production and in the gate
(`evals/qa_interp/`), so what the gate measures is what ships.

What the reading says about the period follows from the prompt (ADR-130): the `dates` variant
(`qa_interp_v2`) gives the resolved dates, the `period` variant gives the parsed period expression
and no date, and the `no_period` variant (the fallback) says nothing about the period. The prompt
and the variant are chosen by one name, so they cannot disagree.
"""

from __future__ import annotations

import datetime as dt
import json
import logging
import re
from typing import Any, Literal, Protocol

from llm import LLMResult
from llm.prompts import Prompt, load_prompt
from pydantic import BaseModel, ConfigDict, Field, StrictBool
from schemas import (
    MAX_GUIDANCE_CHARS,
    ForecastRequest,
    PeriodExpression,
    ReportingRequest,
    SentimentRequest,
)

log = logging.getLogger("agent_qa")

#: The default prompt, when `QA_INTERP_PROMPT` is unset. v1 and v2 both failed their gate; v2 is
#: the one shipped, in advisory mode, because it caught more wrong readings (39 of 42 against 37
#: in the first run; ADR-089, L-74). It stays the default until ADR-130's gate decides.
PROMPT_NAME = "qa_interp_v2"

ReadingVariant = Literal["dates", "period", "no_period"]
#: The prompts `QA_INTERP_PROMPT` may name, and the reading each one is given (ADR-130).
READING_VARIANTS: dict[str, ReadingVariant] = {
    "qa_interp_v2": "dates",
    "qa_interp_v4": "period",
    "qa_interp_v5": "period",  # rejected after development (ADR-130 amendment); unused
    "qa_interp_v4c": "no_period",
}
#: Added to the period of a question that named none (ADR-130, decision 1).
NONE_PERIOD_SOURCE = "none named in the question; the system uses its default"
CHECK_CODE = "interpretation_matches_question"

DiffField = Literal[
    "metric",
    "breakdown",
    "dates",
    "technician",
    "region",
    "account",
    "slice",
    "horizon",
    "history",
    "unsupported",
]


class Judgement(BaseModel):
    """The model's whole output. Key order is the prompt template's (L-51).

    `meaning` (prompt v2 on) is the model's own short statement of what the question asks, written
    before the verdict so the comparison is made against something worked out. It is derived from
    the question, so it never leaves this process: it is not logged and not in the verdict."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    meaning: str = Field(default="", max_length=300)
    faithful: StrictBool
    differs_in: list[DiffField] = Field(default_factory=list, max_length=10)
    note: str = Field(default="", max_length=MAX_GUIDANCE_CHARS)


class InterpretationLLM(Protocol):
    async def generate(self, prompt: str, *, model=None, response_model=None, trace_id): ...


def load_interp_prompt(name: str = PROMPT_NAME) -> Prompt:
    return load_prompt("agent_qa", name, __file__)


def _trim_note(trimmed_from: tuple[dt.date, dt.date] | None) -> str:
    """Appended to `source` when the range was cut to the data (ADR-128, build ruling R8)."""
    if trimmed_from is None:
        return ""
    return (
        f"; trimmed to the data, the question asked for {trimmed_from[0].isoformat()} "
        f"to {trimmed_from[1].isoformat()}"
    )


def reading_reporting(
    request: ReportingRequest,
    start: dt.date | None,
    end: dt.date | None,
    assumed: bool,
    as_of: dt.date,
    trimmed_from: tuple[dt.date, dt.date] | None = None,
) -> str:
    """The reporting reading the model judges: the parsed request and the dates it ended up
    with. `start`/`end` are None for a decline that never resolved a range. The dates are the
    resolved ones (ADR-128); a trim is stated in the existing `source` string, so an untrimmed
    reading is byte for byte what it was before (build ruling R8)."""
    if start is None:
        date_range: Any = None
    elif assumed:
        date_range = {
            "start": start.isoformat(),
            "end": end.isoformat(),
            "source": "none named in the question; the last full calendar month before as_of",
        }
    else:
        date_range = {
            "start": start.isoformat(),
            "end": end.isoformat(),
            "source": "named" + _trim_note(trimmed_from),
        }
    reading = {
        "metric": request.metric,
        "breakdown": request.group_by,
        "technician_name": request.technician_name,
        "region": request.region,
        "account_name": request.account_name,
        "date_range": date_range,
        "as_of": as_of.isoformat(),
    }
    return json.dumps(reading, indent=1)


def reading_forecast(request: ForecastRequest, as_of: dt.date) -> str:
    period: Any = None
    if request.period_start is not None:
        period = {"start": request.period_start.isoformat(), "end": request.period_end.isoformat()}
    reading = {
        "slice": request.slice,
        "horizon_weeks": request.horizon_weeks,
        "period": period,
        "none_named": request.horizon_weeks is None and request.period_start is None,
        "show_recent_history": request.want_history,
        "unsupported": request.unsupported,
        "as_of": as_of.isoformat(),
    }
    return json.dumps(reading, indent=1)


def reading_sentiment(
    request: SentimentRequest,
    start: dt.date | None,
    end: dt.date | None,
    bucket: str,
    assumed: bool,
    as_of: dt.date,
    trimmed_from: tuple[dt.date, dt.date] | None = None,
) -> str:
    """The sentiment reading the model judges (advisory, L-74): the route, the parsed request
    and the range it ended up with. No figure, no answer text and no comment ever goes in."""
    if start is None:
        date_range: Any = None
    else:
        date_range = {
            "start": start.isoformat(),
            "end": end.isoformat(),
            "source": (
                "none named in the question; the system's default for this kind of question"
                if assumed
                else "named" + _trim_note(trimmed_from)
            ),
        }
    reading = {
        "route": "sentiment",
        "region": request.region,
        "date_range": date_range,
        "bucket": bucket,
        "wants_trend": request.want_trend,
        "wants_example_comments": request.want_examples,
        "example_comment_label": request.example_label,
        "unsupported_breakdown": request.unsupported,
        "as_of": as_of.isoformat(),
    }
    return json.dumps(reading, indent=1)


def _period_of(period: PeriodExpression) -> dict[str, Any]:
    """The parsed period expression as given, its null fields kept (`year: null` is what a
    yearless month reads as). It holds no date the question did not spell out."""
    out = period.model_dump(mode="json")
    if period.kind == "none":
        out["source"] = NONE_PERIOD_SOURCE
    return out


def reading_reporting_period(request: ReportingRequest, *, with_period: bool = True) -> str:
    """The reporting reading of ADR-130: the parsed request, with the period expression in place
    of dates, or with no period at all (the fallback). No date, no `as_of`, no trim note. An
    answer and a decline read the same way."""
    reading: dict[str, Any] = {
        "metric": request.metric,
        "breakdown": request.group_by,
        "technician_name": request.technician_name,
        "region": request.region,
        "account_name": request.account_name,
    }
    if with_period:
        reading["period"] = _period_of(request.period)
    return json.dumps(reading, indent=1)


def reading_sentiment_period(
    request: SentimentRequest, bucket: str, *, with_period: bool = True
) -> str:
    """The sentiment reading of ADR-130. `bucket` is the one the answer used, or the parsed one
    for a decline."""
    reading: dict[str, Any] = {"route": "sentiment", "region": request.region}
    if with_period:
        reading["period"] = _period_of(request.period)
    reading |= {
        "bucket": bucket,
        "wants_trend": request.want_trend,
        "wants_example_comments": request.want_examples,
        "example_comment_label": request.example_label,
        "unsupported_breakdown": request.unsupported,
    }
    return json.dumps(reading, indent=1)


def reading_variant(prompt_name: str) -> ReadingVariant:
    """The reading `prompt_name` is given; an unknown name is refused, never guessed."""
    try:
        return READING_VARIANTS[prompt_name]
    except KeyError:
        raise ValueError(f"no reading is defined for the prompt {prompt_name!r}") from None


_CONTROL = re.compile(r"[\x00-\x1f\x7f]+")


def clean_note(note: str) -> str:
    """A reviewer note safe to hand on: one line, no control characters, capped."""
    return " ".join(_CONTROL.sub(" ", note).split())[:MAX_GUIDANCE_CHARS]


GENERIC_GUIDANCE = "Re-read the question: the previous reading did not match what it asks for."


class Interpreter:
    def __init__(self, llm: InterpretationLLM, prompt: Prompt | None = None) -> None:
        self.llm = llm
        self.prompt = prompt or load_interp_prompt()
        self.variant = reading_variant(self.prompt.version)

    def render(self, domain: str, question: str, reading: str) -> str:
        return self.prompt.render(domain=domain, question=question, reading=reading)

    async def judge(
        self, domain: str, question: str, reading: str, *, trace_id: str | None
    ) -> Judgement:
        result: LLMResult = await self.llm.generate(
            self.render(domain, question, reading),
            response_model=Judgement,
            trace_id=trace_id,
        )
        judgement: Judgement = result.parsed
        log.info(
            "interpretation judged",
            extra={
                "domain": domain,
                "faithful": judgement.faithful,
                "differs_in": list(judgement.differs_in),
                "prompt_version": self.prompt.version,
                "prompt_sha": self.prompt.sha,
                "model": result.model,
            },
        )
        return judgement


def guidance_for(judgement: Judgement) -> str:
    note = clean_note(judgement.note)
    if note:
        return note
    if judgement.differs_in:
        return f"The previous reading was wrong in: {', '.join(judgement.differs_in)}."[
            :MAX_GUIDANCE_CHARS
        ]
    return GENERIC_GUIDANCE


__all__ = [
    "CHECK_CODE",
    "NONE_PERIOD_SOURCE",
    "PROMPT_NAME",
    "READING_VARIANTS",
    "Interpreter",
    "Judgement",
    "clean_note",
    "guidance_for",
    "load_interp_prompt",
    "reading_forecast",
    "reading_reporting",
    "reading_reporting_period",
    "reading_sentiment",
    "reading_sentiment_period",
    "reading_variant",
]
