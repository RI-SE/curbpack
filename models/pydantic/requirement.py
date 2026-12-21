"""Requirement: one saved document, current version only.

Normative page: docs/reference/packs2.md section 2.2. The acceptance authority
is validate_requirement in common/validate.py: the class accepts a dict that
validator accepts and rejects a dict that validator rejects. The class sealed
gate only requires the signed block; it is not the published rules.
"""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Literal, Optional

from common.errors import ModelError
from common.jsonio import MAX_JSON_FILE_BYTES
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
    def from_file(
        cls, path: Path, *, sealed: bool = False, published: bool = False
    ) -> "Requirement":
        """Read the version, then the file, construct, and keep the path. Never writes."""
        path = Path(path)
        text = cls._read_document_text(path)
        document = cls.from_json(
            text, sealed=sealed, published=published, source=path
        )
        document._set_private("_load_path", path)
        return document

    @classmethod
    def saved_object(cls, path: Path) -> dict:
        """Read the saved Requirement object. Does not migrate and does not write."""
        path = Path(path)
        text = cls._read_document_text(path)
        raw, version = cls._read_version(text, source=path)
        if type(version) is not int or version > cls.VERSION or (
            version != 0 and version != cls.VERSION
        ):
            raise ModelError(cls._object_name(), "format_version", "1, or absent")
        return raw

    @classmethod
    def saved_digest(cls, path: Path) -> str:
        """Version digest of the saved Requirement file."""
        from common.canonical import version_digest

        return version_digest(cls.saved_object(path))

    @classmethod
    def from_json(
        cls,
        text: str,
        *,
        sealed: bool = False,
        published: bool = False,
        source: Optional[Path] = None,
    ) -> "Requirement":
        """Parse a string with the same version rules. Keeps no disk path."""
        encoded = text.encode("utf-8")
        if len(encoded) > MAX_JSON_FILE_BYTES:
            raise ValueError("document larger than 1 MiB")
        raw, version = cls._read_version(text, source=source)
        document = cls._construct_current(
            raw, version, sealed=sealed, published=published
        )
        document._set_private("_dirty", False)
        document._set_private("_load_path", None)
        return document

    @classmethod
    def _construct_current(
        cls, raw: dict, version: int, *, sealed: bool, published: bool = False
    ) -> "Requirement":
        if type(version) is not int or version > cls.VERSION or (
            version != 0 and version != cls.VERSION
        ):
            raise ModelError(cls._object_name(), "format_version", "1, or absent")
        converted = version < cls.VERSION
        data = dict(raw)
        if converted:
            data = cls.convert_0_to_1(data) if version == 0 else cls._upgrade(data)
        shaped = cls._shape(data, sealed=sealed, published=published)
        document = cls.model_validate(shaped)
        document._set_private("_upgraded", converted)
        document._set_private("_dirty", False)
        return document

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