"""Isolated launcher for ADHI TATTVA Streamlit application."""

from __future__ import annotations

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.core.env_isolation import isolate_foreign_venvs

isolate_foreign_venvs(PROJECT_ROOT)


def _ensure_writable_streamlit_home() -> None:
    """Fallback to a local project temp home if user home .streamlit is restricted."""
    user_streamlit = Path.home() / ".streamlit" / "credentials.toml"
    try:
        if user_streamlit.exists():
            user_streamlit.read_text(encoding="utf-8")
            return
    except OSError:
        local_home = PROJECT_ROOT / "data" / "tmp" / "streamlit_home"
        cred_dir = local_home / ".streamlit"
        cred_dir.mkdir(parents=True, exist_ok=True)
        (cred_dir / "credentials.toml").write_text('[general]\nemail = ""\n', encoding="utf-8")
        os.environ["USERPROFILE"] = str(local_home)
        os.environ["HOME"] = str(local_home)


_ensure_writable_streamlit_home()

from streamlit.web import cli as stcli


def main() -> int:
    app_path = str(PROJECT_ROOT / "streamlit_app" / "app.py")
    sys.argv = ["streamlit", "run", app_path, *sys.argv[1:]]
    return stcli.main()


if __name__ == "__main__":
    raise SystemExit(main())
