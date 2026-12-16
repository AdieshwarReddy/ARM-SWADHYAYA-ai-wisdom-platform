"""Isolated FastAPI / Uvicorn launcher for ADHI TATTVA."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.core.env_isolation import isolate_foreign_venvs

isolate_foreign_venvs(PROJECT_ROOT)

import uvicorn


def main() -> None:
    parser = argparse.ArgumentParser(description="Run ADHI TATTVA FastAPI server.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=int(os.getenv("PORT", "8000")))
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    uvicorn.run(
        "backend.app.api.main:app",
        host=args.host,
        port=args.port,
        workers=args.workers,
        backlog=2048,
        timeout_keep_alive=15,
        log_level="warning",
    )


if __name__ == "__main__":
    main()

