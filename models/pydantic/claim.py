"""Claim: one saved document, current version only.

Normative page: docs/reference/packs2.md section 2.4. The acceptance authority
is validate_claim in common/validate.py: the class accepts a dict that validator
accepts and rejects a dict that validator rejects. upgrade_stored_claim is a
claim shape migration, not the format step, and is not folded in here.
"""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Literal, Optional

from common.errors import ModelError
from common.jsonio import MAX_JSON_FILE_BYTES
from common.store import PRODUCTION_FORMAT_STEPS
from common.validate import upgrade_stored_claim, validate_claim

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
    def from_file(
        cls,
        path: Path,
        *,
        sealed: bool = False,
        extra_checks: dict | None = None,
    ) -> "Claim":
        """Read the version, then the file, construct, and keep the path. Never writes."""
        path = Path(path)
        text = cls._read_document_text(path)
        document = cls.from_json(
            text, sealed=sealed, extra_checks=extra_checks, source=path
        )
        document._set_private("_load_path", path)
        return document

    @classmethod
    def saved_object(cls, path: Path) -> dict:
        """Read the saved Claim object. Does not migrate and does not write."""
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
        """Version digest of the saved Claim file."""
        from common.canonical import version_digest

        return version_digest(cls.saved_object(path))

    @classmethod
    def from_json(
        cls,
        text: str,
        *,
        sealed: bool = False,
        extra_checks: dict | None = None,
        source: Optional[Path] = None,
    ) -> "Claim":
        """Parse a string with the same version rules. Keeps no disk path."""
        encoded = text.encode("utf-8")
        if len(encoded) > MAX_JSON_FILE_BYTES:
            raise ValueError("document larger than 1 MiB")
        raw, version = cls._read_version(text, source=source)
        document = cls._construct_current(
            raw, version, sealed=sealed, extra_checks=extra_checks
        )
        document._set_private("_dirty", False)
        document._set_private("_load_path", None)
        return document

    @classmethod
    def _construct_current(
        cls,
        raw: dict,
        version: int,
        *,
        sealed: bool,
        extra_checks: dict | None = None,
    ) -> "Claim":
        if type(version) is not int or version > cls.VERSION or (
            version != 0 and version != cls.VERSION
        ):
            raise ModelError(cls._object_name(), "format_version", "1, or absent")
        data = dict(raw)
        shaped_upgrade = upgrade_stored_claim(data, extra_checks=extra_checks)
        if shaped_upgrade is not None:
            data = dict(shaped_upgrade)
            if "format_version" in raw and "format_version" not in data:
                data["format_version"] = raw["format_version"]
        converted = version < cls.VERSION
        if converted:
            data = cls.convert_0_to_1(data) if version == 0 else cls._upgrade(data)
        shaped = cls._shape(data, sealed=sealed, extra_checks=extra_checks)
        document = cls.model_validate(shaped)
        document._set_private("_upgraded", converted)
        document._set_private("_dirty", False)
        return document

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
