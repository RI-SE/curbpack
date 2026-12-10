from __future__ import annotations

from dataclasses import dataclass
import json
import re
from typing import Any, Sequence

from ._common import FileDiffProto, LineProto, iter_hunks
from ._dep_shared import (
    JSON_KV_STR_RE,
    JSON_SECTION_OPEN_RE,
    QUOTED_STR_RE,
    DepEvent,
    cancel_identical_events,
    emit_paired_dep_findings,
    indent_width,
)

JSON_NPM_PKG_RE = re.compile(r"^(?:@[a-z0-9._-]+/)?[a-z0-9][a-z0-9._-]*$")
JSON_NPM_SPEC_RE = re.compile(
    r"^(?:[\^~]|>=|<=|>|<|=|\d+\.\d+|\*|workspace:|npm:|file:|link:|git\+|https?://|github:|latest$|next$)"
)

PACKAGE_JSON_NON_DEP_KEYS = frozenset(
    {
        "name",
        "version",
        "description",
        "main",
        "module",
        "types",
        "typings",
        "license",
        "private",
        "type",
        "homepage",
        "sideEffects",
        "packageManager",
        "node",
        "npm",
        "yarn",
        "pnpm",
        "test",
        "build",
        "lint",
        "start",
        "dev",
        "format",
        "check",
        "typecheck",
        "clean",
        "prepublish",
        "postinstall",
    }
)


@dataclass(frozen=True)
class _JsonFrame:
    indent: int
    closer: str
    header_line: LineProto
    scope: str  # "runtime", "dev", "resolution", "bundle", "ignore"
    note: str
    prefix: str


def _section_info(
    section_name: str, parent: _JsonFrame | None
) -> tuple[str, str, str]:
    if parent is not None:
        if parent.scope == "resolution":
            prefix = f"{parent.prefix} > {section_name}" if parent.prefix else section_name
            return ("resolution", parent.note, prefix)
        return ("ignore", "", "")

    if section_name == "dependencies":
        return ("runtime", "", "")
    if section_name in ("peerDependencies", "optionalDependencies"):
        return ("runtime", section_name, "")
    if section_name == "devDependencies":
        return ("dev", "", "")
    if section_name in ("overrides", "resolutions"):
        return ("resolution", section_name, "")
    if section_name in ("bundledDependencies", "bundleDependencies"):
        return ("bundle", section_name, "")
    return ("ignore", "", "")


def _extract_json_value_events(
    value: Any,
    scope: str,
    note: str,
    line: LineProto,
    prefix: str = "",
) -> list[DepEvent]:
    events: list[DepEvent] = []
    if scope in ("runtime", "dev"):
        if isinstance(value, dict):
            for pkg, spec in value.items():
                if isinstance(pkg, str) and isinstance(spec, str):
                    events.append(DepEvent(pkg, pkg, spec, scope, line, note))
    elif scope == "resolution":
        if isinstance(value, dict):
            for key, subval in value.items():
                if not isinstance(key, str):
                    continue
                full_key = f"{prefix} > {key}" if prefix else key
                if isinstance(subval, str):
                    events.append(
                        DepEvent(full_key, full_key, subval, "resolution", line, note)
                    )
                elif isinstance(subval, dict):
                    events.extend(
                        _extract_json_value_events(
                            subval, "resolution", note, line, prefix=full_key
                        )
                    )
    elif scope == "bundle":
        if isinstance(value, list):
            for item in value:
                if isinstance(item, str) and item.strip():
                    pkg = item.strip()
                    events.append(DepEvent(pkg, pkg, "*", "bundle", line, note))
    return events


def _try_parse_json(raw: str) -> tuple[bool, Any]:
    try:
        return True, json.loads(raw)
    except ValueError:
        return False, None


def _parse_package_json_side(
    hunk: Sequence[LineProto], target_kind: str
) -> list[DepEvent]:
    """Parse either the old ('-') or new ('+') side of a hunk independently."""
    events: list[DepEvent] = []
    stack: list[_JsonFrame] = []
    seen_root_open = False

    for line in hunk:
        if line.kind not in (" ", target_kind):
            continue
        text = line.text
        stripped = text.strip()
        if not stripped:
            continue
        indent = indent_width(text)

        if stripped == "{" and indent == 0 and not stack:
            seen_root_open = True
            continue

        # Compact full single-line JSON manifest at root level.
        if (
            not stack
            and stripped.startswith("{")
            and stripped.rstrip(",").endswith("}")
        ):
            ok, doc = _try_parse_json(stripped.rstrip(","))
            if ok and isinstance(doc, dict):
                for sec_name, sec_val in doc.items():
                    if not isinstance(sec_name, str):
                        continue
                    scope, note, prefix = _section_info(sec_name, None)
                    if scope != "ignore":
                        events.extend(
                            _extract_json_value_events(
                                sec_val, scope, note, line, prefix=prefix
                            )
                        )
                continue

        if stripped[0] in ("}", "]"):
            while stack and stack[-1].indent >= indent:
                stack.pop()
            continue

        open_match = JSON_SECTION_OPEN_RE.match(text)
        if open_match:
            sec_name = open_match.group(2)
            opener = open_match.group(3)
            rest = open_match.group(4)
            closer = "}" if opener == "{" else "]"
            while stack and stack[-1].indent >= indent:
                stack.pop()
            parent = stack[-1] if stack else None
            scope, note, prefix = _section_info(sec_name, parent)

            raw_val = f"{opener}{rest}".strip().rstrip(",").strip()
            ok, parsed_val = _try_parse_json(raw_val)
            if ok:
                if scope != "ignore":
                    ev_line = (
                        line
                        if line.kind == target_kind
                        else (
                            parent.header_line
                            if parent is not None
                            and parent.header_line.kind == target_kind
                            else line
                        )
                    )
                    events.extend(
                        _extract_json_value_events(
                            parsed_val, scope, note, ev_line, prefix=prefix
                        )
                    )
                continue

            stack.append(_JsonFrame(indent, closer, line, scope, note, prefix))
            continue

        while stack and stack[-1].indent >= indent:
            stack.pop()

        if stack:
            top = stack[-1]
            if top.scope == "ignore":
                continue
            ev_line = (
                line
                if line.kind == target_kind
                else (
                    top.header_line
                    if top.header_line.kind == target_kind
                    else line
                )
            )
            if top.scope == "bundle" and top.closer == "]":
                for match in QUOTED_STR_RE.finditer(stripped):
                    pkg = match.group(2).strip()
                    if pkg:
                        events.append(DepEvent(pkg, pkg, "*", "bundle", ev_line, top.note))
                continue
            kv_match = JSON_KV_STR_RE.match(text)
            if kv_match:
                pkg = kv_match.group(2)
                spec = kv_match.group(3)
                if top.scope == "resolution" and top.prefix:
                    full_key = f"{top.prefix} > {pkg}"
                    events.append(
                        DepEvent(full_key, full_key, spec, "resolution", ev_line, top.note)
                    )
                else:
                    events.append(DepEvent(pkg, pkg, spec, top.scope, ev_line, top.note))
            continue

        # No visible enclosing section in this hunk: be conservative.
        if seen_root_open or indent < 4:
            continue
        kv_match = JSON_KV_STR_RE.match(text)
        if kv_match:
            key = kv_match.group(2)
            val = kv_match.group(3)
            if key in PACKAGE_JSON_NON_DEP_KEYS:
                continue
            if JSON_NPM_PKG_RE.match(key) and JSON_NPM_SPEC_RE.match(val):
                events.append(DepEvent(key, key, val, "unscoped", line))

    return events


def analyse_package_json(file_diff: FileDiffProto) -> list[dict[str, Any]]:
    removed: list[DepEvent] = []
    added: list[DepEvent] = []

    for hunk in iter_hunks(file_diff.lines):
        old_events = _parse_package_json_side(hunk, "-")
        new_events = _parse_package_json_side(hunk, "+")
        hunk_rem, hunk_add = cancel_identical_events(old_events, new_events)
        removed.extend(hunk_rem)
        added.extend(hunk_add)

    return emit_paired_dep_findings(file_diff, removed, added)
