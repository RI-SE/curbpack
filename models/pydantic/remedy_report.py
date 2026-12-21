"""RemedyReport: one saved document, current version only.

Normative page: docs/reference/outputs.md "Remedy report". The acceptance
authority is the remedy report reader in the tree, read_remedy_report in
studio/review/impl/items.py: it accepts any dict whose root is a dict, so the
class is permissive about keys. A strict class would reject dicts that reader
accepts, and the class must accept a dict the validator accepts.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, ClassVar, Optional

from pydantic import ConfigDict

from common.errors import ModelError
from common.jsonio import MAX_JSON_FILE_BYTES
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
    def from_file(cls, path: Path, *, sealed: bool = False) -> "RemedyReport":
        """Read the version, then the file, construct, and keep the path. Never writes."""
        path = Path(path)
        text = cls._read_document_text(path)
        document = cls.from_json(text, sealed=sealed, source=path)
        document._set_private("_load_path", path)
        return document

    @classmethod
    def from_json(
        cls,
        text: str,
        *,
        sealed: bool = False,
        source: Optional[Path] = None,
    ) -> "RemedyReport":
        """Parse a string with the same version rules. Keeps no disk path."""
        encoded = text.encode("utf-8")
        if len(encoded) > MAX_JSON_FILE_BYTES:
            raise ValueError("document larger than 1 MiB")
        raw, version = cls._read_version(text, source=source)
        document = cls._construct_current(raw, version, sealed=sealed)
        document._set_private("_dirty", False)
        document._set_private("_load_path", None)
        return document

    @classmethod
    def _construct_current(cls, raw: dict, version: int, *, sealed: bool) -> "RemedyReport":
        if type(version) is not int or version > cls.VERSION or (
            version != 0 and version != cls.VERSION
        ):
            raise ModelError(cls._object_name(), "format_version", "1, or absent")
        converted = version < cls.VERSION
        data = dict(raw)
        if converted:
            data = cls.convert_0_to_1(data) if version == 0 else cls._upgrade(data)
        shaped = cls._shape(data, sealed=sealed)
        document = cls.model_validate(shaped)
        document._set_private("_upgraded", converted)
        document._set_private("_dirty", False)
        return document

    @classmethod
    def saved_object(cls, path: Path) -> dict:
        """Read the saved remedy-report object. Does not migrate and does not write."""
        path = Path(path)
        text = cls._read_document_text(path)
        raw, version = cls._read_version(text, source=path)
        if type(version) is not int or version > cls.VERSION or (
            version != 0 and version != cls.VERSION
        ):
            raise ModelError(cls._object_name(), "format_version", "1, or absent")
        return raw

    @classmethod
    def _shape(cls, raw: object, *, sealed: bool) -> dict:
        """read_remedy_report checks the root is a dict; the format gate runs; sealed adds the seal gate."""
        if not isinstance(raw, dict):
            raise ValueError("remedy report: field (root): expected object")
        validate_format_version(raw, "remedy report")
        cls._require_seal(raw, sealed, "remedy report")
        return raw