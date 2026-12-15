"""Pack: one saved document, current version only.

Normative page: docs/reference/packs2.md section 2.1. The acceptance authority
is validate_pack in common/validate.py: the class accepts a dict that validator
accepts and rejects a dict that validator rejects.
"""

from __future__ import annotations

from typing import ClassVar, Literal, Optional

from common.store import PRODUCTION_FORMAT_STEPS
from common.validate import validate_pack

from .base import Document


class Pack(Document):
    """The Pack document. Fields mirror PACK_FIELDS in common/validate.py."""

    format_steps: ClassVar[tuple] = PRODUCTION_FORMAT_STEPS

    id: str
    version: str
    namespace: str
    status: Optional[Literal["draft", "reviewed"]] = None
    name: Optional[str] = None
    description: Optional[str] = None
    jurisdiction: Optional[str] = None
    source: Optional[dict] = None
    origin: Optional[dict] = None
    signed: Optional[dict] = None
    format_version: Optional[int] = None

    @classmethod
    def _shape(cls, raw: object, *, sealed: bool) -> dict:
        """validate_pack runs the field checks, the format gate, and the sealed gate."""
        return validate_pack(raw, sealed=sealed)