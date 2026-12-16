"""Single-command launcher for ARM SWADHYAYA AI (Frontend + FastAPI + Embedded SQLite).

Starts the unified backend + React SPA server only if not already running, waits
until `/ready` returns HTTP 200, and opens the application in the default browser.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
APP_URL = "http://127.0.0.1:8000/app/"
READY_URL = "http://127.0.0.1:8000/ready"


def check_server_ready(ready_url: str = READY_URL, timeout: float = 1.5) -> bool:
    """Return True if the unified FastAPI + React + Database runtime responds 200 OK."""
    try:
        with urllib.request.urlopen(ready_url, timeout=timeout) as resp:
            return resp.status == 200
    except (urllib.error.URLError, TimeoutError, OSError):
        return False


def ensure_frontend_built(root: Path = PROJECT_ROOT) -> None:
    """Build the React SPA bundle automatically only when dist/index.html is missing."""
    dist_index = root / "frontend_react" / "dist" / "index.html"
    if dist_index.exists():
        return
    npm_exe = shutil.which("npm")
    if npm_exe is None:
        raise RuntimeError(
            "frontend_react/dist is missing and npm was not found in PATH."
        )
    subprocess.run(
        [npm_exe, "--prefix", str(root / "frontend_react"), "run", "build"],
        check=True,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Launch ARM SWADHYAYA AI.")
    parser.add_argument("--no-browser", action="store_true", help="Do not open web browser automatically.")
    args = parser.parse_args()

    ensure_frontend_built(PROJECT_ROOT)

    proc: subprocess.Popen[bytes] | None = None
    if check_server_ready():
        print(f"ARM SWADHYAYA AI is already running at {APP_URL}")
    else:
        print("Starting unified FastAPI backend + React SPA + SQLite session store...")
        proc = subprocess.Popen(
            [sys.executable, str(PROJECT_ROOT / "run_api.py"), "--host", "127.0.0.1", "--port", "8000"],
            cwd=str(PROJECT_ROOT),
        )
        ready = False
        for _ in range(45):
            if proc.poll() is not None:
                break
            if check_server_ready():
                ready = True
                break
            time.sleep(0.5)
        if not ready:
            print("ERROR: Server did not become ready on port 8000 within 22s.")
            if proc.poll() is None:
                proc.terminate()
            return 1
        print(f"ARM SWADHYAYA AI is ready at {APP_URL}")

    if not args.no_browser:
        webbrowser.open(APP_URL)

    if proc is not None:
        print("Keep this window open while using the app (Ctrl+C to stop server).")
        try:
            proc.wait()
        except KeyboardInterrupt:
            proc.terminate()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
