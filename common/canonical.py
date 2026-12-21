"""Canonical JSON and the pack directory digest.

`packs2.md` §2.6 says "canonical JSON" and "each file's bytes hashed, then
combine" without naming the serializer. PoC2 uses one rule, here, so every
digest in this process is the same bytes:

- objects: UTF-8 JSON, keys sorted, no insignificant whitespace
- version digest: SHA-256 hex of that JSON with `signed` removed. `format_version`
  stays when it is present.
- pack directory digest: SHA-256 hex of sorted relative paths, each followed by
  the SHA-256 hex of that file's bytes. `pack.json` is included with
  `signed.signature` cleared to an empty string and then re-encoded with the
  same canonical JSON. `format_version` stays in that JSON when the file has it.
  Every other file is hashed as its raw bytes. Every file is included, including
  dotfiles.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from common.jsonio import refuse_oversized_file


def canonical_json(obj: object) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def as_dict(obj: object) -> dict:
    """Dict view of a saved document. Accepts a plain dict or a Pydantic model."""
    if isinstance(obj, dict):
        return obj
    dump = getattr(obj, "model_dump", None)
    if callable(dump):
        return dump()
    raise TypeError(f"document must be a dict or model, got {type(obj).__name__}")


def without_signed(obj: object) -> dict:
    data = as_dict(obj)
    return {key: value for key, value in data.items() if key != "signed"}


def without_format_version(obj: object) -> dict:
    data = as_dict(obj)
    if "format_version" not in data:
        return data
    return {key: value for key, value in data.items() if key != "format_version"}


def version_digest(obj: object) -> str:
    payload = canonical_json(without_signed(obj)).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def pack_json_bytes_for_digest(doc: dict) -> bytes:
    signed = doc.get("signed")
    if isinstance(signed, dict):
        cleared = dict(doc)
        cleared_signed = dict(signed)
        cleared_signed["signature"] = ""
        cleared["signed"] = cleared_signed
        doc = cleared
    return canonical_json(doc).encode("utf-8")


def pack_directory_digest(root: Path, pack_document: dict | None = None) -> str:
    rows: list[str] = []
    files = [path for path in root.rglob("*") if path.is_file()]
    for path in sorted(files, key=lambda item: item.relative_to(root).as_posix()):
        rel = path.relative_to(root).as_posix()
        if rel == "pack.json":
            if pack_document is None:
                refuse_oversized_file(path)
                doc = json.loads(path.read_text(encoding="utf-8"))
            else:
                doc = pack_document
            data = pack_json_bytes_for_digest(doc)
        else:
            refuse_oversized_file(path)
            data = path.read_bytes()
        rows.append(f"{rel}\n{_sha256(data)}\n")
    return _sha256("".join(rows).encode("utf-8"))
