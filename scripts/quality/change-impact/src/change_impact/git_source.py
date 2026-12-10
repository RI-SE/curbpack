"""Read-only Git acquisition for change-impact.

All Git commands are invoked with argument arrays (never a shell), disable
optional locks so ``.git/index`` is never rewritten, disable external diff and
textconv drivers, and validate revision arguments against option injection.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import io
import os
from pathlib import Path
import re
import stat
import subprocess
import tokenize
from typing import Any, Optional, Sequence

SourceLoader = Callable[[str, str], Optional[str]]


class GitError(RuntimeError):
    """Raised when a Git command or revision validation fails."""


@dataclass(frozen=True)
class CommitEntry:
    """A non-merge commit returned by history traversal."""

    sha: str
    parent: str | None


@dataclass(frozen=True)
class DiffAcquisition:
    """Unified diff text paired with Git source metadata."""

    diff_text: str
    source: dict[str, Any]
    source_loader: SourceLoader | None = None


_HEX_SHA_RE = re.compile(r"^[0-9a-f]{40}(?:[0-9a-f]{24})?$")
_REGULAR_GIT_MODES = frozenset({"100644", "100755"})

_GIT_DIFF_CONFIG_ARGS: tuple[str, ...] = (
    "-c",
    "diff.noprefix=false",
    "-c",
    "diff.mnemonicPrefix=false",
    "-c",
    "diff.relative=false",
    "-c",
    "diff.renames=true",
    "-c",
    "diff.submodule=short",
    "-c",
    "color.ui=false",
    "-c",
    "color.diff=never",
)

_GIT_DIFF_FLAGS: tuple[str, ...] = (
    "--no-ext-diff",
    "--no-textconv",
    "--no-color",
    "-M",
)


def _git_env() -> dict[str, str]:
    env = os.environ.copy()
    env["GIT_OPTIONAL_LOCKS"] = "0"
    env["GIT_TERMINAL_PROMPT"] = "0"
    env.pop("GIT_EXTERNAL_DIFF", None)
    return env


def _decode(data: bytes) -> str:
    return data.decode("utf-8", errors="replace")


def _run_git(
    args: Sequence[str],
    *,
    cwd: Path,
    check: bool = True,
) -> subprocess.CompletedProcess[bytes]:
    cmd = ["git", "--no-optional-locks", *args]
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd),
            env=_git_env(),
            capture_output=True,
            text=False,
            check=False,
        )
    except FileNotFoundError as exc:
        raise GitError("git executable not found on PATH") from exc
    except OSError as exc:
        raise GitError(f"failed to execute git: {exc}") from exc

    if check and proc.returncode != 0:
        err = _decode(proc.stderr).strip() or _decode(proc.stdout).strip()
        raise GitError(err or f"git command failed with exit code {proc.returncode}")
    return proc


def validate_ref_arg(ref: str, *, allow_range: bool = False) -> str:
    """Validate a user-supplied Git revision or range against option injection."""
    if not isinstance(ref, str) or not ref.strip():
        raise GitError("revision argument must be non-empty")
    if any(ch in ref for ch in ("\x00", "\r", "\n")):
        raise GitError("revision argument contains forbidden control characters")
    if ref.startswith("-"):
        raise GitError(f"invalid revision argument starting with '-': {ref!r}")
    if allow_range:
        sep = "..." if "..." in ref else (".." if ".." in ref else None)
        if sep is not None:
            parts = ref.split(sep)
            if len(parts) != 2:
                raise GitError(f"invalid revision range: {ref!r}")
            for endpoint in parts:
                if endpoint.startswith("-"):
                    raise GitError(
                        f"invalid revision range endpoint starting with '-': {ref!r}"
                    )
    return ref


def _require_sha(value: str, *, context: str) -> str:
    if not _HEX_SHA_RE.match(value):
        raise GitError(f"unexpected commit hash from {context}: {value!r}")
    return value


def find_repo_root(cwd: Path | None = None) -> Path:
    """Resolve the repository top-level directory from ``cwd`` (supports subdirs)."""
    start_dir = cwd if cwd is not None else Path.cwd()
    proc = _run_git(["rev-parse", "--show-toplevel"], cwd=start_dir)
    root_text = _decode(proc.stdout).strip()
    if not root_text:
        raise GitError("failed to determine Git repository root")
    return Path(root_text)


def resolve_commit(repo_root: Path, ref: str) -> str:
    """Validate and resolve ``ref`` to a full commit SHA using Git itself."""
    cleaned = validate_ref_arg(ref, allow_range=False)
    proc = _run_git(
        ["rev-parse", "--verify", "--end-of-options", f"{cleaned}^{{commit}}"],
        cwd=repo_root,
    )
    sha = _decode(proc.stdout).strip()
    return _require_sha(sha, context=f"rev-parse {ref!r}")


def list_untracked_files(repo_root: Path) -> list[str]:
    """List non-ignored untracked files relative to ``repo_root`` in sorted order."""
    proc = _run_git(
        ["ls-files", "--others", "--exclude-standard", "-z"],
        cwd=repo_root,
    )
    raw = proc.stdout
    if not raw:
        return []
    paths = [_decode(item) for item in raw.split(b"\x00") if item]
    return sorted(paths)


def is_working_tree_dirty(repo_root: Path, untracked: Sequence[str]) -> bool:
    """Return True if working tree has staged/unstaged changes vs HEAD or untracked files."""
    if untracked:
        return True
    head_sha = resolve_commit(repo_root, "HEAD")
    proc = _run_git(
        [
            *_GIT_DIFF_CONFIG_ARGS,
            "diff-index",
            "-p",
            *_GIT_DIFF_FLAGS,
            "--end-of-options",
            head_sha,
            "--",
        ],
        cwd=repo_root,
    )
    return bool(proc.stdout)


def acquire_working_tree_diff(
    repo_root: Path,
    base_ref: str | None = None,
) -> DiffAcquisition:
    """Acquire tracked working-tree diff (staged + unstaged) relative to HEAD or ``base_ref``.

    Uses plumbing ``git diff-index -p`` rather than porcelain ``git diff`` so
    Git never refreshes or rewrites ``.git/index``.
    """
    target = "HEAD" if base_ref is None else base_ref
    base_sha = resolve_commit(repo_root, target)
    proc = _run_git(
        [
            *_GIT_DIFF_CONFIG_ARGS,
            "diff-index",
            "-p",
            *_GIT_DIFF_FLAGS,
            "--end-of-options",
            base_sha,
            "--",
        ],
        cwd=repo_root,
    )
    diff_text = _decode(proc.stdout)
    untracked = list_untracked_files(repo_root)
    if base_ref is None:
        dirty = bool(diff_text or untracked)
    else:
        dirty = is_working_tree_dirty(repo_root, untracked)

    source: dict[str, Any] = {
        "type": "git",
        "repository": repo_root.name,
        "from": base_sha,
        "to": "working-tree",
        "dirty": dirty,
        "commit": None,
        "excluded_untracked": untracked,
    }
    loader = make_source_loader(
        repo_root, old_rev=base_sha, new_is_working_tree=True
    )
    return DiffAcquisition(
        diff_text=diff_text, source=source, source_loader=loader
    )


def acquire_two_ref_diff(
    repo_root: Path,
    rev1: str,
    rev2: str,
) -> DiffAcquisition:
    """Acquire unified diff between two validated Git revisions."""
    sha1 = resolve_commit(repo_root, rev1)
    sha2 = resolve_commit(repo_root, rev2)
    proc = _run_git(
        [
            *_GIT_DIFF_CONFIG_ARGS,
            "diff-tree",
            "-r",
            "-p",
            *_GIT_DIFF_FLAGS,
            "--end-of-options",
            sha1,
            sha2,
            "--",
        ],
        cwd=repo_root,
    )
    source: dict[str, Any] = {
        "type": "git",
        "repository": repo_root.name,
        "from": sha1,
        "to": sha2,
        "dirty": False,
        "commit": None,
    }
    loader = make_source_loader(repo_root, old_rev=sha1, new_rev=sha2)
    return DiffAcquisition(
        diff_text=_decode(proc.stdout), source=source, source_loader=loader
    )


def list_history_commits(
    repo_root: Path,
    *,
    rev_range: str | None = None,
    all_refs: bool = False,
) -> list[CommitEntry]:
    """List non-merge commits in deterministic oldest-first topological order."""
    if all_refs == (rev_range is not None):
        raise GitError("history requires either a revision/range or --all, not both")

    args = [
        "rev-list",
        "--no-merges",
        "--topo-order",
        "--reverse",
        "--parents",
    ]
    if all_refs:
        args.extend(["--all", "--"])
    else:
        assert rev_range is not None
        cleaned = validate_ref_arg(rev_range, allow_range=True)
        args.extend(["--end-of-options", cleaned, "--"])

    proc = _run_git(args, cwd=repo_root)
    entries: list[CommitEntry] = []
    for line in _decode(proc.stdout).splitlines():
        parts = line.split()
        if not parts:
            continue
        sha = _require_sha(parts[0], context="rev-list")
        parent = (
            _require_sha(parts[1], context="rev-list parent")
            if len(parts) >= 2
            else None
        )
        entries.append(CommitEntry(sha=sha, parent=parent))
    return entries


def get_commit_diff(repo_root: Path, commit_sha: str) -> str:
    """Acquire unified diff for a single non-merge commit (including root commits)."""
    sha = _require_sha(commit_sha, context="commit_sha")
    proc = _run_git(
        [
            *_GIT_DIFF_CONFIG_ARGS,
            "diff-tree",
            "--root",
            "--no-commit-id",
            "-r",
            "-p",
            *_GIT_DIFF_FLAGS,
            "--end-of-options",
            sha,
            "--",
        ],
        cwd=repo_root,
    )
    return _decode(proc.stdout)


def build_commit_source(repo_root: Path, entry: CommitEntry) -> dict[str, Any]:
    """Build schema 0.1.0 source metadata for a history commit."""
    return {
        "type": "git",
        "repository": repo_root.name,
        "from": entry.parent,
        "to": entry.sha,
        "dirty": False,
        "commit": entry.sha,
    }


def _split_safe_rel_path(rel_path: str) -> tuple[str, ...] | None:
    """Validate a repository-relative POSIX path and return its components, or None."""
    if not isinstance(rel_path, str) or not rel_path:
        return None
    if "\x00" in rel_path or rel_path.startswith("/"):
        return None
    if os.sep != "/" and os.sep in rel_path:
        return None
    if Path(rel_path).is_absolute():
        return None
    parts = rel_path.split("/")
    if any(part in ("", ".", "..") or part.lower() == ".git" for part in parts):
        return None
    return tuple(parts)


def decode_python_source(data: bytes) -> str | None:
    """Decode Python source bytes respecting PEP 263 coding cookies; None if binary."""
    if b"\x00" in data:
        return None
    try:
        encoding, _ = tokenize.detect_encoding(io.BytesIO(data).readline)
    except (SyntaxError, LookupError, UnicodeDecodeError):
        encoding = "utf-8"
    try:
        text = data.decode(encoding)
    except (LookupError, UnicodeDecodeError):
        text = data.decode("utf-8", errors="replace")
    if text.startswith("\ufeff"):
        text = text[1:]
    return text


def read_commit_file(
    repo_root: Path,
    commit_sha: str,
    rel_path: str,
) -> str | None:
    """Read a regular file from a Git commit without following symlinks or running filters."""
    sha = _require_sha(commit_sha, context="read_commit_file")
    if _split_safe_rel_path(rel_path) is None:
        return None

    tree_proc = _run_git(
        [
            "--literal-pathspecs",
            "ls-tree",
            "-z",
            "--full-tree",
            "--end-of-options",
            sha,
            "--",
            rel_path,
        ],
        cwd=repo_root,
    )
    raw = tree_proc.stdout
    if not raw:
        return None

    blob_sha: str | None = None
    for entry in raw.split(b"\x00"):
        if not entry:
            continue
        meta_bytes, sep, path_bytes = entry.partition(b"\t")
        if not sep:
            continue
        entry_path = path_bytes.decode("utf-8", errors="surrogateescape")
        if entry_path != rel_path:
            continue
        meta_parts = _decode(meta_bytes).split()
        if len(meta_parts) != 3:
            continue
        mode, obj_type, obj_sha = meta_parts
        if mode not in _REGULAR_GIT_MODES or obj_type != "blob":
            return None
        blob_sha = _require_sha(obj_sha, context=f"ls-tree {rel_path!r}")
        break

    if blob_sha is None:
        return None

    blob_proc = _run_git(["cat-file", "blob", blob_sha], cwd=repo_root)
    return decode_python_source(blob_proc.stdout)


def _open_regular_file_no_follow(
    repo_root: Path,
    parts: tuple[str, ...],
) -> bytes | None:
    """Open and read a regular file under ``repo_root`` without following any symlinks."""
    if hasattr(os, "O_NOFOLLOW") and os.open in os.supports_dir_fd:
        dir_flags = (
            os.O_RDONLY
            | getattr(os, "O_DIRECTORY", 0)
            | getattr(os, "O_CLOEXEC", 0)
        )
        step_flags = dir_flags | os.O_NOFOLLOW
        file_flags = (
            os.O_RDONLY
            | os.O_NOFOLLOW
            | getattr(os, "O_NONBLOCK", 0)
            | getattr(os, "O_CLOEXEC", 0)
        )
        cur_fd: int | None = None
        file_fd: int | None = None
        try:
            cur_fd = os.open(str(repo_root), dir_flags)
            for directory in parts[:-1]:
                next_fd = os.open(directory, step_flags, dir_fd=cur_fd)
                os.close(cur_fd)
                cur_fd = next_fd
                if not stat.S_ISDIR(os.fstat(cur_fd).st_mode):
                    return None
            file_fd = os.open(parts[-1], file_flags, dir_fd=cur_fd)
            os.close(cur_fd)
            cur_fd = None
            if not stat.S_ISREG(os.fstat(file_fd).st_mode):
                return None
            fd_to_read = file_fd
            file_fd = None
            with os.fdopen(fd_to_read, "rb") as handle:
                return handle.read()
        except OSError:
            return None
        finally:
            if cur_fd is not None:
                os.close(cur_fd)
            if file_fd is not None:
                os.close(file_fd)

    root_resolved = repo_root.resolve()
    current = repo_root
    for component in parts:
        current = current / component
        try:
            st = os.lstat(current)
        except OSError:
            return None
        if stat.S_ISLNK(st.st_mode):
            return None
    try:
        current.resolve().relative_to(root_resolved)
        st = os.lstat(current)
        if not stat.S_ISREG(st.st_mode):
            return None
        return current.read_bytes()
    except (OSError, ValueError):
        return None


def read_working_tree_file(repo_root: Path, rel_path: str) -> str | None:
    """Read a regular working-tree file under ``repo_root`` without following symlinks."""
    parts = _split_safe_rel_path(rel_path)
    if parts is None:
        return None
    data = _open_regular_file_no_follow(repo_root, parts)
    if data is None:
        return None
    return decode_python_source(data)


def make_source_loader(
    repo_root: Path,
    *,
    old_rev: str | None,
    new_rev: str | None = None,
    new_is_working_tree: bool = False,
) -> SourceLoader:
    """Build a read-only ``source_loader(side, path)`` callback for a Git comparison."""
    validated_old = (
        _require_sha(old_rev, context="make_source_loader old_rev")
        if old_rev is not None
        else None
    )
    validated_new = (
        _require_sha(new_rev, context="make_source_loader new_rev")
        if new_rev is not None
        else None
    )

    def _load(side: str, rel_path: str) -> str | None:
        if side == "old":
            if validated_old is None:
                return None
            return read_commit_file(repo_root, validated_old, rel_path)
        if side == "new":
            if new_is_working_tree:
                return read_working_tree_file(repo_root, rel_path)
            if validated_new is None:
                return None
            return read_commit_file(repo_root, validated_new, rel_path)
        raise ValueError(f"unsupported source side: {side!r}")

    return _load


def make_commit_source_loader(
    repo_root: Path,
    entry: CommitEntry,
) -> SourceLoader:
    """Build a read-only source loader for a single non-merge history commit."""
    return make_source_loader(
        repo_root,
        old_rev=entry.parent,
        new_rev=entry.sha,
    )
