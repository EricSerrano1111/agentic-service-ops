"""G1 for QA's independent resolver (ADR-128): the same worked-example fixture the agents'
resolver is tested against (data shared, code not), so the two agree because both follow section
6. A failing row means a bug, never a row to edit."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import pytest
from agent_qa import period as qa_period
from pydantic import TypeAdapter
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


@pytest.mark.parametrize("row", ROWS, ids=lambda r: r["id"])
def test_qas_resolver_gives_the_worked_examples_result(row):
    got = qa_period.expected(
        EXPRESSION.validate_python(row["expression"]),
        as_of=AS_OF,
        window_start=WINDOW_START,
        domain=row["domain"],
        want_trend=row["want_trend"],
    )
    want = row["expected"]
    if want["outcome"] == "declined":
        assert isinstance(got, PeriodDecline), row["wordings"]
        assert got.reason == want["reason"]
        assert (got.requested_start, got.requested_end) == (
            _d(want["requested_start"]),
            _d(want["requested_end"]),
        )
        return
    assert isinstance(got, qa_period.Expected), row["wordings"]
    assert (got.start, got.end) == (_d(want["start"]), _d(want["end"]))
    assert got.assumed is want["range_assumed"]
    assert got.trimmed is want["range_trimmed"]
    if want["range_trimmed"]:
        assert (got.requested_start, got.requested_end) == (
            _d(want["requested_start"]),
            _d(want["requested_end"]),
        )


def test_the_trim_sentence_is_the_one_in_section_6():
    assert qa_period.trim_sentence(
        dt.date(2023, 9, 4), dt.date(2026, 8, 30), dt.date(2026, 8, 1), dt.date(2026, 8, 30)
    ) == (
        "The data covers 2023-09-04 to 2026-08-30, so this answer covers 2026-08-01 to 2026-08-30."
    )


def test_every_fixture_row_agrees_between_the_two_resolvers_on_an_earlier_as_of_date():
    """Beyond the table: with A earlier than W's end, E is shorter. The two resolvers are
    written separately; they must still agree on every expression."""
    from periods import resolve_period  # test-only: QA's source never imports it

    for as_of in (dt.date(2026, 5, 10), dt.date(2025, 12, 31), dt.date(2023, 9, 10)):
        for row in ROWS:
            expr = EXPRESSION.validate_python(row["expression"])
            mine = qa_period.expected(
                expr,
                as_of=as_of,
                window_start=WINDOW_START,
                domain=row["domain"],
                want_trend=row["want_trend"],
            )
            theirs = resolve_period(
                expr,
                window_start=WINDOW_START,
                as_of=as_of,
                domain=row["domain"],
                want_trend=row["want_trend"],
            )
            if isinstance(mine, PeriodDecline):
                assert mine == theirs, (row["id"], as_of)
            else:
                assert (mine.requested_start, mine.requested_end, mine.start, mine.end) == (
                    theirs.requested_start,
                    theirs.requested_end,
                    theirs.start,
                    theirs.end,
                ), (row["id"], as_of)
                assert (mine.trimmed, mine.assumed) == (theirs.range_trimmed, theirs.range_assumed)
