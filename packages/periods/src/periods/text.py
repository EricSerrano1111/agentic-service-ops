"""The fixed texts a period produces (ADR-128, data dictionary section 6, rules 5 to 7).

The trim sentence and the three decline texts are templates: no model writes them. A decline
text follows rule 5 (it shows both requested dates; for a range outside the data it states the
effective window E) and rule 6 (an unrecognised period names the supported kinds of wording).
The wording of the three declines is assistant-drafted, for owner review (build ruling R7).
"""

from __future__ import annotations

import datetime as dt

from schemas import PeriodDecline


def trim_sentence(e_start: dt.date, e_end: dt.date, start: dt.date, end: dt.date) -> str:
    """The one sentence a trimmed answer adds (rule 7). Its dates are ISO dates."""
    return (
        f"The data covers {e_start.isoformat()} to {e_end.isoformat()}, so this answer covers "
        f"{start.isoformat()} to {end.isoformat()}."
    )


#: Rule 6: names the supported kinds of wording. It holds no digit, so no figure is stated.
NOT_SUPPORTED_TEXT = (
    "I can't tie that period to dates on the calendar. I can answer for a named month, "
    "quarter or year; for the previous or current week, month, quarter or year; for the past "
    "few days, weeks, months or quarters (for example, the last six months); for a range "
    "such as March to May of a given year, or since a named month; or for the full history. "
    "Please ask again with calendar wording."
)


def decline_text(decline: PeriodDecline, e_start: dt.date, e_end: dt.date) -> str:
    """The user-facing text of a period decline. Dates are ISO dates."""
    if decline.reason == "period_not_supported":
        return NOT_SUPPORTED_TEXT
    asked = f"{decline.requested_start.isoformat()} to {decline.requested_end.isoformat()}"
    if decline.reason == "range_backwards":
        return (
            f"That period ends before it starts: the question asks for {asked}, and the end "
            "date is earlier than the start date. Please ask again with the earlier date first."
        )
    return (
        f"The data covers {e_start.isoformat()} to {e_end.isoformat()}, and the question asks "
        f"for {asked}, which falls outside it. Please ask about a period inside that range."
    )
