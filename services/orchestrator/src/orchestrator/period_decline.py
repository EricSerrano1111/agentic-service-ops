"""A period decline, as the orchestrator reads it (ADR-128, data dictionary section 6, rule 7).

When the reporting or sentiment agent declines a question's period, its failed task carries a
`period_decline` beside `parsed_request`. The orchestrator validates it with this small model,
defined here and not imported from `packages/schemas`: the orchestrator passes the object on
(to QA, and to the caller beside `parsed_request`) and never works out a period itself. A value
that does not validate is dropped, as an invalid `parsed_request` is.
"""

from __future__ import annotations

import datetime as dt
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, ValidationError, model_validator


class PeriodDeclineView(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    reason: Literal["range_backwards", "range_outside_data", "period_not_supported"]
    requested_start: dt.date | None = None
    requested_end: dt.date | None = None

    @model_validator(mode="after")
    def _dates_match_the_reason(self) -> PeriodDeclineView:
        has_dates = self.requested_start is not None and self.requested_end is not None
        none_given = self.requested_start is None and self.requested_end is None
        if (self.reason == "period_not_supported") != none_given or (
            self.reason != "period_not_supported" and not has_dates
        ):
            raise ValueError("requested dates are given for every reason but period_not_supported")
        return self


def validated_period_decline(raw: Any) -> dict[str, Any] | None:
    """`raw` as a validated period decline (JSON-ready), or None when absent or invalid."""
    if not isinstance(raw, dict):
        return None
    try:
        return PeriodDeclineView.model_validate(raw).model_dump(mode="json")
    except ValidationError:
        return None
