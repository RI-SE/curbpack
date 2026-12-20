"""RemedyReport: one saved document, current version only.

Normative page: docs/reference/outputs.md "Remedy report". The acceptance
authority is the remedy report reader in the tree, read_remedy_report in
studio/review/impl/items.py: it accepts any dict whose root is a dict, so the
class is permissive about keys. A strict class would reject dicts that reader
accepts, and the class must accept a dict the validator accepts.
"""

from __future__ import annotations

from typing import Any, ClassVar, Optional

from pydantic import ConfigDict

from common.store import PRODUCTION_FORMAT_STEPS
from common.validate import validate_format_version

from .base import Document


class RemedyReport(Document):
    """The remedy report document. Fields mirror the documented keys; unknown keys are kept."""

    model_config = ConfigDict(strict=True, extra="allow", validate_assignment=True)

    format_steps: ClassVar[tuple] = PRODUCTION_FORMAT_STEPS

    items: Optional[Any] = None
    remedy: Optional[Any] = None
    outside: Optional[Any] = None
    notes: Optional[Any] = None
    reference: Optional[Any] = None
    full_checks: Optional[Any] = None
    signed: Optional[Any] = None
    format_version: Optional[int] = None

    @classmethod
    def _shape(cls, raw: object, *, sealed: bool) -> dict:
        """read_remedy_report checks the root is a dict; the format gate runs; sealed adds the seal gate."""
        if not isinstance(raw, dict):
            raise ValueError("remedy report: field (root): expected object")
        validate_format_version(raw, "remedy report")
        cls._require_seal(raw, sealed, "remedy report")
        return raw