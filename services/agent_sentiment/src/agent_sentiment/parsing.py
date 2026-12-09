"""Question parsing (ADR-046, ADR-068) and period resolution (ADR-050, ADR-068, ADR-128).

One LLM call maps the question to a `SentimentRequest` whose period is a typed expression,
never a date. Code, not the model, turns it into dates by data dictionary section 6
(`periods.resolve_period`): when the question names none, a trend question gets the six calendar
months ending at the as-of date's month, in monthly buckets, and any other question ADR-050's
previous calendar month; a range is trimmed to the data; a backwards or out-of-range period is
declined. Figures stay deterministic; only this step uses a model, and it sees the question
only, never a customer comment.
"""

from __future__ import annotations

import datetime as dt
import logging
from dataclasses import dataclass
from typing import Protocol

from llm import LLMResult
from llm.prompts import Prompt, load_prompt
from periods import Resolution, resolve_period
from schemas import DATASET_WINDOW_START, PeriodDecline, SentimentRequest

log = logging.getLogger("agent_sentiment")

#: parse_v1 returned dates; parse_v2 returns a typed `period` expression and carries no as-of date
#: or data window (ADR-128).
PROMPT_NAME = "parse_v2"


class ParsingLLM(Protocol):
    async def generate(self, prompt: str, *, model=None, response_model=None, trace_id): ...


def load_parse_prompt(name: str = PROMPT_NAME) -> Prompt:
    return load_prompt("agent_sentiment", name, __file__)


@dataclass(frozen=True)
class Resolved:
    """The parse and what code made of its period: dates, flags and bucket, or a decline."""

    request: SentimentRequest  # as parsed
    resolution: Resolution | None
    decline: PeriodDecline | None
    bucket: str

    @property
    def start(self) -> dt.date:
        return self.resolution.start

    @property
    def end(self) -> dt.date:
        return self.resolution.end

    @property
    def assumed(self) -> bool:
        return self.resolution.range_assumed


def resolve(request: SentimentRequest, as_of: dt.date) -> Resolved:
    out = resolve_period(
        request.period,
        window_start=DATASET_WINDOW_START,
        as_of=as_of,
        domain="sentiment",
        want_trend=request.want_trend,
    )
    if isinstance(out, PeriodDecline):
        return Resolved(request, None, out, request.bucket)
    # A trend question that named no period gets monthly buckets whatever bucket was asked
    # (ADR-068); a named period keeps the requested bucket.
    bucket = "month" if request.period.kind == "none" and request.want_trend else request.bucket
    return Resolved(request, out, None, bucket)


class Parser:
    def __init__(self, llm: ParsingLLM, as_of: dt.date, prompt: Prompt | None = None) -> None:
        self.llm = llm
        self.as_of = as_of
        self.prompt = prompt or load_parse_prompt()

    def render(self, question: str) -> str:
        return self.prompt.render(question=question)

    async def parse_request(self, question: str, *, trace_id: str | None) -> SentimentRequest:
        """The model's reading of the question, before any default is applied."""
        result: LLMResult = await self.llm.generate(
            self.render(question), response_model=SentimentRequest, trace_id=trace_id
        )
        log.info(
            "question parsed",
            extra={
                **result.parsed.model_dump(mode="json", exclude={"period"}),
                "period_kind": result.parsed.period.kind,
                "prompt_version": self.prompt.version,
                "prompt_sha": self.prompt.sha,
                "model": result.model,
            },
        )
        return result.parsed

    async def parse(self, question: str, *, trace_id: str | None) -> Resolved:
        return resolve(await self.parse_request(question, trace_id=trace_id), self.as_of)
