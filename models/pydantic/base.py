"""The shared load path for the eight saved-document models.

One class per saved document, and that class is only the current version. The
class owns its upgrade functions in `format_steps`. A missing `format_version`
is version 0; a lower version runs those functions one step at a time until the
dict is current; a newer version, including the string "1", raises before a
function runs. The file is never written. The last act is constructing the
class from that modern dict.

Each document supplies `_shape`, which runs the validator already in the tree
for that document plus the sealed gate. The class accepts a dict the validator
accepts and rejects a dict the validator rejects.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import ClassVar

from pydantic import BaseModel, ConfigDict

from common.jsonio import read_json
from common.store import apply_format_chain


class Document(BaseModel):
    """Base for one saved document. Subclasses declare the fields and `_shape`."""

    model_config = ConfigDict(strict=True, extra="forbid")

    # (source, destination, function) per stored version, lowest first. The
    # production step today is upgrade_format_0_to_1 in common/store.py.
    format_steps: ClassVar[tuple] = ()

    @classmethod
    def from_file(cls, path: Path, *, sealed: bool = False) -> "Document":
        """Read the file into a dict, run the chain, and construct. Never writes."""
        return cls._load(read_json(path), sealed=sealed)

    @classmethod
    def from_json(cls, text: str, *, sealed: bool = False) -> "Document":
        """Parse a string into a dict, run the chain, and construct."""
        return cls._load(json.loads(text), sealed=sealed)

    @classmethod
    def _load(cls, raw: object, *, sealed: bool) -> "Document":
        document = cls._shape(raw, sealed=sealed)
        document = cls._upgrade(document)
        return cls.model_validate(document)

    @classmethod
    def _shape(cls, raw: object, *, sealed: bool) -> dict:
        """Run this document's validator and sealed gate. Returns the dict."""
        raise NotImplementedError

    @classmethod
    def _upgrade(cls, document: dict) -> dict:
        """Run the class's owned steps, one per version, until the dict is current."""
        return apply_format_chain(document, cls.format_steps)

    @staticmethod
    def _require_seal(document: dict, sealed: bool, object_name: str) -> None:
        """sealed=True requires the signed block when that document has one."""
        if sealed and "signed" not in document:
            raise ValueError(f"{object_name}: field signed: expected seal with at, name, and signature")

    def is_signed(self) -> bool:
        """True when the signed block is present."""
        return "signed" in self.model_dump()

    def model_dump(self, **kwargs: object) -> dict:
        """Dump only the keys that were in the modern dict. Absent keys stay absent."""
        kwargs.setdefault("exclude_unset", True)
        return super().model_dump(**kwargs)  # type: ignore[arg-type]