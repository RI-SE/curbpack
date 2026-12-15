"""ReviewReport: one saved document, current version only.

Normative page: docs/reference/outputs.md "Review report". The acceptance
authority is validate_report in studio/compile/impl/report.py: the class accepts
a dict that validator accepts and rejects a dict that validator rejects.
"""

from __future__ import annotations

from typing import ClassVar, Optional

from common.store import PRODUCTION_FORMAT_STEPS
from studio.compile.impl.report import validate_report

from .base import Document


class ReviewReport(Document):
    """The review report document. Fields mirror REPORT_FIELDS in report.py."""

    format_steps: ClassVar[tuple] = PRODUCTION_FORMAT_STEPS

    run_result: dict
    requirements: list
    claims: list
    appendix: list
    assessments: Optional[list] = None
    remove_retired_checks: Optional[bool] = None
    decision: Optional[str] = None
    items_digest: Optional[str] = None
    signed: Optional[dict] = None
    format_version: Optional[int] = None

    @classmethod
    def _shape(cls, raw: object, *, sealed: bool) -> dict:
        """validate_report runs the field checks and the format gate; sealed adds the seal gate."""
        document = validate_report(raw)
        cls._require_seal(document, sealed, "review report")
        return document