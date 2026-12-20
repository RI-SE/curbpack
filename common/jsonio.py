"""Pretty JSON on disk. Digests use `canonical.canonical_json`, not these bytes."""

from __future__ import annotations

import json
import os
import secrets
import time
from pathlib import Path

# Saved JSON and pack members larger than this are refused before parse.
MAX_JSON_FILE_BYTES = 1_048_576


def refuse_oversized_file(path: Path) -> None:
    """Raise ValueError when the file is larger than 1 MiB. Does not read the file."""
    if path.stat().st_size > MAX_JSON_FILE_BYTES:
        raise ValueError(f"{path}: file larger than 1 MiB")


def dump_text(obj: object) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2) + "\n"


def _sorted_nested(value: object) -> object:
    if isinstance(value, dict):
        return {key: _sorted_nested(value[key]) for key in sorted(value)}
    if isinstance(value, list):
        return [_sorted_nested(item) for item in value]
    return value


def dump_document_text(obj: dict) -> str:
    """Pretty JSON with format_version first. Remaining keys stay sorted."""
    ordered = {}
    if "format_version" in obj:
        ordered["format_version"] = _sorted_nested(obj["format_version"])
    for key in sorted(key for key in obj if key != "format_version"):
        ordered[key] = _sorted_nested(obj[key])
    return json.dumps(ordered, ensure_ascii=False, indent=2) + "\n"


def write_json(path: Path, obj: object) -> None:
    """Replace the file in one step so a reader never sees a half-written document.

    The temporary file is created with the directory's own permissions. mkstemp's
    owner-only mode stays unreadable on the Windows CI runner after the replace.
    """
    _write_text(path, dump_text(obj))


def write_document(path: Path, obj: dict) -> None:
    """Write a saved document with format_version as the first key."""
    _write_text(path, dump_document_text(obj))


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{secrets.token_hex(4)}.tmp")
    try:
        with temporary.open("w", encoding="utf-8") as handle:
            handle.write(text)
        _replace(temporary, path)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise


def _replace(temporary: Path, path: Path) -> None:
    """Retry when Windows still has the destination open for a poll."""
    denied: PermissionError | None = None
    for _ in range(8):
        try:
            os.replace(temporary, path)
            return
        except PermissionError as exc:
            denied = exc
            time.sleep(0.01)
    assert denied is not None
    raise denied


def read_json(path: Path) -> object:
    denied: PermissionError | None = None
    for _ in range(8):
        try:
            refuse_oversized_file(path)
            text = path.read_text(encoding="utf-8")
        except FileNotFoundError:
            raise
        except PermissionError as exc:
            # A replace in progress on Windows denies the reader for a moment.
            denied = exc
            time.sleep(0.01)
            continue
        try:
            return json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}: invalid JSON ({exc})") from exc
    assert denied is not None
    raise denied
