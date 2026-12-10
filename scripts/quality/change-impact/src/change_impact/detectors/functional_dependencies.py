"""Deterministic stdlib AST detector for Python functional dependency changes.

Reports added/removed import bindings (even without call sites) and added/removed
unique (qualified caller scope, qualified imported callee) call edges for changed
Python (``.py``) files.

When full old/new source snapshots are available (or can be reconstructed from a
full added/deleted diff), whole-file AST analysis is performed. When only partial
unified-diff hunks are available or Python source is malformed, limitations are
recorded on ``file_diff.limitations`` (when present) and only directly visible
changes are reported conservatively without claiming full dependency knowledge or
absent relations outside shown hunks.
"""

from __future__ import annotations

from typing import Any, Sequence

from ._common import LineProto
from ._funcdep_evidence import (
    CATEGORY,
    add_limitation,
    diff_module_dependencies,
    file_label,
    is_python_path,
)
from ._funcdep_partial import analyse_partial_diff
from .python_bindings import ModuleDependencies, extract_module_dependencies

__all__ = ["CATEGORY", "detect_functional_dependencies"]


def _reconstruct_full_side(file_diff: Any, side: str) -> str | None:
    """Reconstruct complete source from a full added or deleted file diff."""
    lines: Sequence[LineProto] = file_diff.lines
    if side == "new" and file_diff.old_path is None:
        if not lines:
            return ""
        expected = 1
        out: list[str] = []
        for ln in lines:
            if ln.kind != "+" or ln.new_lineno != expected:
                return None
            out.append(ln.text)
            expected += 1
        return "\n".join(out) + "\n"

    if side == "old" and file_diff.new_path is None:
        if not lines:
            return ""
        expected = 1
        out = []
        for ln in lines:
            if ln.kind != "-" or ln.old_lineno != expected:
                return None
            out.append(ln.text)
            expected += 1
        return "\n".join(out) + "\n"

    return None


def _resolve_sources(file_diff: Any) -> tuple[str | None, str | None, bool]:
    """Return ``(old_source, new_source, is_noop)`` for a Python file diff."""
    old_py = is_python_path(file_diff.old_path)
    new_py = is_python_path(file_diff.new_path)
    raw_old = getattr(file_diff, "old_source", None)
    raw_new = getattr(file_diff, "new_source", None)

    # Pure rename or mode-only change with no content hunks or identical snapshots.
    if old_py and new_py and not file_diff.lines:
        if (raw_old is None and raw_new is None) or (
            raw_old is not None and raw_new is not None and raw_old == raw_new
        ):
            return (None, None, True)

    if not old_py:
        eff_old: str | None = ""
    elif raw_old is not None:
        eff_old = raw_old
    elif file_diff.new_path is None:
        eff_old = _reconstruct_full_side(file_diff, "old")
    else:
        eff_old = None

    if not new_py:
        eff_new: str | None = ""
    elif raw_new is not None:
        eff_new = raw_new
    elif file_diff.old_path is None:
        eff_new = _reconstruct_full_side(file_diff, "new")
    else:
        eff_new = None

    return (eff_old, eff_new, False)


def _analyse_file(file_diff: Any) -> list[dict[str, Any]]:
    if file_diff.binary:
        return []
    old_py = is_python_path(file_diff.old_path)
    new_py = is_python_path(file_diff.new_path)
    if not (old_py or new_py):
        return []

    old_source, new_source, is_noop = _resolve_sources(file_diff)
    if is_noop:
        return []

    label = file_label(file_diff)

    if old_source is not None and new_source is not None:
        old_deps: ModuleDependencies | None = None
        new_deps: ModuleDependencies | None = None
        parse_failed = False

        for side_name, source, side_label in (
            ("old", old_source, file_diff.old_path or label),
            ("new", new_source, file_diff.new_path or label),
        ):
            try:
                deps = extract_module_dependencies(source)
            except (SyntaxError, ValueError) as exc:
                parse_failed = True
                add_limitation(
                    file_diff,
                    f"Could not parse Python AST for {side_name} side of '{side_label}': "
                    f"{type(exc).__name__}: {exc}",
                )
                continue
            if side_name == "old":
                old_deps = deps
            else:
                new_deps = deps

        if not parse_failed and old_deps is not None and new_deps is not None:
            return diff_module_dependencies(
                file_diff, old_deps, new_deps, context="full-source"
            )
        return analyse_partial_diff(file_diff)

    if file_diff.lines or (old_py != new_py):
        add_limitation(
            file_diff,
            f"Partial Python diff context for '{label}': full file snapshots were not provided; "
            f"only directly visible changes in diff hunks were analysed "
            f"(callers, unchanged imports, or shadowing outside shown hunks may be missed)",
        )
    return analyse_partial_diff(file_diff)


def detect_functional_dependencies(
    diff: Sequence[Any],
    sensitive_paths: Sequence[str] | None = None,
) -> list[dict[str, Any]]:
    """Detect added/removed Python import bindings and imported call edges."""
    del sensitive_paths
    findings: list[dict[str, Any]] = []
    for file_diff in diff:
        findings.extend(_analyse_file(file_diff))
    return findings
