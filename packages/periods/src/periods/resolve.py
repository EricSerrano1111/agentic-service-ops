"""Turn a period expression into dates, by data dictionary section 6, "Resolving the question's
period" (ADR-128). A pure function: no database, no network, no clock.

The reporting and sentiment agents use it. QA implements the same section in its own module
(`agent_qa/period.py`) and a test fails if QA imports this package, so the two agree because they
follow the same written rules, not because they share code.

Rules implemented here: 2 (units), 4 (expression to requested dates), 5 (backwards, outside the
data, trim) and 6 (an unrecognised period), plus build ruling R2 for a range point with a month or
quarter and no year. The effective window E runs from the data window's start to the as-of date.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

from schemas import (
    PeriodAllTime,
    PeriodCurrent,
    PeriodDecline,
    PeriodExpression,
    PeriodNamed,
    PeriodNext,
    PeriodNone,
    PeriodPast,
    PeriodPoint,
    PeriodPrevious,
    PeriodRange,
    PeriodUnrecognised,
)

#: The sentiment trend default: six calendar months ending with the as-of month (rule 4, none).
TREND_DEFAULT_MONTHS = 6


@dataclass(frozen=True)
class Resolution:
    """A period that can be answered: what the question asked for, and the range queried."""

    requested_start: dt.date
    requested_end: dt.date
    start: dt.date
    end: dt.date
    range_trimmed: bool
    range_assumed: bool


# --------------------------------------------------------------------------- units (rule 2)


def _month_index(d: dt.date) -> int:
    return d.year * 12 + d.month - 1


def _month_start(index: int) -> dt.date:
    return dt.date(index // 12, index % 12 + 1, 1)


def _month_end(index: int) -> dt.date:
    return _month_start(index + 1) - dt.timedelta(days=1)


def _bounds(unit: str, d: dt.date) -> tuple[dt.date, dt.date]:
    """First and last day of the week, month, quarter or year containing `d`."""
    if unit == "week":
        first = d - dt.timedelta(days=d.weekday())
        return first, first + dt.timedelta(days=6)
    if unit == "month":
        i = _month_index(d)
        return _month_start(i), _month_end(i)
    if unit == "quarter":
        i = _month_index(d) // 3 * 3
        return _month_start(i), _month_end(i + 2)
    return dt.date(d.year, 1, 1), dt.date(d.year, 12, 31)


def _shift(unit: str, d: dt.date, n: int) -> dt.date:
    """A date inside the unit `n` units after (or before, when negative) the one containing `d`."""
    if unit == "week":
        return d + dt.timedelta(weeks=n)
    if unit == "month":
        return _month_start(_month_index(d) + n)
    if unit == "quarter":
        return _month_start(_month_index(d) + 3 * n)
    return dt.date(d.year + n, 1, 1)


def _previous_month(as_of: dt.date) -> tuple[dt.date, dt.date]:
    i = _month_index(as_of) - 1
    return _month_start(i), _month_end(i)


# --------------------------------------------------------------------------- named units and points


def _unit_start(unit: str, year: int, number: int | None) -> dt.date:
    """First day of month `number` (unit month), quarter `number` (quarter) or `year`."""
    if unit == "month":
        return dt.date(year, number, 1)
    if unit == "quarter":
        return dt.date(year, 3 * number - 2, 1)
    return dt.date(year, 1, 1)


def _most_recent(unit: str, number: int, on_or_before: dt.date) -> dt.date:
    """First day of the most recent occurrence of that month or quarter whose first day is on or
    before `on_or_before` (rule 4, named with no year; build ruling R2 for range points)."""
    candidate = _unit_start(unit, on_or_before.year, number)
    if candidate > on_or_before:
        candidate = _unit_start(unit, on_or_before.year - 1, number)
    return candidate


def _unit_end(unit: str, first: dt.date) -> dt.date:
    """Last day of the unit that starts on `first` (a day is its own last day)."""
    return first if unit == "day" else _bounds(unit, first)[1]


def _point_first_day(point: PeriodPoint, on_or_before: dt.date) -> dt.date:
    """The first day of the point's unit. A month or quarter with no year is its most recent
    occurrence that starts on or before `on_or_before`."""
    g = point.granularity
    if g == "day":
        return dt.date(point.year, point.month, point.day)
    number = point.month if g == "month" else point.quarter
    if g == "year":
        return dt.date(point.year, 1, 1)
    if point.year is not None:
        return _unit_start(g, point.year, number)
    return _most_recent(g, number, on_or_before)


def _range(expr: PeriodRange, window_start: dt.date, as_of: dt.date) -> tuple[dt.date, dt.date]:
    """Requested dates of a range. An open end is A, an open start is E's start. A yearless end
    point is resolved first, by the `named` rule; a yearless start point then takes the most
    recent occurrence on or before the end point's first day (build ruling R2); with an open end
    the reference is A."""
    if expr.end is None:
        end = as_of
        reference = as_of
    else:
        first = _point_first_day(expr.end, as_of)
        end = _unit_end(expr.end.granularity, first)
        reference = first
    if expr.start is None:
        start = window_start
    else:
        first = _point_first_day(expr.start, reference)
        start = first
    return start, end


# --------------------------------------------------------------------------- the whole rule


def _requested(
    expr: PeriodExpression,
    window_start: dt.date,
    as_of: dt.date,
) -> tuple[dt.date, dt.date]:
    """Requested dates before any check (rule 4), for every kind that names dates."""
    if isinstance(expr, PeriodAllTime):
        return window_start, as_of
    if isinstance(expr, PeriodPrevious):
        return _bounds(expr.unit, _shift(expr.unit, as_of, -1))
    if isinstance(expr, PeriodCurrent):
        return _bounds(expr.unit, as_of)[0], as_of
    if isinstance(expr, PeriodNext):
        first = _bounds(expr.unit, _shift(expr.unit, as_of, 1))[0]
        return first, _bounds(expr.unit, _shift(expr.unit, as_of, expr.n))[1]
    if isinstance(expr, PeriodPast):
        if expr.unit == "day":
            return as_of - dt.timedelta(days=expr.n - 1), as_of
        return _bounds(expr.unit, _shift(expr.unit, as_of, -(expr.n - 1)))[0], as_of
    if isinstance(expr, PeriodNamed):
        if expr.unit == "year":
            first = dt.date(expr.year, 1, 1)
        else:
            number = expr.month if expr.unit == "month" else expr.quarter
            if expr.year is not None:
                first = _unit_start(expr.unit, expr.year, number)
            else:
                first = _most_recent(expr.unit, number, as_of)
        return first, _unit_end(expr.unit, first)
    if isinstance(expr, PeriodRange):
        return _range(expr, window_start, as_of)
    raise TypeError(f"no dates for a {type(expr).__name__}")  # none and unrecognised are handled


def resolve_period(
    expr: PeriodExpression,
    *,
    window_start: dt.date,
    as_of: dt.date,
    domain: str = "reporting",
    want_trend: bool = False,
) -> Resolution | PeriodDecline:
    """Resolve `expr` for the effective window E = `window_start` to `as_of`.

    `domain` and `want_trend` matter only for `none`: reporting defaults to the previous calendar
    month; sentiment to the six calendar months ending with A's month for a trend question and the
    previous calendar month otherwise (rule 4). A default is flagged assumed and never checked or
    trimmed (rule 5).
    """
    if isinstance(expr, PeriodNone):
        if domain == "sentiment" and want_trend:
            index = _month_index(as_of) - (TREND_DEFAULT_MONTHS - 1)
            start, end = _month_start(index), as_of
        else:
            start, end = _previous_month(as_of)
        return Resolution(start, end, start, end, range_trimmed=False, range_assumed=True)
    if isinstance(expr, PeriodUnrecognised):
        return PeriodDecline(reason="period_not_supported")

    req_start, req_end = _requested(expr, window_start, as_of)
    # Rule 5.1: backwards.
    if req_end < req_start:
        return PeriodDecline(
            reason="range_backwards", requested_start=req_start, requested_end=req_end
        )
    # Rule 5.2: outside the data (no overlap with E).
    if req_end < window_start or req_start > as_of:
        return PeriodDecline(
            reason="range_outside_data", requested_start=req_start, requested_end=req_end
        )
    # Rule 5.3: trim to E. `current`, `past` and an open-ended range end on A by definition, so
    # ending on A is not a trim (their requested end is A, which E contains).
    start, end = max(req_start, window_start), min(req_end, as_of)
    return Resolution(
        req_start,
        req_end,
        start,
        end,
        range_trimmed=(start, end) != (req_start, req_end),
        range_assumed=False,
    )
