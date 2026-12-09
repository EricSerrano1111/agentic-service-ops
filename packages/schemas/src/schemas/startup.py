"""Start-up checks on the data window and the as-of date (ADR-128, data dictionary section 6,
"Resolving the question's period", rule 1).

Every service that resolves or validates a period refuses to start if the as-of date A is after
the window's end, or if a tool's `DATASET_WINDOW_*` override differs from the constants. The
messages are fixed: each names the setting and never its value, so a refusal can be logged in
full.
"""

from __future__ import annotations

import datetime as dt

from .reporting import DATASET_WINDOW_END, DATASET_WINDOW_START

AS_OF_AFTER_WINDOW = "refusing to start: REPORTING_AS_OF_DATE is after the end of the data window"
START_DIFFERS = "refusing to start: DATASET_WINDOW_START differs from the data window constant"
END_DIFFERS = "refusing to start: DATASET_WINDOW_END differs from the data window constant"


class StartupRefused(RuntimeError):
    """A setting makes the service's period rules unsafe; the message is the fixed log line."""


def check_as_of(as_of: dt.date) -> None:
    """For the agents and the orchestrator: A may not be after W's end, so E lies inside W."""
    if as_of > DATASET_WINDOW_END:
        raise StartupRefused(AS_OF_AFTER_WINDOW)


def check_window_override(window_start: dt.date, window_end: dt.date) -> None:
    """For the tool servers: an environment override of the window must equal the constants."""
    if window_start != DATASET_WINDOW_START:
        raise StartupRefused(START_DIFFERS)
    if window_end != DATASET_WINDOW_END:
        raise StartupRefused(END_DIFFERS)
