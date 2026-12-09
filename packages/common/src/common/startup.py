"""Refuse to start: log one fixed line and exit non-zero (ADR-128, build ruling R4)."""

from __future__ import annotations

import logging
import os
from typing import NoReturn

from .logging import configure_logging


def refuse_to_start(service: str, message: str) -> NoReturn:
    """Log `message` (fixed text naming a setting, never its value) as one error line and exit
    with status 1, before the service listens."""
    configure_logging(service, os.environ.get("LOG_LEVEL", "INFO"))
    logging.getLogger(service).error(message)
    raise SystemExit(1)
