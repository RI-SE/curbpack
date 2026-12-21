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

`from_file` and `from_json` read `format_version` from a 32-byte prefix, or
from the one temporary compatibility search when those bytes lack the key.
`upgraded`, `dirty`, and the load path stay in memory only.
"""

from __future__ import annotations

import json
import logging
import re
import time
from pathlib import Path
from typing import Any, Callable, ClassVar, Optional

from pydantic import BaseModel, ConfigDict, PrivateAttr

from common.errors import ModelError
from common.jsonio import MAX_JSON_FILE_BYTES, refuse_oversized_file, write_document
from common.store import CURRENT_FORMAT_VERSION, apply_format_chain

from .legacy_format import search_format_version

_LOG = logging.getLogger(__name__)
_PREFIX = 32
_PREFIX_NAMES_KEY = re.compile(r'"format_version"\s*:')
_PREFIX_VERSION = re.compile(r'"format_version"\s*:\s*(-?\d+)')
_ASK: Optional[Callable[[dict], dict]] = None
_SESSION_ACCEPT = False
_SESSION_DECLINE = False
_PRIVATE = ("_upgraded", "_dirty", "_load_path", "_loading")


class Document(BaseModel):
    """Base for one saved document. Subclasses declare the fields and `_shape`."""

    model_config = ConfigDict(strict=True, extra="forbid", validate_assignment=True)

    SAVE_WROTE: ClassVar[str] = "wrote"
    SAVE_UNCHANGED: ClassVar[str] = "unchanged"
    SAVE_DECLINED: ClassVar[str] = "declined"
    SAVE_NEEDS_ASK: ClassVar[str] = "needs_ask"

    VERSION: ClassVar[int] = CURRENT_FORMAT_VERSION

    # (source, destination, function) per stored version, lowest first. The
    # production step today is upgrade_format_0_to_1 in common/store.py.
    format_steps: ClassVar[tuple] = ()

    _upgraded: bool = PrivateAttr(default=False)
    _dirty: bool = PrivateAttr(default=True)
    _load_path: Optional[Path] = PrivateAttr(default=None)
    _loading: bool = PrivateAttr(default=True)

    def model_post_init(self, __context: Any) -> None:
        self._set_private("_loading", False)

    def _set_private(self, name: str, value: Any) -> None:
        """Write a PrivateAttr even when a subclass uses extra='allow'."""
        private = getattr(self, "__pydantic_private__", None)
        if private is not None:
            private[name] = value
            return
        object.__setattr__(self, name, value)

    def _get_private(self, name: str) -> Any:
        private = getattr(self, "__pydantic_private__", None)
        if private is not None and name in private:
            return private[name]
        return getattr(self, name)

    @classmethod
    def reset_save_session(cls) -> None:
        """Clear the process checkbox. A later Studio start asks again."""
        global _SESSION_ACCEPT, _SESSION_DECLINE
        _SESSION_ACCEPT = False
        _SESSION_DECLINE = False

    @classmethod
    def from_file(cls, path: Path, *, sealed: bool = False) -> "Document":
        """Read the version, then the file, construct, and keep the path. Never writes."""
        path = Path(path)
        text = cls._read_document_text(path)
        document = cls.from_json(text, sealed=sealed, source=path)
        document._set_private("_load_path", path)
        return document

    @classmethod
    def _read_document_text(cls, path: Path) -> str:
        """Read 32 bytes, decide the version path, then read the rest within 1 MiB."""
        denied: PermissionError | None = None
        for _ in range(8):
            try:
                refuse_oversized_file(path)
                with path.open("rb") as handle:
                    prefix = handle.read(_PREFIX)
                    prefix_text = prefix.decode("utf-8", errors="ignore")
                    if _PREFIX_NAMES_KEY.search(prefix_text):
                        match = _PREFIX_VERSION.search(prefix_text)
                        if match is None:
                            raise ModelError(cls._object_name(), "format_version", "1, or absent")
                        version = int(match.group(1))
                        if version != 1:
                            raise ModelError(cls._object_name(), "format_version", "1, or absent")
                    rest = handle.read()
                return (prefix + rest).decode("utf-8")
            except FileNotFoundError:
                raise
            except PermissionError as exc:
                denied = exc
                time.sleep(0.01)
                continue
        assert denied is not None
        raise denied

    @classmethod
    def from_json(
        cls, text: str, *, sealed: bool = False, source: Optional[Path] = None
    ) -> "Document":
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
    def _read_version(cls, text: str, *, source: Optional[Path] = None) -> tuple[dict, int]:
        prefix = text.encode("utf-8")[:_PREFIX].decode("utf-8", errors="ignore")
        if _PREFIX_NAMES_KEY.search(prefix):
            match = _PREFIX_VERSION.search(prefix)
            if match is None:
                raise ModelError(cls._object_name(), "format_version", "1, or absent")
            version = int(match.group(1))
            raw = cls._parse_object(text, source=source)
            stored = raw.get("format_version")
            if type(stored) is not int or stored != version:
                raise ModelError(cls._object_name(), "format_version", "1, or absent")
            if version != 1:
                raise ModelError(cls._object_name(), "format_version", "1, or absent")
            return raw, version
        try:
            return search_format_version(text, cls._object_name())
        except ValueError as exc:
            if source is not None and str(exc).startswith("invalid JSON"):
                raise ValueError(f"{source}: {exc}") from exc
            raise

    @classmethod
    def _parse_object(cls, text: str, *, source: Optional[Path] = None) -> dict:
        try:
            raw = json.loads(text)
        except json.JSONDecodeError as exc:
            where = f"{source}: " if source is not None else ""
            raise ValueError(f"{where}invalid JSON ({exc})") from exc
        if not isinstance(raw, dict):
            raise ModelError(cls._object_name(), "(root)", "object")
        return raw

    @classmethod
    def _construct_current(cls, raw: dict, version: int, *, sealed: bool) -> "Document":
        if type(version) is not int or version > cls.VERSION or (version != 0 and version != cls.VERSION):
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
    def _object_name(cls) -> str:
        return cls.__name__.lower()

    @classmethod
    def convert_0_to_1(cls, data: dict) -> dict:
        """Oldest step. Adds format_version 1 and changes no other field."""
        upgraded = dict(data)
        upgraded["format_version"] = cls.VERSION
        return upgraded

    @classmethod
    def _load(cls, raw: object, *, sealed: bool) -> "Document":
        converted = isinstance(raw, dict) and "format_version" not in raw
        document = cls._shape(raw, sealed=sealed)
        document = cls._upgrade(document)
        loaded = cls.model_validate(document)
        loaded._set_private("_dirty", False)
        loaded._set_private("_upgraded", converted)
        return loaded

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
        signed = self.model_dump().get("signed")
        return isinstance(signed, dict)

    def model_dump(self, **kwargs: object) -> dict:
        """Dump only the keys that were in the modern dict. Absent keys stay absent."""
        kwargs.setdefault("exclude_unset", True)
        dumped = super().model_dump(**kwargs)  # type: ignore[arg-type]
        for key in _PRIVATE:
            dumped.pop(key, None)
        if dumped.get("signed") is None:
            dumped.pop("signed", None)
        return dumped

    @property
    def upgraded(self) -> bool:
        return bool(self._get_private("_upgraded"))

    @property
    def dirty(self) -> bool:
        return bool(self._get_private("_dirty"))

    @property
    def load_path(self) -> Optional[Path]:
        return self._get_private("_load_path")

    def __setattr__(self, name: str, value: Any) -> None:
        if name.startswith("_") or name in {"upgraded", "dirty", "load_path"}:
            super().__setattr__(name, value)
            return
        super().__setattr__(name, value)
        if self._get_private("_loading"):
            return
        self._set_private("_dirty", True)
        if name != "signed" and "signed" in type(self).model_fields:
            if getattr(self, "signed", None) is not None:
                self._set_private("_loading", True)
                try:
                    super().__setattr__("signed", None)
                finally:
                    self._set_private("_loading", False)

    def save(self, path: Optional[Path] = None, ask: Optional[Callable[[dict], dict]] = None) -> str:
        """Write the newest format when dirty. An upgraded dirty save asks first.

        Returns wrote, unchanged, declined, or needs_ask. The caller does not
        infer that result from the file bytes.
        """
        global _SESSION_ACCEPT, _SESSION_DECLINE
        if not self._get_private("_dirty"):
            return self.SAVE_UNCHANGED
        if self._get_private("_upgraded"):
            if _SESSION_DECLINE:
                _LOG.warning("upgrade save declined for this process; file not written")
                return self.SAVE_DECLINED
            if not _SESSION_ACCEPT:
                callback = ask if ask is not None else _ASK
                if callback is None:
                    return self.SAVE_NEEDS_ASK
                dialog = {
                    "recommend_upgrade": True,
                    "can_revert": self._get_private("_load_path") is not None,
                }
                answer = callback(dialog) or {}
                if answer.get("stop_asking") and answer.get("upgrade"):
                    _SESSION_ACCEPT = True
                elif answer.get("stop_asking") and not answer.get("upgrade"):
                    _SESSION_DECLINE = True
                    _LOG.warning("upgrade save declined for this process; file not written")
                if not answer.get("upgrade"):
                    load_path = self._get_private("_load_path")
                    if answer.get("revert") and load_path is not None:
                        restored = type(self).from_file(load_path)
                        self._restore(restored)
                    if answer.get("upgrade") is False or answer.get("revert"):
                        return self.SAVE_DECLINED
                    return self.SAVE_NEEDS_ASK
        target = Path(path) if path is not None else self._get_private("_load_path")
        if target is None:
            raise ModelError(self._object_name(), "path", "the disk path given by the caller")
        payload = self.model_dump()
        payload["format_version"] = self.VERSION
        if payload.get("signed") is None:
            payload.pop("signed", None)
        write_document(target, payload)
        self._set_private("_load_path", target)
        self._set_private("_dirty", False)
        self._set_private("_upgraded", False)
        return self.SAVE_WROTE

    def apply_mapping(self, document: dict, *, signed_aware: bool = False) -> bool:
        """Copy caller fields onto this loaded document. False when nothing changed."""
        incoming = {key: value for key, value in document.items() if key != "format_version"}
        current = {key: value for key, value in self.model_dump().items() if key != "format_version"}
        if current == incoming:
            return False
        saved_signed = current.get("signed")
        extra = getattr(self, "__pydantic_extra__", None)
        for name in list(current):
            if name == "format_version" or name in incoming:
                continue
            if signed_aware and name == "signed":
                continue
            if extra is not None and name in extra:
                extra.pop(name, None)
                self.__dict__.pop(name, None)
                self._set_private("_dirty", True)
            elif name in type(self).model_fields:
                setattr(self, name, None)
                self.model_fields_set.discard(name)
        for name, value in incoming.items():
            if name == "format_version" or (signed_aware and name == "signed"):
                continue
            setattr(self, name, value)
        if signed_aware:
            incoming_signed = incoming.get("signed")
            if incoming_signed is not None and incoming_signed != saved_signed:
                self.signed = incoming_signed
            elif getattr(self, "signed", None) is not None:
                self.signed = None
                self.model_fields_set.discard("signed")
        self._set_private("_dirty", True)
        return True

    @classmethod
    def write_mapping(
        cls,
        path: Path,
        shaped: dict,
        *,
        ask: Optional[Callable[[dict], dict]] = None,
        loader: Optional[Callable[[], "Document"]] = None,
        signed_aware: bool = False,
    ) -> str:
        """Load or create this class, apply the shaped dict, and save through the model."""
        path = Path(path)
        if path.is_file():
            model = loader() if loader is not None else cls.from_file(path)
            if not model.apply_mapping(shaped, signed_aware=signed_aware):
                return cls.SAVE_UNCHANGED
            return model.save(ask=ask)
        model = cls.model_validate(shaped)
        model._set_private("_dirty", True)
        model._set_private("_upgraded", False)
        path.parent.mkdir(parents=True, exist_ok=True)
        return model.save(path)

    @classmethod
    def write_created(cls, path: Path, shaped: dict) -> str:
        """Write a new document in the current format, replacing any copied file."""
        model = cls.model_validate(shaped)
        model._set_private("_dirty", True)
        model._set_private("_upgraded", False)
        return model.save(Path(path))

    def _restore(self, other: "Document") -> None:
        self._set_private("_loading", True)
        try:
            wanted = other.model_dump()
            extra = getattr(self, "__pydantic_extra__", None)
            if extra is not None:
                for name in list(extra):
                    if name not in wanted:
                        extra.pop(name, None)
                        self.__dict__.pop(name, None)
            for name in type(self).model_fields:
                if name in wanted:
                    super().__setattr__(name, wanted[name])
                elif name in self.model_fields_set:
                    field = type(self).model_fields[name]
                    super().__setattr__(name, field.get_default(call_default_factory=True))
                    self.model_fields_set.discard(name)
            for name, value in wanted.items():
                if name not in type(self).model_fields:
                    super().__setattr__(name, value)
            self._set_private("_upgraded", other._get_private("_upgraded"))
            self._set_private("_dirty", other._get_private("_dirty"))
            self._set_private("_load_path", other._get_private("_load_path"))
        finally:
            self._set_private("_loading", False)
