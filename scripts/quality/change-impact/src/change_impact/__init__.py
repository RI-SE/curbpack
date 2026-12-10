from __future__ import annotations

from .diff_parser import parse_diff
from .models import BASE_LIMITATIONS, FileDiff, Line, SCHEMA_VERSION, SEVERITY_ORDER

__version__ = "0.1.0"

__all__ = [
    "BASE_LIMITATIONS",
    "FileDiff",
    "Line",
    "SCHEMA_VERSION",
    "SEVERITY_ORDER",
    "__version__",
    "parse_diff",
]
