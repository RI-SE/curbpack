"""Requirement: one saved document, current version only.

Normative page: docs/reference/packs2.md section 2.2. The acceptance authority
is validate_requirement in common/validate.py: the class accepts a dict that
validator accepts and rejects a dict that validator rejects. The class sealed
gate only requires the signed block; it is not the published rules.
"""

from __future__ import annotations

from typing import ClassVar, Literal, Optional

from common.store import PRODUCTION_FORMAT_STEPS
from common.validate import validate_requirement

from .base import Document


class Requirement(Document):
    """The Requirement document. Fields mirror REQUIREMENT_FIELDS in common/validate.py."""

    format_steps: ClassVar[tuple] = PRODUCTION_FORMAT_STEPS

    id: str
    pack_id: str
    namespace: str
    source: dict
    references: list
    strength: Optional[Literal["MUST", "SHOULD", "MAY"]] = None
    responsible: Optional[str] = None
    applicability: Optional[str] = None
    exceptions: Optional[str] = None
    scope: Optional[str] = None
    remediation_hint: Optional[str] = None
    note: Optional[str] = None
    discovery_hints: Optional[dict] = None
    origin: Optional[dict] = None
    signed: Optional[dict] = None
    status: Optional[Literal["draft", "reviewed"]] = None
    format_version: Optional[int] = None

    @classmethod
    def _shape(cls, raw: object, *, sealed: bool, published: bool = False) -> dict:
        """validate_requirement runs the field checks and the format gate; sealed adds the seal gate."""
        document = validate_requirement(raw, published=published)
        cls._require_seal(document, sealed, "requirement")
        return document

    @classmethod
    def _load(cls, raw: object, *, sealed: bool = False, published: bool = False) -> "Requirement":
        converted = isinstance(raw, dict) and "format_version" not in raw
        document = cls._shape(raw, sealed=sealed, published=published)
        document = cls._upgrade(document)
        loaded = cls.model_validate(document)
        loaded._set_private("_dirty", False)
        loaded._set_private("_upgraded", converted)
        return loaded