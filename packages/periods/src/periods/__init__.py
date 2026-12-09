"""The agents' period resolver (ADR-128). See `periods.resolve` and `periods.text`."""

from __future__ import annotations

from .resolve import Resolution, resolve_period
from .text import NOT_SUPPORTED_TEXT, decline_text, trim_sentence

__all__ = ["NOT_SUPPORTED_TEXT", "Resolution", "decline_text", "resolve_period", "trim_sentence"]
