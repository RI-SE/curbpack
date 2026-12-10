from __future__ import annotations

from typing import Any

from ._common import FileDiffProto, file_level_evidence, iter_hunks, line_evidence
from ._dep_shared import (
    JSON_KV_STR_RE,
    JSON_SECTION_OPEN_RE,
    TOML_KV_RE,
    build_lockfile_finding,
    indent_width,
    strip_toml_comment,
)


def analyse_poetry_lock(
    file_diff: FileDiffProto, *, has_companion_manifest: bool
) -> list[dict[str, Any]]:
    named_evidence: list[dict[str, Any]] = []
    generic_evidence: list[dict[str, Any]] = []

    for hunk in iter_hunks(file_diff.lines):
        current_pkg: str | None = None
        in_package_block = False

        for line in hunk:
            code = strip_toml_comment(line.text).strip()
            if not code:
                continue

            if code == "[[package]]":
                in_package_block = True
                current_pkg = None
                continue
            if code.startswith("["):
                if code.startswith("[package."):
                    in_package_block = True
                else:
                    in_package_block = False
                    current_pkg = None
                continue

            kv_match = TOML_KV_RE.match(code)
            if kv_match:
                key = kv_match.group(1) or kv_match.group(2) or kv_match.group(3)
                unquoted = kv_match.group(4).strip().strip("\"'")

                if key == "name" and (in_package_block or current_pkg is None):
                    current_pkg = unquoted
                    if line.kind in ("+", "-"):
                        verb = "added" if line.kind == "+" else "removed"
                        named_evidence.append(
                            line_evidence(
                                file_diff,
                                line,
                                f"Lockfile package entry '{current_pkg}' was {verb}",
                            )
                        )
                    continue

                if line.kind in ("+", "-") and key == "version":
                    action = "updated to" if line.kind == "+" else "removed from"
                    if current_pkg:
                        named_evidence.append(
                            line_evidence(
                                file_diff,
                                line,
                                f"Lockfile entry for '{current_pkg}' version {action} '{unquoted}'",
                            )
                        )
                    else:
                        generic_evidence.append(
                            line_evidence(
                                file_diff,
                                line,
                                "Lockfile version entry changed (package identity not shown in diff fragment)",
                            )
                        )
                    continue

            if line.kind in ("+", "-"):
                detail = (
                    f"Lockfile entry for '{current_pkg}' changed"
                    if current_pkg
                    else "Lockfile entry changed (package identity not shown in diff fragment)"
                )
                generic_evidence.append(line_evidence(file_diff, line, detail))

    chosen = named_evidence if named_evidence else generic_evidence
    if not chosen:
        if file_diff.binary or not file_diff.lines:
            chosen = [
                file_level_evidence(
                    file_diff,
                    "Lockfile changed (package entries not shown in diff)",
                )
            ]
        else:
            return []

    return [
        build_lockfile_finding(
            file_diff, chosen, has_companion_manifest=has_companion_manifest
        )
    ]


def _extract_node_modules_pkg(key: str) -> str | None:
    if "node_modules/" not in key:
        return None
    pkg = key.split("node_modules/")[-1].strip("/")
    return pkg or None


def analyse_package_lock_json(
    file_diff: FileDiffProto, *, has_companion_manifest: bool
) -> list[dict[str, Any]]:
    named_evidence: list[dict[str, Any]] = []
    generic_evidence: list[dict[str, Any]] = []

    for hunk in iter_hunks(file_diff.lines):
        current_pkg: str | None = None
        pkg_indent: int | None = None
        in_root_pkg_block = False
        in_v1_dependencies = False

        rem_norm = {ln.text.strip().rstrip(",") for ln in hunk if ln.kind == "-"}
        add_norm = {ln.text.strip().rstrip(",") for ln in hunk if ln.kind == "+"}

        for line in hunk:
            text = line.text
            stripped = text.strip()
            if not stripped:
                continue
            indent = indent_width(text)

            if stripped[0] == "}":
                if pkg_indent is not None and indent <= pkg_indent:
                    current_pkg = None
                    pkg_indent = None
                    in_root_pkg_block = False
                if in_v1_dependencies and indent <= 2:
                    in_v1_dependencies = False
                continue

            open_match = JSON_SECTION_OPEN_RE.match(text)
            if open_match:
                sec_key = open_match.group(2)
                if sec_key == "dependencies" and indent == 2:
                    in_v1_dependencies = True
                    continue
                if sec_key == "":
                    in_root_pkg_block = True
                    current_pkg = None
                    pkg_indent = indent
                    continue
                pkg_name = _extract_node_modules_pkg(sec_key)
                if pkg_name is None and in_v1_dependencies and indent == 4:
                    pkg_name = sec_key
                if pkg_name is not None:
                    current_pkg = pkg_name
                    pkg_indent = indent
                    in_root_pkg_block = False
                    if line.kind in ("+", "-"):
                        verb = "added" if line.kind == "+" else "removed"
                        named_evidence.append(
                            line_evidence(
                                file_diff,
                                line,
                                f"Lockfile entry for '{pkg_name}' was {verb}",
                            )
                        )
                continue

            if line.kind not in ("+", "-"):
                continue

            norm_line = stripped.rstrip(",")
            if norm_line in rem_norm and norm_line in add_norm:
                continue

            if indent <= 2:
                kv_top = JSON_KV_STR_RE.match(text)
                if kv_top and kv_top.group(2) in ("name", "version"):
                    continue

            kv_match = JSON_KV_STR_RE.match(text)
            if kv_match:
                key = kv_match.group(2)
                val = kv_match.group(3)
                if in_root_pkg_block and key in ("name", "version", "license"):
                    continue
                if key in ("version", "resolved", "integrity"):
                    if current_pkg:
                        named_evidence.append(
                            line_evidence(
                                file_diff,
                                line,
                                f"Lockfile {key} for '{current_pkg}' changed ({val})",
                            )
                        )
                    else:
                        generic_evidence.append(
                            line_evidence(
                                file_diff,
                                line,
                                f"Lockfile {key} entry changed (package identity not shown in diff fragment)",
                            )
                        )
                    continue

            if current_pkg:
                generic_evidence.append(
                    line_evidence(
                        file_diff,
                        line,
                        f"Lockfile entry for '{current_pkg}' changed",
                    )
                )
            elif not in_root_pkg_block and indent >= 4:
                generic_evidence.append(
                    line_evidence(
                        file_diff,
                        line,
                        "Lockfile entry changed (package identity not shown in diff fragment)",
                    )
                )

    chosen = named_evidence if named_evidence else generic_evidence
    if not chosen:
        if file_diff.binary:
            chosen = [
                file_level_evidence(
                    file_diff,
                    "Lockfile changed (binary content not inspected)",
                )
            ]
        else:
            return []

    return [
        build_lockfile_finding(
            file_diff, chosen, has_companion_manifest=has_companion_manifest
        )
    ]
