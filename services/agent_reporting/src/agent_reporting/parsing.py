"""Question parsing (ADR-046) and period resolution (ADR-050, ADR-128).

One LLM call maps the question to a `ReportingRequest`: the metric, an optional
breakdown, a technician, an account or a region named in the question, and the period as a
typed expression, never a date. Code, not the model, then turns the period into dates by data
dictionary section 6 (`periods.resolve_period`): the default for a period-less question is the
calendar month before the as-of date's month, a range is trimmed to the data, and a backwards
or out-of-range period is declined. Figures stay deterministic; only this step uses a model.
"""

from __future__ import annotations

import datetime as dt
import logging
from dataclasses import dataclass
from typing import Protocol

from llm import LLMResult
from llm.prompts import Prompt, load_prompt
from periods import Resolution, resolve_period
from schemas import DATASET_WINDOW_START, PeriodDecline, ReportingRequest

log = logging.getLogger("agent_reporting")

#: parse_v1 to parse_v4 stay in prompts/ for the record. v2 added metric and group_by; v3 adds
#: incident-count breakdowns, a technician name and repeat-visit drivers (ADR-073); v4 adds a
#: region and an account name (ADR-086), after passing the pre-registered gate; v5 returns a
#: typed `period` expression, never dates, and carries no as-of date or data window (ADR-128).
PROMPT_NAME = "parse_v5"


class ParsingLLM(Protocol):
    async def generate(self, prompt: str, *, model=None, response_model=None, trace_id): ...


def load_parse_prompt() -> Prompt:
    return load_prompt("agent_reporting", PROMPT_NAME, __file__)


@dataclass(frozen=True)
class Resolved:
    """The parse and what code made of its period: dates and flags, or a decline."""

    request: ReportingRequest  # as parsed
    resolution: Resolution | None
    decline: PeriodDecline | None

    @property
    def start(self) -> dt.date:
        return self.resolution.start

    @property
    def end(self) -> dt.date:
        return self.resolution.end

    @property
    def assumed(self) -> bool:
        return self.resolution.range_assumed


def resolve(request: ReportingRequest, as_of: dt.date) -> Resolved:
    """Resolve the request's period for the effective window (data window start to `as_of`)."""
    out = resolve_period(
        request.period,
        window_start=DATASET_WINDOW_START,
        as_of=as_of,
        domain="reporting",
        want_trend=False,
    )
    if isinstance(out, PeriodDecline):
        return Resolved(request, None, out)
    return Resolved(request, out, None)


class Parser:
    def __init__(self, llm: ParsingLLM, as_of: dt.date, prompt: Prompt | None = None) -> None:
        self.llm = llm
        self.as_of = as_of
        self.prompt = prompt or load_parse_prompt()

    async def parse(self, question: str, *, trace_id: str | None) -> Resolved:
        result: LLMResult = await self.llm.generate(
            self.prompt.render(question=question),
            response_model=ReportingRequest,
            trace_id=trace_id,
        )
        resolved = resolve(result.parsed, self.as_of)
        log.info(
            "question parsed",
            extra={
                "metric": result.parsed.metric,
                "group_by": result.parsed.group_by,
                "technician_named": result.parsed.technician_name is not None,
                "account_named": result.parsed.account_name is not None,
                "region": result.parsed.region,
                "period_kind": result.parsed.period.kind,
                "period_declined": resolved.decline.reason if resolved.decline else None,
                "start": _iso(resolved.resolution.start if resolved.resolution else None),
                "end": _iso(resolved.resolution.end if resolved.resolution else None),
                "range_assumed": resolved.resolution.range_assumed if resolved.resolution else None,
                "range_trimmed": resolved.resolution.range_trimmed if resolved.resolution else None,
                "as_of": self.as_of.isoformat(),
                "prompt_version": self.prompt.version,
                "prompt_sha": self.prompt.sha,
                "model": result.model,
            },
        )
        return resolved


def _iso(d: dt.date | None) -> str | None:
    return None if d is None else d.isoformat()
