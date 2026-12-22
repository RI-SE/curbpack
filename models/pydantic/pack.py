"""Pack: one saved document, current version only.

Normative page: docs/reference/packs2.md section 2.1. The acceptance authority
is validate_pack in common/validate.py: the class accepts a dict that validator
accepts and rejects a dict that validator rejects.
"""

from __future__ import annotations

import json
from contextvars import ContextVar
from pathlib import Path
from typing import ClassVar, Literal, Optional

from pydantic import Field

from common.paths import install_root
from common.store import PRODUCTION_FORMAT_STEPS
from common.validate import validate_pack

from .base import Document

_PACK_DIR: ContextVar[Optional[Path]] = ContextVar("pack_dir", default=None)
_ADAPTERS = install_root() / "requirements" / "extract" / "adapters"


def _requirement_locators(requirement: dict) -> list[str]:
    return [
        str(ref.get("locator"))
        for ref in requirement.get("references") or []
        if isinstance(ref, dict) and ref.get("locator")
    ]


def _locator_section(locator: str, section_ids: list[str]) -> str:
    """Adapter section that contains this locator. `VII.3` belongs to `VII`."""
    best = ""
    for section_id in section_ids:
        if locator == section_id or locator.startswith(section_id + ".") or locator.startswith(
            section_id + "("
        ):
            if len(section_id) > len(best):
                best = section_id
    return best


def _adapter_for_url(url: str) -> Optional[dict]:
    wanted = (url or "").strip()
    if not wanted:
        return None
    matches = []
    for path in sorted(_ADAPTERS.glob("*/adapter.json")):
        adapter = json.loads(path.read_text(encoding="utf-8"))
        source = adapter.get("source") if isinstance(adapter.get("source"), dict) else {}
        if str(source.get("url") or "").strip() == wanted:
            matches.append(adapter)
    if not matches:
        return None
    formex = [item for item in matches if item.get("source_format") == "formex"]
    return (formex or matches)[0]


def _load_sibling_requirements(pack_dir: Optional[Path]) -> list[dict]:
    if pack_dir is None or not pack_dir.is_dir():
        return []
    requirements = []
    for path in sorted(pack_dir.glob("*.json")):
        if path.name == "pack.json":
            continue
        raw = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            requirements.append(raw)
    return requirements


def derive_pack_sections(pack: dict, pack_dir: Optional[Path] = None) -> list[dict]:
    """Current locator derivation. `VII.3` yields `VII`. `Art.1` stays `Art.1`."""
    directory = pack_dir if pack_dir is not None else _PACK_DIR.get()
    requirements = _load_sibling_requirements(directory)
    source = pack.get("source") if isinstance(pack.get("source"), dict) else {}
    adapter = _adapter_for_url(str(source.get("url") or ""))
    if adapter is None:
        adapter = {"id": "manual", "sections": []}
    names: list[str] = []
    seen: set[str] = set()
    if adapter.get("id") == "manual":
        for requirement in requirements:
            locators = _requirement_locators(requirement)
            section_id = locators[0] if locators else ""
            if not section_id or section_id in seen:
                continue
            seen.add(section_id)
            names.append(section_id)
        names.sort()
    else:
        section_ids = [
            str(section.get("id"))
            for section in adapter.get("sections") or []
            if isinstance(section, dict) and section.get("id")
        ]
        for requirement in requirements:
            for locator in _requirement_locators(requirement):
                section_id = _locator_section(locator, section_ids)
                if not section_id or section_id in seen:
                    continue
                seen.add(section_id)
                names.append(section_id)
    return [{"id": section_id} for section_id in names]


def upgrade_format_1_to_2(document: dict) -> dict:
    """Fill sections from the current locator derivation. Writes nothing."""
    upgraded = dict(document)
    upgraded["format_version"] = 2
    upgraded["sections"] = derive_pack_sections(upgraded)
    return upgraded


PACK_FORMAT_STEPS = PRODUCTION_FORMAT_STEPS + ((1, 2, upgrade_format_1_to_2),)


class Pack(Document):
    """The Pack document. Fields mirror PACK_FIELDS in common/validate.py."""

    VERSION: ClassVar[int] = 2
    format_steps: ClassVar[tuple] = PACK_FORMAT_STEPS

    id: str
    version: str
    namespace: str
    status: Optional[Literal["draft", "reviewed"]] = None
    name: Optional[str] = None
    description: Optional[str] = None
    jurisdiction: Optional[str] = None
    source: Optional[dict] = None
    origin: Optional[dict] = None
    sections: list = Field(default_factory=list)
    signed: Optional[dict] = None
    format_version: Optional[int] = None

    def model_dump(self, **kwargs: object) -> dict:
        dumped = super().model_dump(**kwargs)
        dumped["sections"] = list(self.sections or [])
        return dumped

    def apply_mapping(self, document: dict, *, signed_aware: bool = False) -> bool:
        """Keep loaded sections when the caller dict still omits that older field."""
        incoming = dict(document)
        if "sections" not in incoming:
            incoming["sections"] = list(self.sections or [])
        return super().apply_mapping(incoming, signed_aware=signed_aware)

    @classmethod
    def from_file(cls, path: Path, *, sealed: bool = False) -> "Pack":
        path = Path(path)
        token = _PACK_DIR.set(path.parent)
        try:
            return super().from_file(path, sealed=sealed)
        finally:
            _PACK_DIR.reset(token)

    @classmethod
    def from_json(
        cls, text: str, *, sealed: bool = False, source: Optional[Path] = None
    ) -> "Pack":
        directory = Path(source).parent if source is not None else _PACK_DIR.get()
        token = _PACK_DIR.set(directory)
        try:
            return super().from_json(text, sealed=sealed, source=source)
        finally:
            _PACK_DIR.reset(token)

    @classmethod
    def _shape(cls, raw: object, *, sealed: bool) -> dict:
        """validate_pack runs the field checks, the format gate, and the sealed gate."""
        return validate_pack(raw, sealed=sealed)
