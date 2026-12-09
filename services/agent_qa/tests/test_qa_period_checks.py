"""QA's `period_matches_definition` (ADR-128, data dictionary section 6, rule 8): it passes an
answer or decline that matches QA's own reading of the period, and fails each way it can differ
with a fixed phrase that names the field and never a value. QA's resolver is its own code."""

from __future__ import annotations

import datetime as dt

import pytest
from agent_qa import period as qa_period
from schemas import PeriodDecline, PeriodNamed, PeriodNone, PeriodRange

AS_OF = dt.date(2026, 8, 30)
W = dt.date(2023, 9, 4)
AUGUST = PeriodNamed(kind="named", unit="month", month=8)
SENTENCE = (
    "The data covers 2023-09-04 to 2026-08-30, so this answer covers 2026-08-01 to 2026-08-30."
)
TRIMMED = dict(
    start=dt.date(2026, 8, 1),
    end=AS_OF,
    assumed=False,
    trimmed=True,
    requested_start=dt.date(2026, 8, 1),
    requested_end=dt.date(2026, 8, 31),
    text="As of 2026-08-30: 172 incidents. " + SENTENCE,
)


def answer_problems(expr, **fields):
    base = dict(domain="reporting", want_trend=False, as_of=AS_OF, window_start=W)
    return qa_period.answer_problems(expr, **base | fields)


def decline_problems(expr, decline, text, **fields):
    base = dict(domain="reporting", want_trend=False, as_of=AS_OF, window_start=W)
    return qa_period.decline_problems(expr, decline, text=text, **base | fields)


def test_a_correct_trimmed_answer_passes():
    assert answer_problems(AUGUST, **TRIMMED) == []


@pytest.mark.parametrize(
    ("change", "problem"),
    [
        ({"start": dt.date(2026, 7, 1)}, "resolved_dates_differ"),
        ({"end": dt.date(2026, 8, 31)}, "resolved_dates_differ"),
        ({"assumed": True}, "range_assumed_flag"),
        ({"trimmed": False, "requested_start": None, "requested_end": None}, "range_trimmed_flag"),
        ({"requested_end": dt.date(2026, 8, 30)}, "requested_dates_differ"),
        ({"text": "As of 2026-08-30: 172 incidents."}, "trim_sentence_missing"),
    ],
)
def test_each_way_a_trimmed_answer_can_differ_is_caught(change, problem):
    assert problem in answer_problems(AUGUST, **TRIMMED | change)


def test_a_trim_sentence_without_a_trim_is_caught():
    june = PeriodNamed(kind="named", unit="month", month=6)
    plain = dict(
        start=dt.date(2026, 6, 1),
        end=dt.date(2026, 6, 30),
        assumed=False,
        trimmed=False,
        requested_start=None,
        requested_end=None,
        text="As of 2026-08-30: 172 incidents.",
    )
    assert answer_problems(june, **plain) == []
    assert "trim_sentence_stated_without_a_trim" in answer_problems(
        june, **plain | {"text": plain["text"] + " The data covers 2023-09-04 to 2026-08-30."}
    )
    assert "requested_dates_given_without_a_trim" in answer_problems(
        june, **plain | {"requested_start": dt.date(2026, 6, 1)}
    )


def test_a_none_period_must_be_the_flagged_default():
    default = dict(
        start=dt.date(2026, 7, 1),
        end=dt.date(2026, 7, 31),
        assumed=True,
        trimmed=False,
        requested_start=None,
        requested_end=None,
        text="As of 2026-08-30: 172 incidents.",
    )
    assert answer_problems(PeriodNone(kind="none"), **default) == []
    assert "range_assumed_flag" in answer_problems(
        PeriodNone(kind="none"), **default | {"assumed": False}
    )


def test_an_answer_to_a_period_that_should_be_declined_is_caught():
    backwards = PeriodRange.of_days(dt.date(2026, 8, 1), dt.date(2026, 1, 1))
    assert answer_problems(backwards, **TRIMMED) == ["answered_a_period_that_should_be_declined"]


BACKWARDS = PeriodRange.of_days(dt.date(2026, 8, 1), dt.date(2026, 1, 1))
BACK_DECLINE = PeriodDecline(
    reason="range_backwards", requested_start=dt.date(2026, 8, 1), requested_end=dt.date(2026, 1, 1)
)
BACK_TEXT = "That period ends before it starts: it asks for 2026-08-01 to 2026-01-01."


def test_a_correct_decline_passes_and_each_difference_is_caught():
    assert decline_problems(BACKWARDS, BACK_DECLINE, BACK_TEXT) == []
    wrong_reason = BACK_DECLINE.model_copy(update={"reason": "range_outside_data"})
    assert "decline_reason_differs" in decline_problems(BACKWARDS, wrong_reason, BACK_TEXT)
    wrong_start = BACK_DECLINE.model_copy(update={"requested_start": dt.date(2026, 8, 2)})
    assert "requested_start_differs" in decline_problems(BACKWARDS, wrong_start, BACK_TEXT)
    wrong_end = BACK_DECLINE.model_copy(update={"requested_end": dt.date(2026, 1, 2)})
    assert "requested_end_differs" in decline_problems(BACKWARDS, wrong_end, BACK_TEXT)


def test_a_decline_of_a_period_that_can_be_answered_is_caught():
    assert decline_problems(AUGUST, BACK_DECLINE, BACK_TEXT) == [
        "declined_a_period_that_can_be_answered"
    ]


def test_the_declines_text_may_state_only_the_requested_dates_and_the_window():
    other = BACK_TEXT + " Try 2026-02-02."
    assert "text_states_another_date" in decline_problems(BACKWARDS, BACK_DECLINE, other)
    assert "text_lacks_the_requested_dates" in decline_problems(
        BACKWARDS, BACK_DECLINE, "That period ends before it starts."
    )
    assert "text_carries_a_number" in decline_problems(
        BACKWARDS, BACK_DECLINE, BACK_TEXT + " 172 incidents."
    )
    outside = PeriodNamed(kind="named", unit="year", year=2019)
    decline = PeriodDecline(
        reason="range_outside_data",
        requested_start=dt.date(2019, 1, 1),
        requested_end=dt.date(2019, 12, 31),
    )
    assert "text_lacks_the_effective_window" in decline_problems(
        outside, decline, "It asks for 2019-01-01 to 2019-12-31, outside the data."
    )
    assert (
        decline_problems(
            outside,
            decline,
            "The data covers 2023-09-04 to 2026-08-30; it asks for 2019-01-01 to 2019-12-31.",
        )
        == []
    )


def test_every_failure_phrase_is_fixed_and_names_no_value():
    phrases = {
        p
        for p in (
            *answer_problems(AUGUST, **TRIMMED | {"start": dt.date(2026, 7, 1), "assumed": True}),
            *decline_problems(AUGUST, BACK_DECLINE, BACK_TEXT),
        )
    }
    assert phrases and all(p.replace("_", "").isalpha() for p in phrases), phrases
