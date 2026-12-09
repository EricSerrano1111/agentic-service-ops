"""Scoring for the period-expression parse sets (ADR-128; build rulings R3 and the pre-registration
in evals/results/adr128/gate/plan.md). Offline: it calls no model.

The model returns a period *expression*, never a date. Two expressions can mean the same dates, so
the expression is reported, not scored. What is scored is what code makes of it under data
dictionary section 6, using the agents' own resolver (`periods`), with the as-of date and the
data window pinned here, not read from the environment.

G3 (the converted parse sets, R3): the item's expected expression and the model's expression are
each resolved. The item's period is correct when these agree: the decline reason (or none),
`requested_start`, `requested_end`, the resolved `start` and `end`, `range_trimmed` and
`range_assumed`. Every other field is scored as the original harness scored it.

G4 (`parse_filters_v1`, R3): the resolved `start` and `end` against the item's labelled
`period_start` and `period_end` (FIL-04, FIL-07 and FIL-15 against section 6's start instead,
because their labels count "past N days/weeks" differently; both are shown), and
`range_assumed == (not period_stated)`. The other labelled fields are information, not gated.

Both resolve a question's expression with the item's *expected* domain and `want_trend`, never the
model's own: a wrong `want_trend` is then charged to the `want_trend` field alone, not also to the
period (a question for the owner, written in the plan).
"""

from __future__ import annotations

import datetime as dt
from typing import Any

from periods import resolve_period
from pydantic import TypeAdapter, ValidationError
from schemas import DATASET_WINDOW_END, DATASET_WINDOW_START, PeriodDecline, PeriodExpression

AS_OF = DATASET_WINDOW_END
WINDOW_START = DATASET_WINDOW_START
EXPRESSION = TypeAdapter(PeriodExpression)

REPORTING_FIELDS = ("metric", "group_by", "technician_name", "region", "account_name")
SENTIMENT_FIELDS = (
    "region",
    "bucket",
    "want_trend",
    "want_examples",
    "example_label",
    "unsupported",
)
FIELDS = {"reporting": REPORTING_FIELDS, "sentiment": SENTIMENT_FIELDS}
NAME_FIELDS = ("technician_name", "account_name")

#: The three G4 items whose labelled start differs from section 6's (ADR-128, gate G4); their
#: labels are not edited (ADR-094) and the scorer compares against these starts instead.
G4_SECTION6_STARTS = {"FIL-04": "2026-08-01", "FIL-07": "2026-07-20", "FIL-15": "2026-08-17"}


def _iso(day: dt.date | None) -> str | None:
    return None if day is None else day.isoformat()


def outcome(expression: Any, *, domain: str, want_trend: bool) -> dict | None:
    """What section 6 makes of `expression`, as plain data; None when it is not a valid period
    expression (a model that wrote one is scored wrong, never repaired: R6)."""
    try:
        expr = EXPRESSION.validate_python(expression)
    except ValidationError:
        return None
    got = resolve_period(
        expr, window_start=WINDOW_START, as_of=AS_OF, domain=domain, want_trend=want_trend
    )
    if isinstance(got, PeriodDecline):
        return {
            "reason": got.reason,
            "requested_start": _iso(got.requested_start),
            "requested_end": _iso(got.requested_end),
            "start": None,
            "end": None,
            "range_trimmed": None,
            "range_assumed": None,
        }
    return {
        "reason": None,
        "requested_start": _iso(got.requested_start),
        "requested_end": _iso(got.requested_end),
        "start": _iso(got.start),
        "end": _iso(got.end),
        "range_trimmed": got.range_trimmed,
        "range_assumed": got.range_assumed,
    }


def period_correct(expected_period: Any, got_period: Any, *, domain: str, want_trend: bool) -> bool:
    want = outcome(expected_period, domain=domain, want_trend=want_trend)
    got = outcome(got_period, domain=domain, want_trend=want_trend)
    return want is not None and got is not None and want == got


def same(field: str, got: Any, expected: Any) -> bool:
    """A field as the original harnesses compared it: names case-insensitive, whitespace
    collapsed (the lookups match that way); everything else exactly."""
    if field in NAME_FIELDS and got is not None and expected is not None:
        return " ".join(got.split()).casefold() == " ".join(expected.split()).casefold()
    return got == expected


def score_g3(domain: str, expected: dict, got: dict | None) -> dict:
    """One item, one run. `expected` is the converted label (a `period` expression plus the
    fields the original label had); `got` is the model's parsed request as plain data, or None
    for a failed parse (wrong on every field and on the period)."""
    want_trend = bool(expected.get("want_trend", False))
    fields = {f: got is not None and same(f, got.get(f), expected.get(f)) for f in FIELDS[domain]}
    period = got is not None and period_correct(
        expected["period"], got.get("period"), domain=domain, want_trend=want_trend
    )
    return {"period": period, "fields": fields, "exact": period and all(fields.values())}


def score_g4(item_id: str, label: dict, got_period: Any) -> dict:
    """One `parse_filters_v1` item, one run: the period only (R3). `label` is the item's
    `intent`. Both the labelled start and section 6's are returned for the three items whose
    labelled start the build compares differently."""
    labelled = {"start": label["period_start"], "end": label["period_end"]}
    compared = dict(labelled)
    if item_id in G4_SECTION6_STARTS:
        compared["start"] = G4_SECTION6_STARTS[item_id]
    got = outcome(got_period, domain="reporting", want_trend=False)
    stated = bool(label["period_stated"])
    ok = (
        got is not None
        and got["reason"] is None
        and (got["start"], got["end"]) == (compared["start"], compared["end"])
        and got["range_assumed"] == (not stated)
    )
    return {"ok": ok, "labelled": labelled, "compared": compared, "got": got}
