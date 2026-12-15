"""RunResult: one saved document, current version only.

Normative page: docs/reference/outputs.md "Run result". The acceptance authority
is validate_run_result in common/validate.py: the class accepts a dict that
validator accepts and rejects a dict that validator rejects. A run result has no
signed block, so sealed is vacuous and is_signed() is always False.
"""

from __future__ import annotations

from typing import ClassVar, Literal, Optional

from common.store import PRODUCTION_FORMAT_STEPS
from common.validate import validate_run_result

from .base import Document


class RunResult(Document):
    """The run result document. Fields mirror the allowed keys in common/validate.py."""

    format_steps: ClassVar[tuple] = PRODUCTION_FORMAT_STEPS

    tool: str
    tool_version: str
    packs: list
    claims: list
    commit: Optional[str] = None
    worktree: Optional[Literal["clean", "dirty"]] = None
    format_version: Optional[int] = None

    @classmethod
    def _shape(cls, raw: object, *, sealed: bool) -> dict:
        """validate_run_result runs the field checks and the format gate."""
        return validate_run_result(raw)