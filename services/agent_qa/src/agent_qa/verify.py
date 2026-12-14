"""Run every check on one `VerificationRequest` and assemble the `Verdict` (ADR-087, ADR-089).

Order: the deterministic figures checks first. If any fails, the verdict is `fail` at once and
the interpretation call is not made (a request ends at a figures failure, so the call would be
wasted spend). Otherwise the interpretation call runs. A database or model failure is not a
verdict: it propagates, and the executor reports QA as unavailable.
"""

from __future__ import annotations

import asyncio
import logging

from common import timed_step
from llm import LLMError
from pydantic import ValidationError
from schemas import (
    DATASET_WINDOW_START,
    CheckResult,
    ForecastAnswer,
    ForecastRequest,
    PeriodDecline,
    ReportingAnswer,
    ReportingRequest,
    SentimentAnswer,
    SentimentRequest,
    Verdict,
    VerificationRequest,
)

from . import forecast, reporting, sentiment
from . import period as qa_period
from .config import Settings
from .db import Source
from .interpretation import (
    CHECK_CODE,
    Interpreter,
    ReadingVariant,
    guidance_for,
    reading_forecast,
    reading_reporting,
    reading_reporting_period,
    reading_sentiment,
    reading_sentiment_period,
)

log = logging.getLogger("agent_qa")


def _malformed(what: str) -> Verdict:
    return Verdict(
        verdict="fail",
        checks=[CheckResult(code=what, check_class="figures", passed=False, detail="")],
    )


def reading_for_request(variant: ReadingVariant, domain: str, request, *, as_of) -> str:
    """The model's input for one parsed request, wherever that needs no resolved dates: the
    forecast reading (the same in every variant, ADR-130 decision 4) and the reporting and
    sentiment readings of the `period` and `no_period` variants. Production and the gate's
    harness both call this, so they cannot build different readings.

    A sentiment answer's bucket is the one section 6 gives (monthly for a trend question with no
    period); the figures check has already required the answer to use it. A decline shows the
    parsed bucket."""
    if domain == "forecast":
        return reading_forecast(request, as_of)
    if variant == "dates":
        raise ValueError("the dates variant needs the resolved dates")
    with_period = variant == "period"
    if domain == "reporting":
        return reading_reporting_period(request, with_period=with_period)
    if domain == "sentiment":
        declined = request.unsupported is not None
        bucket = request.bucket if declined else sentiment.expected_bucket(request)
        return reading_sentiment_period(request, bucket, with_period=with_period)
    raise ValueError("unknown domain")


class Verifier:
    def __init__(
        self,
        src: Source,
        settings: Settings,
        manifest: forecast.Manifest,
        sentiment_manifest: sentiment.SentimentManifest,
        interpreter: Interpreter,
    ) -> None:
        self.settings = settings
        self.interpreter = interpreter
        self.reporting = reporting.Checker(src, settings)
        self.forecast = forecast.Checker(src, settings, manifest)
        self.sentiment = sentiment.Checker(src, settings, sentiment_manifest)

    async def verify(self, req: VerificationRequest, *, trace_id: str | None) -> Verdict:
        if req.kind == "answer":
            parsed = self._parse_answer(req)
            if parsed is None:
                return _malformed("answer_malformed")
            async with timed_step("figures_check"):
                checks = await asyncio.to_thread(self._answer_checks, req, parsed)
        else:
            request = self._parse_request(req)
            if request is None:
                return _malformed("parsed_request_malformed")
            if req.period_decline is not None:
                return await self._verify_period_decline(req, request)
            async with timed_step("figures_check"):
                checks = await asyncio.to_thread(self._decline_checks, req, request)
        if any(not c.passed for c in checks):
            return Verdict(verdict="fail", checks=checks)

        advisory = self.settings.interp_mode == "advisory"
        try:
            async with timed_step("interpretation_check"):
                judgement = await self.interpreter.judge(
                    req.domain, req.question, self._reading_of(req), trace_id=trace_id
                )
        except (LLMError, TimeoutError) as exc:
            if not advisory:
                raise
            # Advisory: a check that could not run is reported, not a reason to withhold a
            # verdict the deterministic checks have already given.
            log.warning("advisory interpretation not run", extra={"error": type(exc).__name__})
            return Verdict(
                verdict="pass",
                checks=checks,
                advisories=[
                    CheckResult(
                        code=CHECK_CODE,
                        check_class="interpretation",
                        passed=False,
                        detail="advisory: the check could not run",
                    )
                ],
            )
        if advisory:
            return Verdict(
                verdict="pass",
                checks=checks,
                advisories=[
                    CheckResult(
                        code=CHECK_CODE,
                        check_class="interpretation",
                        passed=judgement.faithful,
                        detail=""
                        if judgement.faithful
                        else "advisory: differs in "
                        + (", ".join(judgement.differs_in) or "unspecified"),
                    )
                ],
            )
        if judgement.faithful:
            return Verdict(
                verdict="pass",
                checks=[
                    *checks,
                    CheckResult(code=CHECK_CODE, check_class="interpretation", passed=True),
                ],
            )
        detail = (
            "differs in: " + ", ".join(judgement.differs_in)
            if judgement.differs_in
            else "reading does not match the question"
        )
        return Verdict(
            verdict="fail",
            checks=[
                *checks,
                CheckResult(
                    code=CHECK_CODE, check_class="interpretation", passed=False, detail=detail
                ),
            ],
            guidance=guidance_for(judgement),
        )

    async def _verify_period_decline(self, req: VerificationRequest, request) -> Verdict:
        """A decline of the question's period (ADR-128, build ruling R1): the figures check
        `period_matches_definition` only. No interpretation call and no model call: the verdict
        is the deterministic check's."""
        try:
            decline = PeriodDecline.model_validate(req.period_decline)
        except ValidationError:
            return _malformed("period_decline_malformed")
        if req.domain == "forecast":
            return _malformed("period_decline_not_for_this_domain")
        checker = self.reporting if req.domain == "reporting" else self.sentiment
        async with timed_step("figures_check"):
            checks = await asyncio.to_thread(
                checker.check_period_decline, request, req.error_code, req.text, decline
            )
        return Verdict(
            verdict="fail" if any(not c.passed for c in checks) else "pass", checks=checks
        )

    # ------------------------------------------------------------------ parsing the input

    def _parse_answer(self, req: VerificationRequest):
        model = {
            "reporting": ReportingAnswer,
            "forecast": ForecastAnswer,
            "sentiment": SentimentAnswer,
        }[req.domain]
        try:
            return model.model_validate(req.answer)
        except ValidationError:
            return None

    def _parse_request(self, req: VerificationRequest):
        model = {
            "reporting": ReportingRequest,
            "forecast": ForecastRequest,
            "sentiment": SentimentRequest,
        }[req.domain]
        try:
            return model.model_validate(req.parsed_request or {})
        except ValidationError:
            return None

    # ------------------------------------------------------------------ the checks

    def _answer_checks(self, req: VerificationRequest, parsed) -> list[CheckResult]:
        if req.domain == "reporting":
            return self.reporting.check_answer(parsed, req.text)
        if req.domain == "sentiment":
            return self.sentiment.check_answer(parsed, req.text)
        return self.forecast.check_answer(parsed, req.text)

    def _decline_checks(self, req: VerificationRequest, request) -> list[CheckResult]:
        if req.domain == "reporting":
            return self.reporting.check_decline(request, req.error_code, req.text)
        if req.error_code != "not_supported":
            return [
                CheckResult(
                    code="decline_matches_reason",
                    check_class="figures",
                    passed=False,
                    detail="not a decline code QA knows",
                )
            ]
        if req.domain == "sentiment":
            return self.sentiment.check_decline(request, req.text)
        return self.forecast.check_decline(request, req.text)

    def _reading_of(self, req: VerificationRequest) -> str:
        as_of = self.settings.as_of
        variant = self.interpreter.variant
        if variant != "dates":  # ADR-130: no dates to resolve, for an answer or a decline
            request = (
                self._parse_answer(req).request
                if req.kind == "answer"
                else self._parse_request(req)
            )
            return reading_for_request(variant, req.domain, request, as_of=as_of)
        if req.kind == "answer":
            parsed = self._parse_answer(req)
            if req.domain == "forecast":  # a forecast answer has no period fields (ADR-072)
                return reading_forecast(parsed.request, as_of)
            asked = (parsed.requested_start, parsed.requested_end) if parsed.range_trimmed else None
            if req.domain == "reporting":
                return reading_reporting(
                    parsed.request,
                    parsed.start,
                    parsed.end,
                    parsed.range_assumed,
                    as_of,
                    trimmed_from=asked,
                )
            if req.domain == "sentiment":
                return reading_sentiment(
                    parsed.request,
                    parsed.start,
                    parsed.end,
                    parsed.summary.bucket,
                    parsed.range_assumed,
                    as_of,
                    trimmed_from=asked,
                )
            raise ValueError("unknown domain")
        # A decline of the request's own rules (not of the period): the dates, when the period
        # resolves to some, are QA's own; none when the question named no period.
        request = self._parse_request(req)
        if req.domain == "forecast":
            return reading_forecast(request, as_of)
        want = qa_period.expected(
            request.period,
            as_of=as_of,
            window_start=DATASET_WINDOW_START,
            domain=req.domain,
            want_trend=getattr(request, "want_trend", False),
        )
        named = request.period.kind != "none" and isinstance(want, qa_period.Expected)
        start, end = (want.start, want.end) if named else (None, None)
        if req.domain == "sentiment":
            return reading_sentiment(request, start, end, request.bucket, False, as_of)
        return reading_reporting(request, start, end, False, as_of)
