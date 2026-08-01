from __future__ import annotations

import sys
from pathlib import Path


def resource_path(relative: str) -> Path:
    """Resolve bundled resources in development and PyInstaller builds."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).parents[2]))
    return (base / relative).resolve()

