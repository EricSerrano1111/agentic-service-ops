"""The period expression and the period decline (ADR-128, data dictionary section 6,
"Resolving the question's period").

The reporting and sentiment parse prompts return a `period` expression, never a start or end
date. Code turns it into dates (`packages/periods` for the agents, QA's own module for QA); this
module is the one thing they share: the shape of the expression and of a decline. It holds no
date arithmetic.

There are exactly nine kinds. The discriminator `kind` is the first key of every kind, because
Gemini writes keys in the schema's order (L-51). A malformed expression (`n` outside 1 to 120, a
missing field, a day that is not a date) fails validation like any other malformed parse; it is
never coerced or repaired (build ruling R6).
"""

from __future__ import annotations

import datetime as dt
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

#: Units a whole-unit kind (previous, current, next) can name.
Unit = Literal["week", "month", "quarter", "year"]
#: `past` counts days, weeks, months or quarters; "past N years" is `past` month 12 x N.
PastUnit = Literal["day", "week", "month", "quarter"]
#: A named period is one month, one quarter or one year.
NamedUnit = Literal["month", "quarter", "year"]
Granularity = Literal["day", "month", "quarter", "year"]

MAX_PAST_N = 120
#: Wide enough for any year a user types, narrow enough that unit arithmetic never leaves the
#: range `datetime.date` can hold.
MIN_YEAR = 1000
MAX_YEAR = 9000

#: Why a period is declined (data dictionary section 6, rule 5 and rule 6).
DeclineReason = Literal["range_backwards", "range_outside_data", "period_not_supported"]


class _Kind(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class PeriodNone(_Kind):
    """The question names no period."""

    kind: Literal["none"]


class PeriodAllTime(_Kind):
    """ "Full history", "all time", "overall", "ever": the whole effective window."""

    kind: Literal["all_time"]


class PeriodPrevious(_Kind):
    """The whole unit before the one containing the as-of date ("last month")."""

    kind: Literal["previous"]
    unit: Unit


class PeriodCurrent(_Kind):
    """From the first day of the unit containing the as-of date through the as-of date."""

    kind: Literal["current"]
    unit: Unit


class PeriodNext(_Kind):
    """The `n` units after the one containing the as-of date. Always after the data, so
    always declined here (future periods belong to the forecast agent)."""

    kind: Literal["next"]
    unit: Unit
    n: int = Field(default=1, ge=1, le=MAX_PAST_N)


class PeriodPast(_Kind):
    """The `n` units ending with the unit containing the as-of date ("past 6 months")."""

    kind: Literal["past"]
    unit: PastUnit
    n: int = Field(ge=1, le=MAX_PAST_N)


class PeriodNamed(_Kind):
    """One named month, quarter or year ("in July 2026", "in August", "Q3 2026", "in 2025").
    `month` is for the unit month, `quarter` for the unit quarter; `year` is optional except
    for the unit year."""

    kind: Literal["named"]
    unit: NamedUnit
    month: int | None = Field(default=None, ge=1, le=12)
    quarter: int | None = Field(default=None, ge=1, le=4)
    year: int | None = Field(default=None, ge=MIN_YEAR, le=MAX_YEAR)

    @model_validator(mode="after")
    def _fields_match_the_unit(self) -> PeriodNamed:
        if self.unit == "month" and (self.month is None or self.quarter is not None):
            raise ValueError("a named month has a month and no quarter")
        if self.unit == "quarter" and (self.quarter is None or self.month is not None):
            raise ValueError("a named quarter has a quarter and no month")
        if self.unit == "year" and (
            self.year is None or self.month is not None or self.quarter is not None
        ):
            raise ValueError("a named year has a year and nothing else")
        return self


class PeriodPoint(BaseModel):
    """One end of a range: a day, a month, a quarter or a year. A month or a quarter may omit
    the year (build ruling R2); a day carries a full date; a year carries its year."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    granularity: Granularity
    year: int | None = Field(default=None, ge=MIN_YEAR, le=MAX_YEAR)
    quarter: int | None = Field(default=None, ge=1, le=4)
    month: int | None = Field(default=None, ge=1, le=12)
    day: int | None = Field(default=None, ge=1, le=31)

    @model_validator(mode="after")
    def _fields_match_the_granularity(self) -> PeriodPoint:
        g = self.granularity
        if g == "day":
            if self.year is None or self.month is None or self.day is None:
                raise ValueError("a day point has a year, a month and a day")
            if self.quarter is not None:
                raise ValueError("a day point has no quarter")
            try:
                dt.date(self.year, self.month, self.day)
            except ValueError:
                raise ValueError("a day point must be a real date") from None
        elif g == "month":
            if self.month is None or self.quarter is not None or self.day is not None:
                raise ValueError("a month point has a month, and no quarter or day")
        elif g == "quarter":
            if self.quarter is None or self.month is not None or self.day is not None:
                raise ValueError("a quarter point has a quarter, and no month or day")
        elif self.year is None or any(v is not None for v in (self.quarter, self.month, self.day)):
            raise ValueError("a year point has a year and nothing else")
        return self


class PeriodRange(_Kind):
    """From one point to another ("from September 2023 through August 2026", "since
    September 2025", "up to June 2026"). Either end may be open (null)."""

    kind: Literal["range"]
    start: PeriodPoint | None = None
    end: PeriodPoint | None = None

    @classmethod
    def of_days(cls, start: dt.date, end: dt.date) -> PeriodRange:
        """A range between two exact days. For code that already holds the dates (tests, the
        evaluation harnesses); the parse model never writes one."""
        return cls(
            kind="range",
            start=PeriodPoint(granularity="day", year=start.year, month=start.month, day=start.day),
            end=PeriodPoint(granularity="day", year=end.year, month=end.month, day=end.day),
        )


class PeriodUnrecognised(_Kind):
    """A period none of the other kinds can express ("since the app update")."""

    kind: Literal["unrecognised"]


PeriodExpression = Annotated[
    PeriodNone
    | PeriodAllTime
    | PeriodPrevious
    | PeriodCurrent
    | PeriodNext
    | PeriodPast
    | PeriodNamed
    | PeriodRange
    | PeriodUnrecognised,
    Field(discriminator="kind"),
]

PERIOD_KINDS = (
    "none",
    "all_time",
    "previous",
    "current",
    "next",
    "past",
    "named",
    "range",
    "unrecognised",
)


class PeriodDecline(BaseModel):
    """A period the agents decline (data dictionary section 6, rules 5 and 6): the reason, and
    the dates the question asked for (null for `period_not_supported`, which has none)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    reason: DeclineReason
    requested_start: dt.date | None = None
    requested_end: dt.date | None = None

    @model_validator(mode="after")
    def _dates_match_the_reason(self) -> PeriodDecline:
        has_dates = self.requested_start is not None and self.requested_end is not None
        if self.reason == "period_not_supported":
            if self.requested_start is not None or self.requested_end is not None:
                raise ValueError("an unrecognised period has no requested dates")
        elif not has_dates:
            raise ValueError("this decline carries both requested dates")
        return self


def check_trim_fields(
    trimmed: bool, requested_start: dt.date | None, requested_end: dt.date | None
) -> None:
    """The trim fields hang together: requested dates exactly when the range was trimmed."""
    if trimmed != (requested_start is not None and requested_end is not None):
        raise ValueError("requested dates are given exactly when the range was trimmed")
    if (requested_start is None) != (requested_end is None):
        raise ValueError("give both requested dates, or neither")
