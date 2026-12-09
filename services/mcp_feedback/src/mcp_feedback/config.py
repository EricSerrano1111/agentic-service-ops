"""Settings from environment variables.

This container holds exactly one set of database credentials: `app_sentiment`'s, read
from the same `DB_ROLE_SENTIMENT_*` variables the roles migration created the role from.
No admin credentials and no other role's.
"""

from __future__ import annotations

import datetime as dt
import os
from dataclasses import dataclass
from pathlib import Path

from common import database_host
from schemas import DATASET_WINDOW_END, DATASET_WINDOW_START, check_window_override

DEFAULT_WINDOW_START = DATASET_WINDOW_START
DEFAULT_WINDOW_END = DATASET_WINDOW_END

#: On-demand scoring cap per request (ADR-067): the largest multiple of 50 whose worst
#: case fits the 30 s warm-inference budget (ADR-065). Measured in this image at 1 CPU /
#: 2 GiB on 300 real comments, batch 8, 3 repeats: slowest 9.28 comments/s, so
#: 250 / 9.28 = 26.9 s (300 would be 32.3 s). Results:
#: evals/results/sentiment/2026-10-01_mcp_feedback_live/throughput.json.
#: Comments above the cap are left for a later request or the backfill, and the answer
#: reports its coverage.
DEFAULT_SCORE_CAP = 250
#: Inference batch size: 8 had the lower median in the same measurement (31.8 s against
#: 35.5 s at 16 for 300 comments), from less padding to the longest comment per batch.
DEFAULT_BATCH_SIZE = 8
#: Scoring modes (ADR-100). `lazy` scores unscored comments on demand (local default);
#: `stored_only` answers from stored predictions and fails closed on a gap (Cloud Run).
SCORING_MODES = ("lazy", "stored_only")


def _required(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"{name} must be set")
    return value


@dataclass(frozen=True)
class Settings:
    db_host: str
    db_port: int
    db_name: str
    db_user: str
    db_password: str = ""
    #: Folder holding the artifact's files (`bert_v1/`), mounted read-only.
    models_dir: Path = Path("/models/sentiment/bert_v1")
    #: The committed manifest; its SHA-256 is the stored predictions' `model_version`.
    manifest_path: Path = Path("/app/artifacts/bert_v1.manifest.json")
    score_cap: int = DEFAULT_SCORE_CAP
    #: `MCP_FEEDBACK_SCORING` (ADR-100): `lazy` or `stored_only`.
    scoring_mode: str = "lazy"
    batch_size: int = DEFAULT_BATCH_SIZE
    window_start: dt.date = DEFAULT_WINDOW_START
    window_end: dt.date = DEFAULT_WINDOW_END
    #: Server-side cap on any one query, well inside the MCP call timeout (ADR-034).
    statement_timeout_ms: int = 10_000
    connect_timeout_s: int = 5
    host: str = "0.0.0.0"
    port: int = 8102
    #: Host headers accepted on /mcp (DNS-rebinding protection stays on).
    allowed_hosts: tuple[str, ...] = ("localhost:*", "127.0.0.1:*", "mcp_feedback:*")

    def __repr__(self) -> str:  # never print the password
        return f"Settings(db_user={self.db_user!r}, db_host={self.db_host!r}, port={self.port})"

    @classmethod
    def from_env(cls) -> Settings:
        env = os.environ.get
        scoring_mode = env("MCP_FEEDBACK_SCORING", "lazy")
        if scoring_mode not in SCORING_MODES:
            raise RuntimeError(f"MCP_FEEDBACK_SCORING must be one of {', '.join(SCORING_MODES)}")
        settings = cls(
            db_host=database_host(),
            db_port=int(env("POSTGRES_PORT", "5432")),
            db_name=_required("POSTGRES_DB"),
            db_user=_required("DB_ROLE_SENTIMENT_USER"),
            db_password=_required("DB_ROLE_SENTIMENT_PASSWORD"),
            models_dir=Path(env("MODELS_DIR", "/models/sentiment/bert_v1")),
            manifest_path=Path(env("MANIFEST_PATH", "/app/artifacts/bert_v1.manifest.json")),
            score_cap=int(env("SENTIMENT_SCORE_CAP", str(DEFAULT_SCORE_CAP))),
            scoring_mode=scoring_mode,
            window_start=dt.date.fromisoformat(
                env("DATASET_WINDOW_START", DEFAULT_WINDOW_START.isoformat())
            ),
            window_end=dt.date.fromisoformat(
                env("DATASET_WINDOW_END", DEFAULT_WINDOW_END.isoformat())
            ),
            statement_timeout_ms=int(env("MCP_DB_STATEMENT_TIMEOUT_MS", "10000")),
            port=int(env("MCP_FEEDBACK_PORT", "8102")),
            allowed_hosts=tuple(
                h.strip()
                for h in env("MCP_ALLOWED_HOSTS", "localhost:*,127.0.0.1:*,mcp_feedback:*").split(
                    ","
                )
                if h.strip()
            ),
        )
        # A `DATASET_WINDOW_*` override must equal the constants every period rule uses; refuse to
        # start otherwise (ADR-128, data dictionary section 6, rule 1).
        check_window_override(settings.window_start, settings.window_end)
        return settings
