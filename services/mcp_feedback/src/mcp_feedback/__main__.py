"""`python -m mcp_feedback` — verify the artifact, then serve /mcp and /healthz.

Start-up reads the manifest and checks every listed file's SHA-256; a mismatch stops the
process before it listens. The model itself loads on the first request that needs
scoring, so start-up is a hash check only.
"""

from __future__ import annotations

import os

import uvicorn
from common import configure_logging, refuse_to_start
from schemas import StartupRefused

from .config import Settings
from .server import create_app
from .wiring import build_backend


def main() -> None:
    try:
        settings = Settings.from_env()
    except StartupRefused as exc:  # a fixed line naming the setting, never its value (ADR-128)
        refuse_to_start("mcp_feedback", str(exc))
    backend = build_backend(settings)  # raises ArtifactIntegrityError on a bad hash
    app = create_app(settings, backend)
    # After the MCPServer exists: it installs its own root handler, which this replaces.
    configure_logging("mcp_feedback", os.environ.get("LOG_LEVEL", "INFO"))
    uvicorn.run(app, host=settings.host, port=settings.port, log_config=None, access_log=False)


if __name__ == "__main__":
    main()
