"""CurbpackConfig: one saved document, current version only.

Normative page: docs/reference/packs2.md section 2.3. The acceptance authority
is validate_curbpack_config in common/validate.py: the class accepts a dict that
validator accepts and rejects a dict that validator rejects. A config has no
signed block, so sealed is vacuous and is_signed() is always False.
"""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Optional

from common.errors import ModelError
from common.jsonio import MAX_JSON_FILE_BYTES
from common.store import PRODUCTION_FORMAT_STEPS
from common.validate import validate_curbpack_config

from .base import Document


class CurbpackConfig(Document):
    """The .curbpack config document. Fields mirror CURBPACK_CONFIG_FIELDS."""

    format_steps: ClassVar[tuple] = PRODUCTION_FORMAT_STEPS

    packs: list
    search_hints: dict
    packs_dir: str
    claims_dir: str
    results_dir: str
    reports_dir: str
    namespace_base: str
    exclude_requirements: Optional[list] = None
    requirements: Optional[list] = None
    check_configs: Optional[list] = None
    format_version: Optional[int] = None

    @classmethod
    def from_file(cls, path: Path, *, sealed: bool = False) -> "CurbpackConfig":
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
    ) -> "CurbpackConfig":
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
    def _construct_current(cls, raw: dict, version: int, *, sealed: bool) -> "CurbpackConfig":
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
    def _shape(cls, raw: object, *, sealed: bool) -> dict:
        """validate_curbpack_config runs the field checks and the format gate."""
        return validate_curbpack_config(raw)