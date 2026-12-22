"""Temporary whole-file search for format_version.

Used only when the first 32 bytes do not contain the key. A later story
removes this module. Document.from_file and Document.from_json are the callers.
"""

from __future__ import annotations

import json

from common.errors import ModelError


def stored_version_expected(current: int) -> str:
    """Rejection text for a stored version this class cannot read."""
    if current <= 1:
        return "1, or absent"
    allowed = ", ".join(str(version) for version in range(1, current + 1))
    return f"{allowed}, or absent"


def search_format_version(
    text: str, object_name: str = "document", *, current: int = 1
) -> tuple[dict, int]:
    """Parse the bounded file and return the object and its stored version.

    A missing key is version 0. A present value that is not an integer, or
    that this class cannot read, is rejected. This does not convert and does
    not write.
    """
    try:
        raw = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON ({exc})") from exc
    if not isinstance(raw, dict):
        raise ModelError(object_name, "(root)", "object")
    if "format_version" not in raw:
        return raw, 0
    value = raw["format_version"]
    expected = stored_version_expected(current)
    if type(value) is not int or value < 1 or value > current:
        raise ModelError(object_name, "format_version", expected)
    return raw, value
