"""ReviewReport: one saved document, current version only.

Normative page: docs/reference/outputs.md "Review report". The acceptance
authority is validate_report in studio/compile/impl/report.py: the class accepts
a dict that validator accepts and rejects a dict that validator rejects.
"""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Optional

from common.errors import ModelError
from common.jsonio import MAX_JSON_FILE_BYTES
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
    def from_file(cls, path: Path, *, sealed: bool = False) -> "ReviewReport":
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
    ) -> "ReviewReport":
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
    def _construct_current(cls, raw: dict, version: int, *, sealed: bool) -> "ReviewReport":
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
        """Read the saved review-report object. Does not migrate and does not write."""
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
        """validate_report runs the field checks and the format gate; sealed adds the seal gate."""
        document = validate_report(raw)
        cls._require_seal(document, sealed, "review report")
        return document