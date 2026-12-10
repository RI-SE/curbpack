from __future__ import annotations

import re

from .models import FileDiff, Line

_HUNK_HEADER_RE = re.compile(
    r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@(?:[ \t].*)?$"
)
_BINARY_PATCH_BLOCK_RE = re.compile(r"^(?:literal|delta) \d+$")
_BASE85_CHARS = frozenset(
    "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%&()*+-;<=>?@^_`{|}~"
)
_BASE85_LEN_CHARS = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
)

_C_SIMPLE_ESCAPES: dict[str, int] = {
    "a": 0x07,
    "b": 0x08,
    "t": 0x09,
    "n": 0x0A,
    "v": 0x0B,
    "f": 0x0C,
    "r": 0x0D,
    '"': ord('"'),
    "\\": ord("\\"),
}

_GIT_SINGLE_LINE_METADATA_PREFIXES: tuple[str, ...] = (
    "old mode ",
    "new mode ",
    "similarity index ",
    "dissimilarity index ",
    "index ",
)


def _scan_quoted_end(text: str, start: int) -> int:
    """Return index of the closing double quote for a C-quoted string starting at `start`."""
    if start >= len(text) or text[start] != '"':
        raise ValueError("Expected opening quote in Git path")
    i = start + 1
    while i < len(text):
        ch = text[i]
        if ch == "\\":
            i += 2
            continue
        if ch == '"':
            return i
        i += 1
    raise ValueError(f"Unterminated quoted path: {text[start:]!r}")


def _unquote_git_path(raw: str) -> str:
    """Decode a Git C-quoted path (including UTF-8 octal escapes) or return unquoted text."""
    if not raw.startswith('"'):
        return raw
    if len(raw) < 2 or not raw.endswith('"'):
        raise ValueError(f"Unterminated quoted path: {raw!r}")

    buf = bytearray()
    i = 1
    end = len(raw) - 1
    while i < end:
        ch = raw[i]
        if ch == '"':
            raise ValueError(f"Unescaped quote inside quoted path: {raw!r}")
        if ch != "\\":
            buf.extend(ch.encode("utf-8"))
            i += 1
            continue

        i += 1
        if i >= end:
            raise ValueError(f"Trailing backslash in quoted path: {raw!r}")
        esc = raw[i]
        if esc in _C_SIMPLE_ESCAPES:
            buf.append(_C_SIMPLE_ESCAPES[esc])
            i += 1
        elif esc in "01234567":
            if i + 2 >= end:
                raise ValueError(f"Truncated octal escape in quoted path: {raw!r}")
            oct_digits = raw[i : i + 3]
            if any(d not in "01234567" for d in oct_digits):
                raise ValueError(f"Invalid octal escape in quoted path: {raw!r}")
            value = int(oct_digits, 8)
            if value > 255:
                raise ValueError(f"Octal escape out of byte range in quoted path: {raw!r}")
            buf.append(value)
            i += 3
        else:
            raise ValueError(f"Invalid escape sequence '\\{esc}' in quoted path: {raw!r}")

    try:
        return buf.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"Invalid UTF-8 byte sequence in quoted path: {raw!r}") from exc


def _split_git_diff_paths(rest: str) -> tuple[str, str]:
    """Split the `<old> <new>` payload of a `diff --git ` header into two raw path tokens."""
    if not rest:
        raise ValueError("Empty path specification in 'diff --git' header")

    if rest.startswith('"'):
        end_idx = _scan_quoted_end(rest, 0)
        raw_old = rest[: end_idx + 1]
        if end_idx + 1 >= len(rest) or rest[end_idx + 1] != " ":
            raise ValueError(f"Missing second path in 'diff --git' header: {rest!r}")
        rem = rest[end_idx + 2 :]
        if not rem:
            raise ValueError(f"Empty second path in 'diff --git' header: {rest!r}")
        if rem.startswith('"'):
            end_new = _scan_quoted_end(rem, 0)
            if end_new != len(rem) - 1:
                raise ValueError(f"Trailing characters in 'diff --git' header: {rest!r}")
        return raw_old, rem

    if rest.endswith('"'):
        quote_sep = rest.find(' "')
        if quote_sep == -1:
            raise ValueError(f"Malformed quoted path in 'diff --git' header: {rest!r}")
        raw_old = rest[:quote_sep]
        raw_new = rest[quote_sep + 1 :]
        if not raw_old:
            raise ValueError(f"Empty first path in 'diff --git' header: {rest!r}")
        end_new = _scan_quoted_end(raw_new, 0)
        if end_new != len(raw_new) - 1:
            raise ValueError(f"Malformed second quoted path in 'diff --git' header: {rest!r}")
        return raw_old, raw_new

    # Neither path is quoted. Check symmetric `a/<P> b/<P>` first so spaces and
    # literal ` b/` substrings inside identical paths parse unambiguously.
    if (len(rest) - 1) % 2 == 0:
        mid = (len(rest) - 1) // 2
        if rest[mid] == " ":
            left = rest[:mid]
            right = rest[mid + 1 :]
            if left.startswith("a/") and right.startswith("b/") and left[2:] == right[2:]:
                return left, right
            if left == right and left:
                return left, right

    if rest.startswith("a/"):
        sep = rest.find(" b/", 2)
        if sep != -1:
            return rest[:sep], rest[sep + 1 :]

    if rest.count(" ") == 1:
        left, right = rest.split(" ", 1)
        if left and right:
            return left, right

    raise ValueError(f"Malformed 'diff --git' header: {rest!r}")


def _parse_git_diff_header(line: str) -> tuple[str, str, bool]:
    rest = line[len("diff --git ") :]
    raw_old, raw_new = _split_git_diff_paths(rest)
    old_unquoted = _unquote_git_path(raw_old)
    new_unquoted = _unquote_git_path(raw_new)
    if not old_unquoted or not new_unquoted:
        raise ValueError(f"Empty path in 'diff --git' header: {line!r}")

    if old_unquoted.startswith("a/") and new_unquoted.startswith("b/"):
        old_stripped = old_unquoted[2:]
        new_stripped = new_unquoted[2:]
        if not old_stripped or not new_stripped:
            raise ValueError(f"Empty path after prefix in 'diff --git' header: {line!r}")
        return old_stripped, new_stripped, True
    return old_unquoted, new_unquoted, False


def _parse_unified_header_path(line: str, prefix: str) -> str | None:
    """Parse a `--- ` or `+++ ` header line, returning None for `/dev/null`."""
    raw = line[len(prefix) :]
    if not raw:
        raise ValueError(f"Missing path in {prefix.strip()!r} header")

    if raw.startswith('"'):
        end_idx = _scan_quoted_end(raw, 0)
        token = raw[: end_idx + 1]
        trailing = raw[end_idx + 1 :]
        if trailing and not trailing.startswith("\t"):
            raise ValueError(f"Unexpected trailing text in header: {line!r}")
        path = _unquote_git_path(token)
    else:
        path = raw.split("\t", 1)[0]

    if not path:
        raise ValueError(f"Empty path in {prefix.strip()!r} header")
    if path == "/dev/null":
        return None
    return path


def _strip_ab_prefix_pair(
    old_path: str | None,
    new_path: str | None,
    *,
    force_git_ab: bool | None,
) -> tuple[str | None, str | None]:
    if force_git_ab is True:
        if old_path is not None and old_path.startswith("a/"):
            old_path = old_path[2:]
        if new_path is not None and new_path.startswith("b/"):
            new_path = new_path[2:]
        return old_path, new_path
    if force_git_ab is False:
        return old_path, new_path

    # Plain unified diff heuristic: only strip standard a/ and b/ prefixes when consistent.
    if old_path is not None and new_path is not None:
        if old_path.startswith("a/") and new_path.startswith("b/"):
            return old_path[2:], new_path[2:]
        return old_path, new_path
    if old_path is None and new_path is not None and new_path.startswith("b/"):
        return None, new_path[2:]
    if new_path is None and old_path is not None and old_path.startswith("a/"):
        return old_path[2:], None
    return old_path, new_path


def _parse_binary_differ_line(
    line: str, *, force_git_ab: bool | None
) -> tuple[str | None, str | None]:
    if line.startswith("Binary files ") and line.endswith(" differ"):
        body = line[len("Binary files ") : -len(" differ")]
    elif line.startswith("Files ") and line.endswith(" differ"):
        body = line[len("Files ") : -len(" differ")]
    else:
        raise ValueError(f"Invalid binary diff marker: {line!r}")

    if body.startswith('"'):
        end_old = _scan_quoted_end(body, 0)
        raw_old = body[: end_old + 1]
        if not body[end_old + 1 :].startswith(" and "):
            raise ValueError(f"Malformed binary diff marker: {line!r}")
        raw_new = body[end_old + 6 :]
        if raw_new.startswith('"') and _scan_quoted_end(raw_new, 0) != len(raw_new) - 1:
            raise ValueError(f"Malformed binary diff marker: {line!r}")
    elif body.endswith('"'):
        sep = body.find(' and "')
        if sep == -1:
            raise ValueError(f"Malformed binary diff marker: {line!r}")
        raw_old = body[:sep]
        raw_new = body[sep + 5 :]
        if _scan_quoted_end(raw_new, 0) != len(raw_new) - 1:
            raise ValueError(f"Malformed binary diff marker: {line!r}")
    else:
        raw_old, raw_new = _split_unquoted_binary_paths(body, line)

    old_unq = _unquote_git_path(raw_old)
    new_unq = _unquote_git_path(raw_new)
    old_p = None if old_unq == "/dev/null" else old_unq
    new_p = None if new_unq == "/dev/null" else new_unq
    if old_p is None and new_p is None:
        raise ValueError(f"Both paths cannot be /dev/null in binary diff marker: {line!r}")
    if old_p == "" or new_p == "":
        raise ValueError(f"Empty path in binary diff marker: {line!r}")
    return _strip_ab_prefix_pair(old_p, new_p, force_git_ab=force_git_ab)


def _split_unquoted_binary_paths(body: str, full_line: str) -> tuple[str, str]:
    if body.startswith("/dev/null and "):
        return "/dev/null", body[len("/dev/null and ") :]
    if body.endswith(" and /dev/null"):
        return body[: -len(" and /dev/null")], "/dev/null"

    # Symmetric `a/<P> and b/<P>`
    if (len(body) - 5) % 2 == 0:
        mid = (len(body) - 5) // 2
        if mid > 0 and body[mid : mid + 5] == " and ":
            left = body[:mid]
            right = body[mid + 5 :]
            if left.startswith("a/") and right.startswith("b/") and left[2:] == right[2:]:
                return left, right
            if left == right and left:
                return left, right

    if body.startswith("a/"):
        sep = body.find(" and b/", 2)
        if sep != -1:
            return body[:sep], body[sep + 5 :]

    if body.count(" and ") == 1:
        left, right = body.split(" and ", 1)
        if left and right:
            return left, right

    raise ValueError(f"Malformed binary diff marker: {full_line!r}")


def _is_valid_base85_line(line: str) -> bool:
    if not line:
        return False
    if line[0] not in _BASE85_LEN_CHARS:
        return False
    return all(ch in _BASE85_CHARS for ch in line)


def _consume_git_binary_patch(raw_lines: list[str], idx: int) -> int:
    """Consume payload lines following a `GIT binary patch` header."""
    n = len(raw_lines)
    saw_block = False
    in_block = False
    while idx < n:
        line = raw_lines[idx]
        if line.startswith("diff --git "):
            break
        if line == "":
            in_block = False
            idx += 1
            continue
        if _BINARY_PATCH_BLOCK_RE.match(line):
            saw_block = True
            in_block = True
            idx += 1
            continue
        if in_block and _is_valid_base85_line(line):
            idx += 1
            continue
        raise ValueError(f"Malformed line in GIT binary patch at line {idx + 1}: {line!r}")

    if not saw_block:
        raise ValueError("Truncated GIT binary patch with no literal/delta payload")
    return idx


def _parse_hunks(raw_lines: list[str], idx: int, target_lines: list[Line]) -> int:
    """Parse one or more strict unified-diff hunks starting at `idx`."""
    n = len(raw_lines)
    hunk_count = 0

    while idx < n and raw_lines[idx].startswith("@@"):
        header = raw_lines[idx]
        match = _HUNK_HEADER_RE.match(header)
        if not match:
            raise ValueError(f"Malformed hunk header at line {idx + 1}: {header!r}")

        old_start = int(match.group(1))
        old_count = int(match.group(2)) if match.group(2) is not None else 1
        new_start = int(match.group(3))
        new_count = int(match.group(4)) if match.group(4) is not None else 1

        if old_count == 0 and new_count == 0:
            raise ValueError(f"Empty hunk with zero counts at line {idx + 1}: {header!r}")
        if old_count > 0 and old_start == 0:
            raise ValueError(f"Invalid old start line 0 for non-empty hunk at line {idx + 1}")
        if new_count > 0 and new_start == 0:
            raise ValueError(f"Invalid new start line 0 for non-empty hunk at line {idx + 1}")

        idx += 1
        hunk_count += 1
        rem_old = old_count
        rem_new = new_count
        old_cur = old_start
        new_cur = new_start
        can_take_no_newline = False

        while rem_old > 0 or rem_new > 0:
            if idx >= n:
                raise ValueError(
                    f"Unexpected end of diff inside hunk {header!r} "
                    f"(remaining old={rem_old}, new={rem_new})"
                )
            line = raw_lines[idx]
            if not line:
                raise ValueError(f"Unexpected empty line inside hunk at line {idx + 1}")

            prefix = line[0]
            if prefix == " ":
                if rem_old <= 0 or rem_new <= 0:
                    raise ValueError(f"Hunk context overflow at line {idx + 1}")
                target_lines.append(Line(" ", line[1:], old_cur, new_cur))
                old_cur += 1
                new_cur += 1
                rem_old -= 1
                rem_new -= 1
                can_take_no_newline = True
            elif prefix == "-":
                if rem_old <= 0:
                    raise ValueError(f"Hunk deletion overflow at line {idx + 1}")
                target_lines.append(Line("-", line[1:], old_cur, None))
                old_cur += 1
                rem_old -= 1
                can_take_no_newline = True
            elif prefix == "+":
                if rem_new <= 0:
                    raise ValueError(f"Hunk addition overflow at line {idx + 1}")
                target_lines.append(Line("+", line[1:], None, new_cur))
                new_cur += 1
                rem_new -= 1
                can_take_no_newline = True
            elif line.startswith("\\ "):
                if not can_take_no_newline:
                    raise ValueError(f"Unexpected no-newline marker at line {idx + 1}: {line!r}")
                can_take_no_newline = False
            else:
                raise ValueError(f"Invalid hunk line prefix at line {idx + 1}: {line!r}")
            idx += 1

        # A trailing `\ No newline at end of file` marker may immediately follow the last line.
        if idx < n and raw_lines[idx].startswith("\\ "):
            if not can_take_no_newline:
                raise ValueError(f"Unexpected no-newline marker at line {idx + 1}")
            idx += 1

    if hunk_count == 0:
        raise ValueError(f"Expected hunk header at line {idx + 1}")
    return idx


def _parse_git_file(raw_lines: list[str], idx: int) -> tuple[FileDiff, int]:
    n = len(raw_lines)
    header_line = raw_lines[idx]
    old_path, new_path, has_ab_prefix = _parse_git_diff_header(header_line)
    metadata: list[str] = [header_line]
    lines: list[Line] = []
    binary = False
    is_new_file = False
    is_deleted_file = False
    saw_extra_header = False
    idx += 1

    while idx < n:
        line = raw_lines[idx]
        if line.startswith("diff --git "):
            break
        if line.startswith("new file mode "):
            is_new_file = True
            old_path = None
            metadata.append(line)
            saw_extra_header = True
            idx += 1
            continue
        if line.startswith("deleted file mode "):
            is_deleted_file = True
            new_path = None
            metadata.append(line)
            saw_extra_header = True
            idx += 1
            continue
        if line.startswith("rename from "):
            old_path = _unquote_git_path(line[len("rename from ") :])
            if not old_path:
                raise ValueError(f"Empty path in 'rename from' at line {idx + 1}")
            metadata.append(line)
            saw_extra_header = True
            idx += 1
            continue
        if line.startswith("rename to "):
            new_path = _unquote_git_path(line[len("rename to ") :])
            if not new_path:
                raise ValueError(f"Empty path in 'rename to' at line {idx + 1}")
            metadata.append(line)
            saw_extra_header = True
            idx += 1
            continue
        if line.startswith("copy from "):
            old_path = _unquote_git_path(line[len("copy from ") :])
            if not old_path:
                raise ValueError(f"Empty path in 'copy from' at line {idx + 1}")
            metadata.append(line)
            saw_extra_header = True
            idx += 1
            continue
        if line.startswith("copy to "):
            new_path = _unquote_git_path(line[len("copy to ") :])
            if not new_path:
                raise ValueError(f"Empty path in 'copy to' at line {idx + 1}")
            metadata.append(line)
            saw_extra_header = True
            idx += 1
            continue
        if any(line.startswith(p) for p in _GIT_SINGLE_LINE_METADATA_PREFIXES):
            metadata.append(line)
            saw_extra_header = True
            idx += 1
            continue
        if (line.startswith("Binary files ") or line.startswith("Files ")) and line.endswith(
            " differ"
        ):
            binary = True
            saw_extra_header = True
            metadata.append(line)
            bin_old, bin_new = _parse_binary_differ_line(line, force_git_ab=has_ab_prefix)
            if bin_old is None or is_new_file:
                old_path = None
            elif old_path is None:
                old_path = bin_old
            if bin_new is None or is_deleted_file:
                new_path = None
            elif new_path is None:
                new_path = bin_new
            idx += 1
            break
        if line == "GIT binary patch":
            binary = True
            saw_extra_header = True
            metadata.append(line)
            idx = _consume_git_binary_patch(raw_lines, idx + 1)
            break
        if line.startswith("--- "):
            if idx + 1 >= n or not raw_lines[idx + 1].startswith("+++ "):
                raise ValueError(f"Missing '+++ ' header after '--- ' at line {idx + 1}")
            minus_line = line
            plus_line = raw_lines[idx + 1]
            metadata.append(minus_line)
            metadata.append(plus_line)
            saw_extra_header = True
            parsed_old = _parse_unified_header_path(minus_line, "--- ")
            parsed_new = _parse_unified_header_path(plus_line, "+++ ")
            if parsed_old is None and parsed_new is None:
                raise ValueError(f"Both '---' and '+++' cannot be /dev/null at line {idx + 1}")
            old_path, new_path = _strip_ab_prefix_pair(
                parsed_old, parsed_new, force_git_ab=has_ab_prefix
            )
            idx = _parse_hunks(raw_lines, idx + 2, lines)
            break
        raise ValueError(f"Unexpected line in git diff header at line {idx + 1}: {line!r}")

    if not saw_extra_header:
        raise ValueError(f"Truncated 'diff --git' section with no metadata or hunks: {header_line!r}")

    return (
        FileDiff(
            old_path=old_path,
            new_path=new_path,
            binary=binary,
            lines=lines,
            metadata=metadata,
        ),
        idx,
    )


def _parse_plain_unified_file(raw_lines: list[str], idx: int) -> tuple[FileDiff, int]:
    n = len(raw_lines)
    minus_line = raw_lines[idx]
    if idx + 1 >= n or not raw_lines[idx + 1].startswith("+++ "):
        raise ValueError(f"Missing '+++ ' header after '--- ' at line {idx + 1}")
    plus_line = raw_lines[idx + 1]

    parsed_old = _parse_unified_header_path(minus_line, "--- ")
    parsed_new = _parse_unified_header_path(plus_line, "+++ ")
    if parsed_old is None and parsed_new is None:
        raise ValueError(f"Both '---' and '+++' cannot be /dev/null at line {idx + 1}")
    old_path, new_path = _strip_ab_prefix_pair(parsed_old, parsed_new, force_git_ab=None)

    lines: list[Line] = []
    next_idx = _parse_hunks(raw_lines, idx + 2, lines)
    return (
        FileDiff(
            old_path=old_path,
            new_path=new_path,
            binary=False,
            lines=lines,
            metadata=[minus_line, plus_line],
        ),
        next_idx,
    )


def parse_diff(text: str) -> list[FileDiff]:
    """Parse unified diff text (Git extended or plain unified format) into FileDiff objects."""
    if not isinstance(text, str):
        raise ValueError("diff text must be a string")
    if not text or not text.strip():
        return []

    normalized = text.replace("\r\n", "\n")
    if normalized.endswith("\n"):
        normalized = normalized[:-1]
    raw_lines = normalized.split("\n")

    files: list[FileDiff] = []
    idx = 0
    n = len(raw_lines)

    while idx < n:
        line = raw_lines[idx]
        if line.startswith("diff --git "):
            file_diff, idx = _parse_git_file(raw_lines, idx)
            files.append(file_diff)
        elif line.startswith("--- "):
            file_diff, idx = _parse_plain_unified_file(raw_lines, idx)
            files.append(file_diff)
        elif (line.startswith("Binary files ") or line.startswith("Files ")) and line.endswith(
            " differ"
        ):
            old_path, new_path = _parse_binary_differ_line(line, force_git_ab=None)
            files.append(
                FileDiff(
                    old_path=old_path,
                    new_path=new_path,
                    binary=True,
                    lines=[],
                    metadata=[line],
                )
            )
            idx += 1
        else:
            raise ValueError(f"Unexpected diff content at line {idx + 1}: {line!r}")

    return files
