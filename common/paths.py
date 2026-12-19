"""Read-only install root, separate from mutable workspace data."""

from __future__ import annotations

import sys
from pathlib import Path


def install_root() -> Path:
    """Repository root, or the frozen bundle directory when packaged."""
    bundled = getattr(sys, "_MEIPASS", None)
    if getattr(sys, "frozen", False) and bundled:
        return Path(bundled)
    return Path(__file__).resolve().parents[1]


def default_workspace() -> Path:
    """Mutable Studio state. A checkout and a frozen app use the same directory."""
    return Path.home() / "curbpack-studio" / "workspace"


def running_program() -> tuple[bool, Path]:
    """Whether this process is packaged, and the real path of the running executable."""
    return bool(getattr(sys, "frozen", False)), Path(sys.executable).resolve()
