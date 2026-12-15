"""Project environment isolation helper.

Prevents unrelated virtual environments injected via user-site `.pth` files from
polluting ADHI TATTVA imports or causing cross-project permission errors.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path


def isolate_foreign_venvs(project_root: Path) -> None:
    """Remove foreign virtual-environment site-packages outside project_root."""
    resolved_root = str(project_root.resolve()).lower()
    cleaned: list[str] = []
    for entry in sys.path:
        if not entry:
            cleaned.append(entry)
            continue
        lowered = os.path.abspath(entry).lower()
        is_venv_path = (
            f"{os.sep}venv{os.sep}" in lowered
            or lowered.endswith(f"{os.sep}venv")
            or f"{os.sep}.venv{os.sep}" in lowered
            or lowered.endswith(f"{os.sep}.venv")
        )
        if is_venv_path and not lowered.startswith(resolved_root):
            continue
        cleaned.append(entry)
    sys.path[:] = cleaned

