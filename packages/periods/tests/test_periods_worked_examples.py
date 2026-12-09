"""G1 for the agents' resolver (ADR-128): every row of data dictionary section 6's worked-example
table, plus the extra rows the fixture labels (build ruling R2, rule 4). The fixture is shared
with QA's tests (data, not code). A failing row means a resolver bug, never a row to edit."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import pytest
from periods import Resolution, resolve_period
from pydantic import TypeAdapter, ValidationError
from schemas import PeriodDecline, PeriodExpression

FIXTURE = json.loads(
    (
        Path(__file__).resolve().parents[3] / "tests" / "fixtures" / "period_worked_examples.json"
    ).read_text("utf-8")
)
ROWS = FIXTURE["rows"]
AS_OF = dt.date.fromisoformat(FIXTURE["as_of"])
WINDOW_START = dt.date.fromisoformat(FIXTURE["window_start"])
EXPRESSION = TypeAdapter(PeriodExpression)


def _d(value: str | None) -> dt.date | None:
    return None if value is None else dt.date.fromisoformat(value)


def test_the_fixture_has_every_table_row_and_the_five_extras():
    assert len(ROWS) == 31
    assert sum(r["source"] == "data dictionary section 6, rule 9 table" for r in ROWS) == 26
    assert sorted(
        r["source"] for r in ROWS if r["source"] != "data dictionary section 6, rule 9 table"
    ) == [
        "R2",
        "R2",
        "R2",
        "spec rule 4",
        "spec rule 4",
    ]


@pytest.mark.parametrize("row", ROWS, ids=lambda r: r["id"])
def test_the_resolver_gives_the_worked_examples_result(row):
    got = resolve_period(
        EXPRESSION.validate_python(row["expression"]),
        window_start=WINDOW_START,
        as_of=AS_OF,
        domain=row["domain"],
        want_trend=row["want_trend"],
    )
    want = row["expected"]
    if want["outcome"] == "declined":
        assert isinstance(got, PeriodDecline), row["wordings"]
        assert got.reason == want["reason"]
        assert got.requested_start == _d(want["requested_start"])
        assert got.requested_end == _d(want["requested_end"])
        return
    assert isinstance(got, Resolution), row["wordings"]
    assert (got.start, got.end) == (_d(want["start"]), _d(want["end"]))
    assert got.range_assumed is want["range_assumed"]
    assert got.range_trimmed is want["range_trimmed"]
    if want["range_trimmed"]:
        assert (got.requested_start, got.requested_end) == (
            _d(want["requested_start"]),
            _d(want["requested_end"]),
        )
    else:
        assert (got.requested_start, got.requested_end) == (got.start, got.end)


# Beyond the table: the effective window E is W's start to A, not W (rule 1).


def test_a_range_is_trimmed_to_the_as_of_date_not_the_window_end():
    expr = EXPRESSION.validate_python({"kind": "named", "unit": "month", "month": 5, "year": 2026})
    got = resolve_period(expr, window_start=WINDOW_START, as_of=dt.date(2026, 5, 10))
    assert (got.start, got.end) == (dt.date(2026, 5, 1), dt.date(2026, 5, 10))
    assert got.range_trimmed and got.requested_end == dt.date(2026, 5, 31)


def test_a_range_after_an_earlier_as_of_date_is_outside_the_data():
    expr = EXPRESSION.validate_python({"kind": "named", "unit": "month", "month": 7, "year": 2026})
    got = resolve_period(expr, window_start=WINDOW_START, as_of=dt.date(2026, 5, 10))
    assert isinstance(got, PeriodDecline) and got.reason == "range_outside_data"


def test_all_time_is_the_effective_window():
    got = resolve_period(
        EXPRESSION.validate_python({"kind": "all_time"}),
        window_start=WINDOW_START,
        as_of=dt.date(2026, 5, 10),
    )
    assert (got.start, got.end) == (WINDOW_START, dt.date(2026, 5, 10))
    assert not got.range_trimmed


def test_a_past_range_that_starts_before_the_data_is_trimmed_from_the_start():
    expr = EXPRESSION.validate_python({"kind": "past", "unit": "month", "n": 120})
    got = resolve_period(expr, window_start=WINDOW_START, as_of=AS_OF)
    assert got.start == WINDOW_START and got.end == AS_OF
    assert got.range_trimmed and got.requested_start == dt.date(2016, 9, 1)
    assert got.requested_end == AS_OF


def test_a_day_point_range_resolves_to_exactly_those_days():
    expr = EXPRESSION.validate_python(
        {
            "kind": "range",
            "start": {"granularity": "day", "year": 2026, "month": 3, "day": 1},
            "end": {"granularity": "day", "year": 2026, "month": 4, "day": 15},
        }
    )
    got = resolve_period(expr, window_start=WINDOW_START, as_of=AS_OF)
    assert (got.start, got.end) == (dt.date(2026, 3, 1), dt.date(2026, 4, 15))
    assert not got.range_trimmed


def test_an_open_start_range_starts_at_the_effective_windows_start():
    expr = EXPRESSION.validate_python(
        {"kind": "range", "start": None, "end": {"granularity": "month", "year": 2026, "month": 6}}
    )
    got = resolve_period(expr, window_start=WINDOW_START, as_of=AS_OF)
    assert (got.start, got.end) == (WINDOW_START, dt.date(2026, 6, 30))
    assert not got.range_trimmed


def test_a_year_point_and_a_quarter_point_expand_to_their_whole_unit():
    expr = EXPRESSION.validate_python(
        {
            "kind": "range",
            "start": {"granularity": "quarter", "year": 2025, "quarter": 2},
            "end": {"granularity": "year", "year": 2025},
        }
    )
    got = resolve_period(expr, window_start=WINDOW_START, as_of=AS_OF)
    assert (got.start, got.end) == (dt.date(2025, 4, 1), dt.date(2025, 12, 31))


def test_next_units_are_the_units_after_the_one_containing_the_as_of_date():
    expr = EXPRESSION.validate_python({"kind": "next", "unit": "week", "n": 8})
    got = resolve_period(expr, window_start=WINDOW_START, as_of=AS_OF)
    assert isinstance(got, PeriodDecline) and got.reason == "range_outside_data"
    assert (got.requested_start, got.requested_end) == (dt.date(2026, 8, 31), dt.date(2026, 10, 25))


@pytest.mark.parametrize(
    "bad",
    [
        {"kind": "past", "unit": "month", "n": 0},
        {"kind": "past", "unit": "month", "n": 121},
        {"kind": "past", "unit": "month"},
        {"kind": "past", "unit": "year", "n": 1},
        {"kind": "named", "unit": "month"},
        {"kind": "named", "unit": "year"},
        {"kind": "named", "unit": "month", "month": 13},
        {"kind": "previous"},
        {"kind": "forever"},
        {"kind": "range", "start": {"granularity": "day", "year": 2026, "month": 2, "day": 30}},
        {"kind": "range", "start": {"granularity": "day", "month": 2, "day": 3}},
    ],
)
def test_a_malformed_expression_is_refused_never_repaired(bad):
    with pytest.raises(ValidationError):
        EXPRESSION.validate_python(bad)
