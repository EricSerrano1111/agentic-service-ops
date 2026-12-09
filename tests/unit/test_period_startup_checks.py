"""Start-up checks on the data window and the as-of date (ADR-128, build ruling R4).

`agent_reporting`, `agent_sentiment`, `agent_qa` and `orchestrator` refuse to start when
REPORTING_AS_OF_DATE is after the window's end. `mcp_incidents` and `mcp_feedback` refuse when a
DATASET_WINDOW_* override differs from the constants. A refusal exits non-zero with one fixed log
line that names the setting and never its value. `agent_forecast` is not checked (ADR-072).
"""

from __future__ import annotations

import importlib
import logging

import pytest
from schemas import (
    AS_OF_AFTER_WINDOW,
    DATASET_WINDOW_END,
    DATASET_WINDOW_START,
    END_DIFFERS,
    START_DIFFERS,
    StartupRefused,
)

DB_ENV = {
    "POSTGRES_DB": "ops",
    "POSTGRES_HOST": "localhost",
    "DB_ROLE_QA_USER": "u",
    "DB_ROLE_QA_PASSWORD": "p",
    "DB_ROLE_REPORTING_USER": "u",
    "DB_ROLE_REPORTING_PASSWORD": "p",
    "DB_ROLE_SENTIMENT_USER": "u",
    "DB_ROLE_SENTIMENT_PASSWORD": "p",
}
AS_OF_SERVICES = ["agent_reporting", "agent_sentiment", "agent_qa", "orchestrator"]
WINDOW_SERVICES = ["mcp_incidents", "mcp_feedback"]
AFTER_END = "2026-08-31"


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch):
    for name in ("REPORTING_AS_OF_DATE", "DATASET_WINDOW_START", "DATASET_WINDOW_END"):
        monkeypatch.delenv(name, raising=False)
    for name, value in DB_ENV.items():
        monkeypatch.setenv(name, value)


def settings_of(service):
    return importlib.import_module(f"{service}.config").Settings


@pytest.mark.parametrize("service", AS_OF_SERVICES)
def test_an_as_of_date_after_the_window_end_is_refused(service, monkeypatch):
    monkeypatch.setenv("REPORTING_AS_OF_DATE", AFTER_END)
    with pytest.raises(StartupRefused) as refused:
        settings_of(service).from_env()
    assert str(refused.value) == AS_OF_AFTER_WINDOW
    assert AFTER_END not in str(refused.value)


@pytest.mark.parametrize("service", AS_OF_SERVICES)
@pytest.mark.parametrize("as_of", [None, DATASET_WINDOW_END.isoformat(), "2026-05-10"])
def test_an_as_of_date_on_or_before_the_window_end_starts(service, as_of, monkeypatch):
    if as_of:
        monkeypatch.setenv("REPORTING_AS_OF_DATE", as_of)
    assert settings_of(service).from_env().as_of.isoformat() == (
        as_of or DATASET_WINDOW_END.isoformat()
    )


def test_the_forecast_agent_is_not_checked_here(monkeypatch):
    """Its period rules are separate (ADR-072): the check is not added to it."""
    monkeypatch.setenv("REPORTING_AS_OF_DATE", AFTER_END)
    assert settings_of("agent_forecast").from_env().as_of.isoformat() == AFTER_END


@pytest.mark.parametrize("service", WINDOW_SERVICES)
@pytest.mark.parametrize(
    ("name", "value", "line"),
    [
        ("DATASET_WINDOW_START", "2023-09-05", START_DIFFERS),
        ("DATASET_WINDOW_END", "2026-08-29", END_DIFFERS),
        ("DATASET_WINDOW_END", "2026-08-31", END_DIFFERS),
    ],
)
def test_a_window_override_that_differs_from_the_constants_is_refused(
    service, name, value, line, monkeypatch
):
    monkeypatch.setenv(name, value)
    with pytest.raises(StartupRefused) as refused:
        settings_of(service).from_env()
    assert str(refused.value) == line
    assert value not in str(refused.value)


@pytest.mark.parametrize("service", WINDOW_SERVICES)
def test_a_window_override_equal_to_the_constants_starts(service, monkeypatch):
    monkeypatch.setenv("DATASET_WINDOW_START", DATASET_WINDOW_START.isoformat())
    monkeypatch.setenv("DATASET_WINDOW_END", DATASET_WINDOW_END.isoformat())
    assert settings_of(service).from_env().window_end == DATASET_WINDOW_END
    monkeypatch.delenv("DATASET_WINDOW_START")
    monkeypatch.delenv("DATASET_WINDOW_END")
    assert settings_of(service).from_env().window_start == DATASET_WINDOW_START


@pytest.mark.parametrize("service", AS_OF_SERVICES + WINDOW_SERVICES)
def test_a_refusal_exits_non_zero_with_one_fixed_line_and_never_serves(
    service, monkeypatch, capsys, caplog
):
    main = importlib.import_module(f"{service}.__main__")
    served = []
    monkeypatch.setattr(main, "uvicorn", type("U", (), {"run": lambda *a, **k: served.append(1)}))
    if service in AS_OF_SERVICES:
        monkeypatch.setenv("REPORTING_AS_OF_DATE", AFTER_END)
        line = AS_OF_AFTER_WINDOW
    else:
        monkeypatch.setenv("DATASET_WINDOW_END", AFTER_END)
        line = END_DIFFERS
    argv = ["serve"] if service == "orchestrator" else None
    with caplog.at_level(logging.ERROR), pytest.raises(SystemExit) as exited:
        main.main(argv) if argv else main.main()
    assert exited.value.code == 1
    assert served == []
    out = capsys.readouterr().out
    assert line in out and AFTER_END not in out
    assert out.count(line) == 1
