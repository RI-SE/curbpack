from __future__ import annotations

from functools import lru_cache
import posixpath
import re
from typing import Any, Iterator, Protocol, Sequence

MAX_EVIDENCE_ITEMS = 20


class LineProto(Protocol):
    kind: str
    text: str
    old_lineno: int | None
    new_lineno: int | None


class FileDiffProto(Protocol):
    old_path: str | None
    new_path: str | None
    binary: bool
    lines: Sequence[LineProto]
    metadata: Sequence[str]
    old_source: str | None
    new_source: str | None
    limitations: list[str]


def normalize_match_path(path: str) -> str:
    """Normalize a diff path for matching without stripping leading dotfiles."""
    norm = path.replace("\\", "/")
    while norm.startswith("./"):
        norm = norm[2:]
    return norm


def path_basename(path: str) -> str:
    return posixpath.basename(normalize_match_path(path))


def path_dirname(path: str) -> str:
    return posixpath.dirname(normalize_match_path(path))


@lru_cache(maxsize=512)
def _compile_glob(pattern: str) -> tuple[re.Pattern[str], bool]:
    norm = normalize_match_path(pattern.strip())
    if norm.endswith("/") and norm != "/":
        norm = norm + "**"
    has_slash = "/" in norm

    i = 0
    n = len(norm)
    parts: list[str] = ["^"]
    while i < n:
        ch = norm[i]
        if ch == "*":
            if i + 1 < n and norm[i + 1] == "*":
                # Collapse consecutive stars.
                while i + 1 < n and norm[i + 1] == "*":
                    i += 1
                if i + 1 < n and norm[i + 1] == "/":
                    parts.append("(?:.*/)?")
                    i += 2
                    continue
                parts.append(".*")
            else:
                parts.append("[^/]*")
        elif ch == "?":
            parts.append("[^/]")
        elif ch == "[":
            j = i + 1
            if j < n and norm[j] in ("!", "^"):
                j += 1
            if j < n and norm[j] == "]":
                j += 1
            while j < n and norm[j] != "]":
                j += 1
            if j >= n:
                parts.append(re.escape(ch))
            else:
                content = norm[i + 1 : j]
                if content.startswith("!"):
                    content = "^" + content[1:]
                elif content.startswith("^"):
                    content = "\\" + content
                parts.append(f"[{content}]")
                i = j
        else:
            parts.append(re.escape(ch))
        i += 1
    parts.append("$")
    return re.compile("".join(parts)), has_slash


def match_glob(path: str, pattern: str) -> bool:
    """Match a POSIX path against a glob pattern supporting ** and trailing /."""
    if not pattern or not pattern.strip():
        return False
    norm_path = normalize_match_path(path)
    regex, has_slash = _compile_glob(pattern)
    if regex.match(norm_path):
        return True
    if not has_slash:
        return bool(regex.match(posixpath.basename(norm_path)))
    return False


def make_evidence(
    file_path: str,
    line: int | None,
    change: str,
    detail: str,
) -> dict[str, Any]:
    return {
        "file": file_path,
        "line": line,
        "change": change,
        "detail": detail,
    }


def line_evidence(
    file_diff: FileDiffProto,
    line: LineProto,
    detail: str,
) -> dict[str, Any]:
    """Construct side-correct exact evidence from a single diff line."""
    if line.kind == "-":
        file_path = (
            file_diff.old_path
            if file_diff.old_path is not None
            else (file_diff.new_path or "")
        )
        lineno = line.old_lineno
    elif line.kind == "+":
        file_path = (
            file_diff.new_path
            if file_diff.new_path is not None
            else (file_diff.old_path or "")
        )
        lineno = line.new_lineno
    else:
        file_path = (
            file_diff.new_path
            if file_diff.new_path is not None
            else (file_diff.old_path or "")
        )
        lineno = line.new_lineno if line.new_lineno is not None else line.old_lineno
    return make_evidence(file_path, lineno, f"{line.kind}{line.text}", detail)


def file_level_evidence(
    file_diff: FileDiffProto,
    detail: str,
    *,
    preferred_side: str | None = None,
) -> dict[str, Any]:
    """Construct side-correct evidence for binary, empty, or rename-only diffs."""
    if preferred_side == "old" and file_diff.old_path is not None:
        file_path = file_diff.old_path
    elif preferred_side == "new" and file_diff.new_path is not None:
        file_path = file_diff.new_path
    elif file_diff.new_path is not None:
        file_path = file_diff.new_path
    else:
        file_path = file_diff.old_path or ""

    change = _select_metadata_change(file_diff, file_path)
    return make_evidence(file_path, None, change, detail)


def _select_metadata_change(file_diff: FileDiffProto, fallback_path: str) -> str:
    priority_prefixes = (
        "Binary files ",
        "GIT binary patch",
        "rename from ",
        "rename to ",
        "copy from ",
        "deleted file mode ",
        "new file mode ",
        "new mode ",
        "old mode ",
        "diff --git ",
    )
    for prefix in priority_prefixes:
        for meta in file_diff.metadata:
            if meta.startswith(prefix):
                return meta
    if file_diff.metadata:
        return file_diff.metadata[0]
    if file_diff.old_path is None and file_diff.new_path is not None:
        return f"new file {file_diff.new_path}"
    if file_diff.new_path is None and file_diff.old_path is not None:
        return f"deleted file {file_diff.old_path}"
    if (
        file_diff.old_path is not None
        and file_diff.new_path is not None
        and file_diff.old_path != file_diff.new_path
    ):
        return f"rename {file_diff.old_path} -> {file_diff.new_path}"
    return f"changed file {fallback_path}"


def collect_changed_line_evidence(
    file_diff: FileDiffProto,
    detail: str,
    *,
    max_items: int = 10,
    preferred_side: str | None = None,
) -> list[dict[str, Any]]:
    """Collect side-correct evidence from changed lines, with file-level fallback."""
    changed = [ln for ln in file_diff.lines if ln.kind in ("+", "-")]
    non_blank = [ln for ln in changed if ln.text.strip()]
    chosen = non_blank if non_blank else changed
    if chosen:
        return [line_evidence(file_diff, ln, detail) for ln in chosen[:max_items]]
    return [file_level_evidence(file_diff, detail, preferred_side=preferred_side)]


def make_finding(
    *,
    finding_id: str,
    category: str,
    severity: str,
    detection: str,
    title: str,
    evidence: list[dict[str, Any]],
    possible_impacts: list[str],
    suggested_checks: list[str],
) -> dict[str, Any]:
    return {
        "id": finding_id,
        "category": category,
        "severity": severity,
        "detection": detection,
        "title": title,
        "evidence": evidence,
        "possible_impacts": possible_impacts,
        "suggested_checks": suggested_checks,
    }


def iter_hunks(lines: Sequence[LineProto]) -> Iterator[list[LineProto]]:
    """Split a flat FileDiff.lines sequence into contiguous hunks."""
    current: list[LineProto] = []
    prev_old: int | None = None
    prev_new: int | None = None

    for line in lines:
        discontinuous = False
        if (
            line.old_lineno is not None
            and prev_old is not None
            and line.old_lineno != prev_old + 1
        ):
            discontinuous = True
        if (
            line.new_lineno is not None
            and prev_new is not None
            and line.new_lineno != prev_new + 1
        ):
            discontinuous = True

        if discontinuous and current:
            yield current
            current = []
            prev_old = None
            prev_new = None

        current.append(line)
        if line.old_lineno is not None:
            prev_old = line.old_lineno
        if line.new_lineno is not None:
            prev_new = line.new_lineno

    if current:
        yield current


def classify_match_action(
    file_diff: FileDiffProto,
    old_matches: bool,
    new_matches: bool,
) -> tuple[str, str]:
    """Return (action, preferred_side) for a file matching a path rule."""
    if new_matches and not old_matches:
        return "added", "new"
    if old_matches and not new_matches:
        return "deleted", "old"
    # Both sides match.
    if file_diff.old_path is None:
        return "added", "new"
    if file_diff.new_path is None:
        return "deleted", "old"
    return "modified", "new"
