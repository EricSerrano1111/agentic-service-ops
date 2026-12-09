"""QA's own reading of data dictionary section 6, "Resolving the question's period" (ADR-128).

Written from that section alone. It imports the period expression's *schema* and nothing that
resolves it: a test fails if `agent_qa` imports the agents' resolver package or lists it as a
dependency, so QA and the agents agree because they follow the same written rules, not because
they share code.

`expected()` gives the dates the rules produce for a parsed `period`, or the decline. The checks
in `reporting.py` and `sentiment.py` require the agent's values to equal them (rule 8), and QA
recomputes its figures for QA's dates, not the agent's.
"""

from __future__ import annotations

import calendar
import datetime as dt
import re
from dataclasses import dataclass

from schemas import PeriodDecline, PeriodExpression, PeriodPoint

TREND_MONTHS = 6

#: The figures check this module adds (rule 8).
CHECK_CODE = "period_matches_definition"

#: What the answer says when a range is trimmed (rule 7); the dates are ISO dates.
TRIM_OPENING = "The data covers "


def trim_sentence(e_start: dt.date, e_end: dt.date, start: dt.date, end: dt.date) -> str:
    return (
        f"{TRIM_OPENING}{e_start.isoformat()} to {e_end.isoformat()}, so this answer covers "
        f"{start.isoformat()} to {end.isoformat()}."
    )


@dataclass(frozen=True)
class Expected:
    requested_start: dt.date
    requested_end: dt.date
    start: dt.date
    end: dt.date
    trimmed: bool
    assumed: bool


# --------------------------------------------------------------------------- calendar helpers


def _ym(d: dt.date) -> tuple[int, int]:
    return d.year, d.month


def _add_months(year: int, month: int, delta: int) -> tuple[int, int]:
    total = year * 12 + (month - 1) + delta
    return total // 12, total % 12 + 1


def _month_first(year: int, month: int) -> dt.date:
    return dt.date(year, month, 1)


def _month_last(year: int, month: int) -> dt.date:
    return dt.date(year, month, calendar.monthrange(year, month)[1])


def _quarter_of(month: int) -> int:
    return (month - 1) // 3 + 1


def _span_containing(unit: str, day: dt.date) -> tuple[dt.date, dt.date]:
    """The first and last day of the week, month, quarter or year that holds `day`."""
    if unit == "week":  # ISO: Monday to Sunday
        monday = day - dt.timedelta(days=day.isoweekday() - 1)
        return monday, monday + dt.timedelta(days=6)
    if unit == "month":
        return _month_first(*_ym(day)), _month_last(*_ym(day))
    if unit == "quarter":
        q = _quarter_of(day.month)
        return _month_first(day.year, 3 * q - 2), _month_last(day.year, 3 * q)
    return dt.date(day.year, 1, 1), dt.date(day.year, 12, 31)


def _span_offset(unit: str, anchor: dt.date, offset: int) -> tuple[dt.date, dt.date]:
    """The span `offset` units after (negative: before) the one holding `anchor`."""
    if unit == "week":
        return _span_containing("week", anchor + dt.timedelta(weeks=offset))
    if unit == "year":
        y = anchor.year + offset
        return dt.date(y, 1, 1), dt.date(y, 12, 31)
    months = 3 if unit == "quarter" else 1
    first_year, first_month = _add_months(anchor.year, anchor.month, offset * months)
    return _span_containing(unit, _month_first(first_year, first_month))


def _latest_start(unit: str, number: int, limit: dt.date) -> dt.date:
    """The first day of the latest month (or quarter) numbered `number` that starts on or before
    `limit`."""
    month = number if unit == "month" else 3 * number - 2
    here = _month_first(limit.year, month)
    return here if here <= limit else _month_first(limit.year - 1, month)


def _point_start(point: PeriodPoint, limit: dt.date) -> dt.date:
    if point.granularity == "day":
        return dt.date(point.year, point.month, point.day)
    if point.granularity == "year":
        return dt.date(point.year, 1, 1)
    number = point.month if point.granularity == "month" else point.quarter
    if point.year is None:
        return _latest_start(point.granularity, number, limit)
    month = number if point.granularity == "month" else 3 * number - 2
    return _month_first(point.year, month)


def _point_end(point: PeriodPoint, start: dt.date) -> dt.date:
    if point.granularity == "day":
        return start
    return _span_containing(point.granularity, start)[1]


# --------------------------------------------------------------------------- the rules


def _requested(expr: PeriodExpression, e_start: dt.date, a: dt.date) -> tuple[dt.date, dt.date]:
    kind = expr.kind
    if kind == "all_time":
        return e_start, a
    if kind == "previous":
        return _span_offset(expr.unit, a, -1)
    if kind == "current":
        return _span_containing(expr.unit, a)[0], a
    if kind == "next":
        return _span_offset(expr.unit, a, 1)[0], _span_offset(expr.unit, a, expr.n)[1]
    if kind == "past":
        if expr.unit == "day":
            return a - dt.timedelta(days=expr.n - 1), a
        return _span_offset(expr.unit, a, 1 - expr.n)[0], a
    if kind == "named":
        if expr.unit == "year":
            first = dt.date(expr.year, 1, 1)
        else:
            number = expr.month if expr.unit == "month" else expr.quarter
            if expr.year is None:
                first = _latest_start(expr.unit, number, a)
            else:
                first = _month_first(expr.year, number if expr.unit == "month" else 3 * number - 2)
        return first, _span_containing(expr.unit, first)[1]
    # range: an open end is A and an open start is E's start. The end point is read first; a
    # start point with no year is the latest occurrence starting on or before the end point's
    # first day (or on or before A when the end is open).
    if expr.end is None:
        end, limit = a, a
    else:
        end_first = _point_start(expr.end, a)
        end, limit = _point_end(expr.end, end_first), end_first
    start = e_start if expr.start is None else _point_start(expr.start, limit)
    return start, end


def expected(
    expr: PeriodExpression,
    *,
    as_of: dt.date,
    window_start: dt.date,
    domain: str,
    want_trend: bool,
) -> Expected | PeriodDecline:
    """The dates and flags section 6 gives for `expr`, or its decline."""
    if expr.kind == "none":
        if domain == "sentiment" and want_trend:
            y, m = _add_months(as_of.year, as_of.month, -(TREND_MONTHS - 1))
            first, last = _month_first(y, m), as_of
        else:
            first, last = _span_offset("month", as_of, -1)
        return Expected(first, last, first, last, trimmed=False, assumed=True)
    if expr.kind == "unrecognised":
        return PeriodDecline(reason="period_not_supported")
    req_start, req_end = _requested(expr, window_start, as_of)
    if req_end < req_start:
        return PeriodDecline(
            reason="range_backwards", requested_start=req_start, requested_end=req_end
        )
    if req_start > as_of or req_end < window_start:
        return PeriodDecline(
            reason="range_outside_data", requested_start=req_start, requested_end=req_end
        )
    start = max(req_start, window_start)
    end = min(req_end, as_of)
    return Expected(
        req_start,
        req_end,
        start,
        end,
        trimmed=(start != req_start or end != req_end),
        assumed=False,
    )


# --------------------------------------------------------------------------- the check (rule 8)

#: Matches the trim sentence's opening wherever it appears in a text (an untrimmed answer must
#: not state it). Anchored on the ISO date so a quoted comment is not mistaken for it.
_TRIM_OPENING = re.compile(r"The data covers \d{4}-\d{2}-\d{2} to ")
_DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")


def answer_problems(
    expr: PeriodExpression,
    *,
    domain: str,
    want_trend: bool,
    as_of: dt.date,
    window_start: dt.date,
    start: dt.date,
    end: dt.date,
    assumed: bool,
    trimmed: bool,
    requested_start: dt.date | None,
    requested_end: dt.date | None,
    text: str,
) -> list[str]:
    """Fixed phrases, each naming a field and never a value, for every way an answer's period
    differs from what section 6 gives (rule 8). Empty when it matches."""
    want = expected(
        expr, as_of=as_of, window_start=window_start, domain=domain, want_trend=want_trend
    )
    if isinstance(want, PeriodDecline):
        return ["answered_a_period_that_should_be_declined"]
    problems = []
    if (start, end) != (want.start, want.end):
        problems.append("resolved_dates_differ")
    if assumed != want.assumed:
        problems.append("range_assumed_flag")
    if trimmed != want.trimmed:
        problems.append("range_trimmed_flag")
    if want.trimmed:
        if (requested_start, requested_end) != (want.requested_start, want.requested_end):
            problems.append("requested_dates_differ")
        if trim_sentence(window_start, as_of, want.start, want.end) not in text:
            problems.append("trim_sentence_missing")
    else:
        if requested_start is not None or requested_end is not None:
            problems.append("requested_dates_given_without_a_trim")
        if _TRIM_OPENING.search(text):
            problems.append("trim_sentence_stated_without_a_trim")
    return problems


def decline_problems(
    expr: PeriodExpression,
    decline: PeriodDecline,
    *,
    domain: str,
    want_trend: bool,
    as_of: dt.date,
    window_start: dt.date,
    text: str,
) -> list[str]:
    """As `answer_problems`, for a decline of the period: the reason and the requested dates equal
    QA's own, and the text's dates are the requested dates and the effective window only."""
    want = expected(
        expr, as_of=as_of, window_start=window_start, domain=domain, want_trend=want_trend
    )
    if not isinstance(want, PeriodDecline):
        return ["declined_a_period_that_can_be_answered"]
    problems = []
    if decline.reason != want.reason:
        problems.append("decline_reason_differs")
    if decline.requested_start != want.requested_start:
        problems.append("requested_start_differs")
    if decline.requested_end != want.requested_end:
        problems.append("requested_end_differs")
    sanctioned = {d for d in (want.requested_start, want.requested_end) if d is not None}
    if want.reason == "range_outside_data":
        sanctioned |= {window_start, as_of}
    stated = set(_DATE.findall(text))
    if not stated <= {d.isoformat() for d in sanctioned}:
        problems.append("text_states_another_date")
    if want.reason != "period_not_supported" and not all(
        d.isoformat() in text for d in (want.requested_start, want.requested_end)
    ):
        problems.append("text_lacks_the_requested_dates")
    if want.reason == "range_outside_data" and not all(
        d.isoformat() in text for d in (window_start, as_of)
    ):
        problems.append("text_lacks_the_effective_window")
    if re.search(r"\d", _DATE.sub(" ", text)):
        problems.append("text_carries_a_number")
    return problems
