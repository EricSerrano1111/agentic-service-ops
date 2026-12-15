"""Settings from environment variables.

This container holds exactly one set of database credentials: `app_qa`'s, read from the same
`DB_ROLE_QA_*` variables the roles migration created the role from (data dictionary §7). No
admin credentials and no other role's. The `volume_v2` manifest is baked into the image.

Timeout budget inside the orchestrator's QA hop: the deterministic checks are a handful of
queries (each capped by `statement_timeout_ms`), then at most one language-model call of up to
`interp_timeout_s`.
"""

from __future__ import annotations

import datetime as dt
import os
from dataclasses import dataclass
from pathlib import Path

from common import database_host
from schemas import DATASET_WINDOW_END, DATASET_WINDOW_START, check_as_of

from .interpretation import PROMPT_NAME, READING_VARIANTS

DEFAULT_MANIFEST = Path("/app/artifacts/volume_v2.manifest.json")
DEFAULT_SENTIMENT_MANIFEST = Path("/app/artifacts/bert_v1.manifest.json")
#: The `volume_v2` parameter files for the forecast recompute (ADR-095). Committed and baked
#: into the image (ADR-098); compose runs the same image, so there is no mount.
DEFAULT_FORECAST_MODEL_DIR = Path("/models/forecast/volume_v2")
#: `advisory`: the interpretation check is logged and reported on the verdict but never fails
#: an answer or triggers a retry. `enforce`: a failed check fails the verdict. The default is
#: advisory because neither interpretation prompt passed its gate (ADR-089, L-74).
INTERP_MODES = ("advisory", "enforce")


def _interp_mode(raw: str | None) -> str:
    mode = (raw or "advisory").strip().lower()
    if mode not in INTERP_MODES:
        raise ValueError(f"QA_INTERP_MODE must be one of {', '.join(INTERP_MODES)}, got {raw!r}")
    return mode


def _interp_prompt(raw: str | None) -> str:
    """Which interpretation prompt, and so which reading (ADR-130); unset means the default."""
    name = (raw or PROMPT_NAME).strip()
    if name not in READING_VARIANTS:
        raise ValueError(
            f"QA_INTERP_PROMPT must be one of {', '.join(READING_VARIANTS)}, got {raw!r}"
        )
    return name


def _on_off(raw: str | None) -> bool:
    value = (raw or "on").strip().lower()
    if value not in ("on", "off"):
        raise ValueError(f"QA_FORECAST_RECOMPUTE must be on or off, got {raw!r}")
    return value == "on"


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
    manifest_path: Path = DEFAULT_MANIFEST
    #: The sentiment model's committed manifest: its SHA-256 is the `model_version` of the
    #: predictions to read, and its calibrated threshold is τ (ADR-066). Read as a file, never
    #: through model code.
    sentiment_manifest_path: Path = DEFAULT_SENTIMENT_MANIFEST
    #: The forecast recompute (ADR-095): `on` loads and verifies the parameter files at
    #: start-up (refusing to start without them) and fails an answer whose numbers differ.
    forecast_recompute: bool = True
    forecast_model_dir: Path = DEFAULT_FORECAST_MODEL_DIR
    window_start: dt.date = DATASET_WINDOW_START
    window_end: dt.date = DATASET_WINDOW_END
    #: Relative dates resolve against this, never the wall clock (ADR-050); the same variable
    #: the specialists read, so QA and the specialists agree on "today".
    as_of: dt.date = DATASET_WINDOW_END
    #: Server-side cap on any one query.
    statement_timeout_ms: int = 10_000
    connect_timeout_s: int = 5
    #: The interpretation call, retries and 429 waits included.
    interp_timeout_s: float = 30.0
    interp_mode: str = "advisory"
    interp_prompt: str = PROMPT_NAME
    public_url: str = "http://agent_qa:8004/"
    host: str = "0.0.0.0"
    port: int = 8004

    @property
    def verify_timeout_s(self) -> float:
        """The whole verification: the queries (each capped by the statement timeout), then the
        interpretation call."""
        return self.interp_timeout_s + 15.0

    def __repr__(self) -> str:  # never print the password
        return f"Settings(db_user={self.db_user!r}, db_host={self.db_host!r}, port={self.port})"

    @classmethod
    def from_env(cls) -> Settings:
        env = os.environ.get
        as_of = dt.date.fromisoformat(env("REPORTING_AS_OF_DATE") or DATASET_WINDOW_END.isoformat())
        check_as_of(as_of)  # refuses to start when A is after W's end (ADR-128, rule 1)
        return cls(
            db_host=database_host(),
            db_port=int(env("POSTGRES_PORT", "5432")),
            db_name=_required("POSTGRES_DB"),
            db_user=_required("DB_ROLE_QA_USER"),
            db_password=_required("DB_ROLE_QA_PASSWORD"),
            manifest_path=Path(env("QA_MANIFEST_PATH") or DEFAULT_MANIFEST),
            sentiment_manifest_path=Path(
                env("QA_SENTIMENT_MANIFEST_PATH") or DEFAULT_SENTIMENT_MANIFEST
            ),
            forecast_recompute=_on_off(env("QA_FORECAST_RECOMPUTE")),
            forecast_model_dir=Path(env("QA_FORECAST_MODEL_DIR") or DEFAULT_FORECAST_MODEL_DIR),
            as_of=as_of,
            statement_timeout_ms=int(env("QA_DB_STATEMENT_TIMEOUT_MS", "10000")),
            interp_timeout_s=float(env("QA_INTERP_TIMEOUT_S", "30")),
            interp_mode=_interp_mode(env("QA_INTERP_MODE")),
            interp_prompt=_interp_prompt(env("QA_INTERP_PROMPT")),
            public_url=env("AGENT_QA_PUBLIC_URL", "http://agent_qa:8004/"),
            port=int(env("AGENT_QA_PORT", "8004")),
        )
