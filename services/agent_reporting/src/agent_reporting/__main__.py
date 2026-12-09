"""`python -m agent_reporting` — serve the A2A endpoint."""

from __future__ import annotations

import os

import uvicorn
from common import configure_logging, refuse_to_start
from schemas import StartupRefused

from .app import create_app
from .config import Settings


def main() -> None:
    try:
        settings = Settings.from_env()
    except StartupRefused as exc:  # a fixed line naming the setting, never its value (ADR-128)
        refuse_to_start("agent_reporting", str(exc))
    configure_logging("agent_reporting", os.environ.get("LOG_LEVEL", "INFO"))
    uvicorn.run(
        create_app(settings),
        host=settings.host,
        port=settings.port,
        log_config=None,
        access_log=False,
    )


if __name__ == "__main__":
    main()
