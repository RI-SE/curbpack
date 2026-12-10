from __future__ import annotations

import re
from typing import Any

from ._common import FileDiffProto, iter_hunks
from ._dep_shared import (
    TOML_KV_RE,
    TOML_SECTION_RE,
    TOML_UNSCOPED_SPEC_RE,
    DepEvent,
    canonical_py_name,
    emit_paired_dep_findings,
    extract_quoted_pep508,
    is_dev_name,
    parse_pep508_item,
    strip_toml_comment,
)

REQ_TXT_RE = re.compile(r"^requirements(?:[._-].*)?\.txt$", re.IGNORECASE)
POETRY_GROUP_RE = re.compile(r"^tool\.poetry\.group\.([^.]+)\.dependencies$")
HATCH_ENV_RE = re.compile(r"^tool\.hatch\.envs\.([^.]+)\.dependencies$")


def _scope_for_requirements_filename(filename: str) -> str:
    stem = filename[:-4] if filename.lower().endswith(".txt") else filename
    rest = re.sub(r"^requirements", "", stem, flags=re.IGNORECASE)
    return "dev" if is_dev_name(rest) else "runtime"


def analyse_requirements_txt(
    file_diff: FileDiffProto, filename: str
) -> list[dict[str, Any]]:
    scope = _scope_for_requirements_filename(filename)
    removed: list[DepEvent] = []
    added: list[DepEvent] = []

    for line in file_diff.lines:
        if line.kind not in ("+", "-"):
            continue
        stripped = strip_toml_comment(line.text).strip()
        if not stripped:
            continue
        if stripped.startswith("-"):
            if stripped.startswith(("-e ", "--editable ")):
                target = stripped.split(None, 1)[1].strip()
                if target.startswith(("git+", "http://", "https://")):
                    parsed = parse_pep508_item(target)
                    if parsed:
                        ev = DepEvent(parsed[0], parsed[1], parsed[2], scope, line)
                        (added if line.kind == "+" else removed).append(ev)
            continue
        if stripped.endswith("\\"):
            stripped = stripped[:-1].strip()
            if not stripped:
                continue

        parsed = parse_pep508_item(stripped)
        if parsed is None:
            continue
        ev = DepEvent(parsed[0], parsed[1], parsed[2], scope, line)
        (added if line.kind == "+" else removed).append(ev)

    return emit_paired_dep_findings(file_diff, removed, added)


def _pyproject_table_dep_scope(section: str) -> str | None:
    low = section.lower()
    if low in ("tool.poetry.dependencies", "tool.pdm.dependencies"):
        return "runtime"
    if low in ("tool.poetry.dev-dependencies", "tool.pdm.dev-dependencies"):
        return "dev"
    m_poetry = POETRY_GROUP_RE.match(low)
    if m_poetry:
        return "runtime" if m_poetry.group(1) == "main" else "dev"
    m_hatch = HATCH_ENV_RE.match(low)
    if m_hatch:
        return "dev" if is_dev_name(m_hatch.group(1)) else "runtime"
    return None


def _pyproject_array_key_scope(section: str, key: str) -> tuple[str, str] | None:
    low_sec = section.lower()
    low_key = key.lower()
    if low_sec == "project" and low_key == "dependencies":
        return ("runtime", "")
    if low_sec == "project.optional-dependencies":
        scope = "dev" if is_dev_name(low_key) else "runtime"
        return (scope, f"optional extra '{key}'")
    if low_sec == "dependency-groups":
        return ("dev", f"dependency group '{key}'")
    if low_sec == "build-system" and low_key == "requires":
        return ("dev", "build-system requirement")
    if low_sec == "tool.flit.metadata" and low_key == "requires":
        return ("runtime", "")
    return None


def analyse_pyproject_toml(file_diff: FileDiffProto) -> list[dict[str, Any]]:
    removed: list[DepEvent] = []
    added: list[DepEvent] = []

    for hunk in iter_hunks(file_diff.lines):
        current_section: str | None = None
        active_array: tuple[str, str] | None = None

        for line in hunk:
            code = strip_toml_comment(line.text).strip()
            if not code:
                continue

            sec_match = TOML_SECTION_RE.match(code)
            if sec_match:
                current_section = sec_match.group(2).strip()
                active_array = None
                continue

            if active_array is not None:
                arr_scope, arr_note = active_array
                if line.kind in ("+", "-") and arr_scope != "ignore":
                    for canonical, display, spec in extract_quoted_pep508(code):
                        ev = DepEvent(
                            canonical, display, spec, arr_scope, line, arr_note
                        )
                        (added if line.kind == "+" else removed).append(ev)
                if "]" in code:
                    active_array = None
                continue

            kv_match = TOML_KV_RE.match(code)
            if kv_match:
                key = kv_match.group(1) or kv_match.group(2) or kv_match.group(3)
                value = kv_match.group(4).strip()

                if current_section is not None:
                    arr_info = _pyproject_array_key_scope(current_section, key)
                    if arr_info is not None:
                        arr_scope, arr_note = arr_info
                        if line.kind in ("+", "-"):
                            for canonical, display, spec in extract_quoted_pep508(
                                value
                            ):
                                ev = DepEvent(
                                    canonical, display, spec, arr_scope, line, arr_note
                                )
                                (added if line.kind == "+" else removed).append(ev)
                        if "[" in value and "]" not in value:
                            active_array = (arr_scope, arr_note)
                        continue

                    table_scope = _pyproject_table_dep_scope(current_section)
                    if table_scope is not None:
                        if key.lower() == "python":
                            continue
                        if line.kind in ("+", "-"):
                            ev = DepEvent(
                                canonical_py_name(key),
                                key,
                                value.rstrip(",").strip(),
                                table_scope,
                                line,
                            )
                            (added if line.kind == "+" else removed).append(ev)
                        continue

                    if "[" in value and "]" not in value:
                        active_array = ("ignore", "")
                    continue

                if (
                    line.kind in ("+", "-")
                    and key.lower()
                    not in ("python", "version", "requires-python", "target-version")
                    and TOML_UNSCOPED_SPEC_RE.match(value)
                ):
                    ev = DepEvent(
                        canonical_py_name(key),
                        key,
                        value.rstrip(",").strip(),
                        "unscoped",
                        line,
                    )
                    (added if line.kind == "+" else removed).append(ev)
                elif "[" in value and "]" not in value:
                    active_array = (
                        ("unscoped", "")
                        if key.lower() == "dependencies"
                        else ("ignore", "")
                    )
                continue

            if current_section is None and line.kind in ("+", "-"):
                for canonical, display, spec in extract_quoted_pep508(
                    code, require_version_op=True
                ):
                    ev = DepEvent(canonical, display, spec, "unscoped", line)
                    (added if line.kind == "+" else removed).append(ev)

    return emit_paired_dep_findings(file_diff, removed, added)


def analyse_pipfile(file_diff: FileDiffProto) -> list[dict[str, Any]]:
    removed: list[DepEvent] = []
    added: list[DepEvent] = []

    for hunk in iter_hunks(file_diff.lines):
        current_section: str | None = None
        for line in hunk:
            code = strip_toml_comment(line.text).strip()
            if not code:
                continue
            sec_match = TOML_SECTION_RE.match(code)
            if sec_match:
                current_section = sec_match.group(2).strip().lower()
                continue

            if line.kind not in ("+", "-"):
                continue

            kv_match = TOML_KV_RE.match(code)
            if not kv_match:
                continue
            key = kv_match.group(1) or kv_match.group(2) or kv_match.group(3)
            value = kv_match.group(4).strip()

            if current_section == "packages":
                scope = "runtime"
            elif current_section == "dev-packages":
                scope = "dev"
            elif current_section is not None:
                continue
            else:
                if key.lower() in (
                    "python_version",
                    "python_full_version",
                    "url",
                    "verify_ssl",
                    "name",
                ):
                    continue
                if not TOML_UNSCOPED_SPEC_RE.match(value):
                    continue
                scope = "unscoped"

            ev = DepEvent(canonical_py_name(key), key, value, scope, line)
            (added if line.kind == "+" else removed).append(ev)

    return emit_paired_dep_findings(file_diff, removed, added)
