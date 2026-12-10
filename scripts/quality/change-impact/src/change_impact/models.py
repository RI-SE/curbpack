from __future__ import annotations

from dataclasses import dataclass, field

SCHEMA_VERSION = "0.1.0"

SEVERITY_ORDER: tuple[str, ...] = (
    "info",
    "low",
    "medium",
    "high",
    "critical",
)

SEVERITY_RANK: dict[str, int] = {
    level: idx for idx, level in enumerate(SEVERITY_ORDER)
}

BASE_LIMITATIONS: tuple[str, ...] = (
    "Static observations do not establish runtime behaviour",
    "No package metadata was retrieved",
)


@dataclass(frozen=True)
class Line:
    """A single line inside a unified-diff hunk."""

    kind: str
    text: str
    old_lineno: int | None
    new_lineno: int | None


@dataclass
class FileDiff:
    """Parsed unified-diff representation for one file."""

    old_path: str | None
    new_path: str | None
    binary: bool = False
    lines: list[Line] = field(default_factory=list)
    metadata: list[str] = field(default_factory=list)
    old_source: str | None = None
    new_source: str | None = None
    limitations: list[str] = field(default_factory=list)
