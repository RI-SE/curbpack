"""Claim: one saved document, current version only.

Normative page: docs/reference/packs2.md section 2.4. The acceptance authority
is validate_claim in common/validate.py: the class accepts a dict that validator
accepts and rejects a dict that validator rejects. upgrade_stored_claim is a
claim shape migration, not the format step, and is not folded in here.
"""

from __future__ import annotations

from typing import ClassVar, Literal, Optional

from common.store import PRODUCTION_FORMAT_STEPS
from common.validate import validate_claim

from .base import Document


class Claim(Document):
    """The Claim document. Fields mirror CLAIM_FIELDS in common/validate.py."""

    format_steps: ClassVar[tuple] = PRODUCTION_FORMAT_STEPS

    id: str
    requirement_id: str
    namespace: str
    pack_id: str
    requirement_digest: str
    source: str
    description: str
    args: dict
    checks: list
    severity: Optional[Literal["high", "medium", "critical"]] = None
    signed: Optional[dict] = None
    format_version: Optional[int] = None

    @classmethod
    def _shape(cls, raw: object, *, sealed: bool, extra_checks: dict | None = None) -> dict:
        """validate_claim runs the field checks and the format gate; sealed adds the seal gate."""
        document = validate_claim(raw, extra_checks=extra_checks)
        cls._require_seal(document, sealed, "claim")
        return document

    @classmethod
    def _load(cls, raw: object, *, sealed: bool = False, extra_checks: dict | None = None) -> "Claim":
        converted = isinstance(raw, dict) and "format_version" not in raw
        document = cls._shape(raw, sealed=sealed, extra_checks=extra_checks)
        document = cls._upgrade(document)
        loaded = cls.model_validate(document)
        loaded._set_private("_dirty", False)
        loaded._set_private("_upgraded", converted)
        return loaded