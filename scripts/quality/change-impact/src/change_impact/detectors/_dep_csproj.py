from __future__ import annotations

import re
from typing import Any

from ._common import FileDiffProto, iter_hunks
from ._dep_shared import DepEvent, emit_paired_dep_findings, is_dev_name

CSPROJ_PKG_REF_RE = re.compile(
    r"<\s*PackageReference\b(?P<attrs>[^>]*)>", re.IGNORECASE
)
CSPROJ_PKG_CLOSE_RE = re.compile(r"</\s*PackageReference\s*>", re.IGNORECASE)
XML_ATTR_RE = re.compile(r"""([A-Za-z_][A-Za-z0-9_.:-]*)\s*=\s*(["'])(.*?)\2""")
CSPROJ_VERSION_TAG_RE = re.compile(
    r"<\s*Version\s*>(?P<ver>[^<]+)</\s*Version\s*>", re.IGNORECASE
)


def analyse_csproj(file_diff: FileDiffProto, filename: str) -> list[dict[str, Any]]:
    base_scope = "dev" if is_dev_name(filename[:-7]) else "runtime"
    removed: list[DepEvent] = []
    added: list[DepEvent] = []

    for hunk in iter_hunks(file_diff.lines):
        active_pkg: tuple[str, str] | None = None

        for line in hunk:
            text = line.text
            if CSPROJ_PKG_CLOSE_RE.search(text):
                active_pkg = None
                continue

            pkg_match = CSPROJ_PKG_REF_RE.search(text)
            if pkg_match:
                attrs_raw = pkg_match.group("attrs")
                attrs = {
                    m.group(1).lower(): m.group(3)
                    for m in XML_ATTR_RE.finditer(attrs_raw)
                }
                pkg_name = attrs.get("include") or attrs.get("update")
                version = attrs.get("version", "")
                private_assets = attrs.get("privateassets", "").lower()
                scope = (
                    "dev"
                    if (base_scope == "dev" or private_assets == "all")
                    else "runtime"
                )
                is_self_closing = attrs_raw.rstrip().endswith("/")
                if pkg_name:
                    if not is_self_closing:
                        active_pkg = (pkg_name, scope)
                    if line.kind in ("+", "-"):
                        ev = DepEvent(
                            pkg_name.lower(), pkg_name, version, scope, line
                        )
                        (added if line.kind == "+" else removed).append(ev)
                continue

            if active_pkg is not None and line.kind in ("+", "-"):
                ver_match = CSPROJ_VERSION_TAG_RE.search(text)
                if ver_match:
                    pkg_name, scope = active_pkg
                    ev = DepEvent(
                        pkg_name.lower(),
                        pkg_name,
                        ver_match.group("ver").strip(),
                        scope,
                        line,
                    )
                    (added if line.kind == "+" else removed).append(ev)

    return emit_paired_dep_findings(file_diff, removed, added)
