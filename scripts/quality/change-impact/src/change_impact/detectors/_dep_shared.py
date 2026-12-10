from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any

from ._common import (
    MAX_EVIDENCE_ITEMS,
    FileDiffProto,
    LineProto,
    line_evidence,
    make_evidence,
    make_finding,
)

DEV_TOKENS = frozenset(
    {
        "dev",
        "test",
        "tests",
        "testing",
        "lint",
        "linting",
        "quality",
        "doc",
        "docs",
        "typing",
        "typecheck",
        "ci",
        "check",
        "checks",
        "style",
        "format",
        "build",
    }
)

PEP508_RE = re.compile(
    r"^(?P<name>[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?)"
    r"(?P<extras>\[[^\]]+\])?"
    r"(?:\s*(?P<rest>(?:===|==|~=|!=|<=|>=|<|>|@|;).*))?$"
)
PEP508_VERSION_OP_RE = re.compile(r"(?:===|==|~=|!=|<=|>=|<|>|\s*@\s*)")
EGG_RE = re.compile(r"[#&]egg=([A-Za-z0-9._-]+)")
QUOTED_STR_RE = re.compile(r"""(['"])((?:\\.|(?!\1).)*)\1""")
TOML_SECTION_RE = re.compile(r"^\s*(\[\[?)\s*([^\]]+?)\s*(\]\]?)\s*(?:#.*)?$")
TOML_KV_RE = re.compile(
    r"""^\s*(?:"([^"]+)"|'([^']+)'|([A-Za-z0-9_.-]+))\s*=\s*(.+?)\s*$"""
)
TOML_UNSCOPED_SPEC_RE = re.compile(
    r"""^(?:["'](?:\^|~|===|==|~=|!=|<=|>=|<|>|\d+\.\d+)|\{[^}]*\b(?:version|git|path|url)\s*=)"""
)
JSON_SECTION_OPEN_RE = re.compile(r'^(\s*)"([^"]+)"\s*:\s*([\{\[])(.*)$')
JSON_KV_STR_RE = re.compile(r'^(\s*)"([^"]+)"\s*:\s*"((?:\\.|[^"\\])*)"\s*,?\s*$')

_CHECKS_ADD = [
    "dependency-vulnerability-scan",
    "licence-check",
    "provenance-check",
]
_CHECKS_VER = [
    "dependency-vulnerability-scan",
    "changelog-and-compatibility-review",
]
_CHECKS_LOCK = [
    "dependency-vulnerability-scan",
    "lockfile-integrity-check",
]


@dataclass(frozen=True)
class DepEvent:
    canonical: str
    display: str
    spec: str
    scope: str  # "runtime", "dev", "resolution", "bundle", "unscoped"
    line: LineProto
    note: str = ""


def canonical_py_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def indent_width(text: str) -> int:
    expanded = text.expandtabs(2)
    return len(expanded) - len(expanded.lstrip(" "))


def strip_toml_comment(text: str) -> str:
    in_quote: str | None = None
    escaped = False
    for idx, ch in enumerate(text):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_quote == '"':
            escaped = True
            continue
        if in_quote:
            if ch == in_quote:
                in_quote = None
            continue
        if ch in ('"', "'"):
            in_quote = ch
        elif ch == "#":
            return text[:idx]
    return text


def is_dev_name(name: str) -> bool:
    tokens = [tok for tok in re.split(r"[^a-z0-9]+", name.lower()) if tok]
    return any(tok in DEV_TOKENS for tok in tokens)


def parse_pep508_item(raw: str) -> tuple[str, str, str] | None:
    cleaned = raw.strip()
    if not cleaned:
        return None
    if cleaned.startswith(("git+", "http://", "https://", "file:", "hg+", "svn+")):
        egg = EGG_RE.search(cleaned)
        name = egg.group(1) if egg else cleaned
        return (canonical_py_name(name), name, cleaned)
    match = PEP508_RE.match(cleaned)
    if not match:
        return None
    name = match.group("name")
    extras = match.group("extras") or ""
    rest = (match.group("rest") or "").strip()
    spec = f"{extras}{rest}".strip()
    return (canonical_py_name(name), name, spec)


def extract_quoted_pep508(
    text: str, *, require_version_op: bool = False
) -> list[tuple[str, str, str]]:
    results: list[tuple[str, str, str]] = []
    for match in QUOTED_STR_RE.finditer(text):
        raw = match.group(2).strip()
        if not raw or "::" in raw:
            continue
        if require_version_op and not PEP508_VERSION_OP_RE.search(raw):
            continue
        parsed = parse_pep508_item(raw)
        if parsed is not None:
            results.append(parsed)
    return results


def dep_line_evidence(
    file_diff: FileDiffProto,
    line: LineProto,
    detail: str,
    *,
    side: str,
) -> dict[str, Any]:
    if line.kind in ("+", "-"):
        return line_evidence(file_diff, line, detail)
    if side == "old":
        file_path = (
            file_diff.old_path
            if file_diff.old_path is not None
            else (file_diff.new_path or "")
        )
        lineno = line.old_lineno
    else:
        file_path = (
            file_diff.new_path
            if file_diff.new_path is not None
            else (file_diff.old_path or "")
        )
        lineno = line.new_lineno
    return make_evidence(file_path, lineno, f"{line.kind}{line.text}", detail)


def cancel_identical_events(
    removed: list[DepEvent], added: list[DepEvent]
) -> tuple[list[DepEvent], list[DepEvent]]:
    """Cancel events matching on (scope, canonical, spec) across old and new sides."""
    used_add: set[int] = set()
    remaining_rem: list[DepEvent] = []
    for rev in removed:
        matched_idx: int | None = None
        for idx, aev in enumerate(added):
            if (
                idx not in used_add
                and aev.scope == rev.scope
                and aev.canonical == rev.canonical
                and aev.spec == rev.spec
            ):
                matched_idx = idx
                break
        if matched_idx is not None:
            used_add.add(matched_idx)
        else:
            remaining_rem.append(rev)
    remaining_add = [aev for idx, aev in enumerate(added) if idx not in used_add]
    return remaining_rem, remaining_add


def emit_paired_dep_findings(
    file_diff: FileDiffProto,
    removed: list[DepEvent],
    added: list[DepEvent],
) -> list[dict[str, Any]]:
    rem_left, add_left = cancel_identical_events(removed, added)

    # 1. Pair same-(scope, canonical) events as version/specification changes.
    used_rem: set[int] = set()
    used_add: set[int] = set()
    version_pairs: dict[int, tuple[DepEvent, DepEvent]] = {}
    for r_idx, rev in enumerate(rem_left):
        for a_idx, aev in enumerate(add_left):
            if (
                a_idx not in used_add
                and aev.scope == rev.scope
                and aev.canonical == rev.canonical
            ):
                used_rem.add(r_idx)
                used_add.add(a_idx)
                version_pairs[r_idx] = (rev, aev)
                break

    # 2. Pair runtime <-> dev moves for the same canonical package as scope changes.
    scope_pairs: dict[int, tuple[DepEvent, DepEvent]] = {}
    for r_idx, rev in enumerate(rem_left):
        if r_idx in used_rem or rev.scope not in ("runtime", "dev"):
            continue
        other_scope = "dev" if rev.scope == "runtime" else "runtime"
        for a_idx, aev in enumerate(add_left):
            if (
                a_idx not in used_add
                and aev.scope == other_scope
                and aev.canonical == rev.canonical
            ):
                used_rem.add(r_idx)
                used_add.add(a_idx)
                scope_pairs[r_idx] = (rev, aev)
                break

    findings: list[dict[str, Any]] = []
    for r_idx, rev in enumerate(rem_left):
        if r_idx in version_pairs:
            findings.append(
                _build_version_changed_finding(file_diff, *version_pairs[r_idx])
            )
        elif r_idx in scope_pairs:
            findings.append(
                _build_scope_changed_finding(file_diff, *scope_pairs[r_idx])
            )
        elif r_idx not in used_rem:
            findings.append(_build_single_event_finding(file_diff, rev, action="removed"))

    for a_idx, aev in enumerate(add_left):
        if a_idx not in used_add:
            findings.append(_build_single_event_finding(file_diff, aev, action="added"))

    return findings


def _supply_chain_finding(
    finding_id: str,
    severity: str,
    title: str,
    evidence: list[dict[str, Any]],
    impacts: list[str],
    checks: list[str],
) -> dict[str, Any]:
    return make_finding(
        finding_id=finding_id,
        category="supply-chain",
        severity=severity,
        detection="deterministic",
        title=title,
        evidence=evidence,
        possible_impacts=list(impacts),
        suggested_checks=list(checks),
    )


def _with_note(detail: str, note: str) -> str:
    return f"{detail} ({note})" if note else detail


# (finding_id, severity, title, impacts, checks)
_SINGLE_EVENT_SPECS: dict[tuple[str, str], tuple[str, str, str, list[str], list[str]]] = {
    ("runtime", "added"): (
        "dependency-added",
        "high",
        "Runtime dependency added",
        ["third-party executable code", "additional transitive dependencies"],
        _CHECKS_ADD,
    ),
    ("runtime", "removed"): (
        "dependency-removed",
        "medium",
        "Runtime dependency removed",
        [
            "runtime dependency surface changed; dependent functionality or fallbacks may require reassessment"
        ],
        ["dependency-graph-review", "regression-test-check"],
    ),
    ("dev", "added"): (
        "dev-dependency-added",
        "medium",
        "Development dependency added",
        [
            "third-party code in development, test, or build environment",
            "additional transitive build or test dependencies",
        ],
        _CHECKS_ADD,
    ),
    ("dev", "removed"): (
        "dev-dependency-removed",
        "low",
        "Development dependency removed",
        ["development, test, or verification tooling may have changed"],
        ["dependency-graph-review", "test-suite-review"],
    ),
    ("resolution", "added"): (
        "dependency-manifest-entry-changed",
        "medium",
        "Dependency resolution override changed",
        ["transitive dependency version resolution may have changed"],
        _CHECKS_LOCK,
    ),
    ("resolution", "removed"): (
        "dependency-manifest-entry-changed",
        "low",
        "Dependency resolution override changed",
        ["transitive dependency version resolution may have changed"],
        ["dependency-graph-review", "lockfile-integrity-check"],
    ),
    ("bundle", "added"): (
        "dependency-manifest-entry-changed",
        "medium",
        "Bundled dependency list changed",
        ["published package tarball bundling configuration may have changed"],
        ["package-bundling-review", "provenance-check"],
    ),
    ("bundle", "removed"): (
        "dependency-manifest-entry-changed",
        "low",
        "Bundled dependency list changed",
        ["published package tarball bundling configuration may have changed"],
        ["package-bundling-review"],
    ),
    ("unscoped", "added"): (
        "dependency-manifest-entry-changed",
        "medium",
        "Dependency manifest entry changed",
        [
            "dependency scope or third-party package set may have changed",
            "additional transitive dependencies may be introduced",
        ],
        _CHECKS_ADD,
    ),
    ("unscoped", "removed"): (
        "dependency-manifest-entry-changed",
        "low",
        "Dependency manifest entry changed",
        [
            "dependency manifest contents changed; verify dependent features and lockfiles"
        ],
        ["dependency-graph-review"],
    ),
}


def _single_event_detail(ev: DepEvent, action: str) -> str:
    if ev.scope == "runtime":
        return _with_note(f"Dependency '{ev.display}' was {action}", ev.note)
    if ev.scope == "dev":
        return _with_note(
            f"Development dependency '{ev.display}' was {action}", ev.note
        )
    if ev.scope == "resolution":
        section = ev.note or "overrides"
        return f"Resolution override entry '{ev.display}' in '{section}' was {action}"
    if ev.scope == "bundle":
        section = ev.note or "bundledDependencies"
        return f"Bundled dependency entry '{ev.display}' in '{section}' was {action}"
    return (
        f"Unscoped manifest entry '{ev.display}' was {action} "
        f"(enclosing section header not shown in diff hunk)"
    )


def _build_single_event_finding(
    file_diff: FileDiffProto, ev: DepEvent, *, action: str
) -> dict[str, Any]:
    finding_id, severity, title, impacts, checks = _SINGLE_EVENT_SPECS[
        (ev.scope, action)
    ]
    side = "new" if action == "added" else "old"
    evidence = [
        dep_line_evidence(file_diff, ev.line, _single_event_detail(ev, action), side=side)
    ]
    return _supply_chain_finding(finding_id, severity, title, evidence, impacts, checks)


_VERSION_CHANGE_SPECS: dict[str, tuple[str, str, str, list[str], list[str]]] = {
    "runtime": (
        "dependency-version-changed",
        "medium",
        "Runtime dependency version changed",
        [
            "third-party executable code version changed",
            "transitive dependencies or runtime behavior may have changed",
        ],
        [
            "dependency-vulnerability-scan",
            "licence-check",
            "changelog-and-compatibility-review",
        ],
    ),
    "dev": (
        "dev-dependency-version-changed",
        "low",
        "Development dependency version changed",
        ["development, test, or build behavior may change with updated package version"],
        _CHECKS_VER,
    ),
    "resolution": (
        "dependency-manifest-entry-changed",
        "medium",
        "Dependency resolution override changed",
        ["transitive dependency version resolution may have changed"],
        _CHECKS_LOCK,
    ),
    "unscoped": (
        "dependency-manifest-entry-changed",
        "medium",
        "Dependency manifest entry changed",
        ["resolved dependency version or transitive dependency graph may have changed"],
        _CHECKS_VER,
    ),
}


def _build_version_changed_finding(
    file_diff: FileDiffProto,
    rev: DepEvent,
    aev: DepEvent,
) -> dict[str, Any]:
    scope = rev.scope if rev.scope in _VERSION_CHANGE_SPECS else "unscoped"
    finding_id, severity, title, impacts, checks = _VERSION_CHANGE_SPECS[scope]
    if scope == "runtime":
        old_detail = f"Previous runtime dependency specification for '{rev.display}'"
        new_detail = f"Updated runtime dependency specification for '{aev.display}'"
    elif scope == "dev":
        old_detail = f"Previous development dependency specification for '{rev.display}'"
        new_detail = f"Updated development dependency specification for '{aev.display}'"
    elif scope == "resolution":
        section = aev.note or rev.note or "overrides"
        old_detail = f"Previous resolution override entry for '{rev.display}' in '{section}'"
        new_detail = f"Updated resolution override entry for '{aev.display}' in '{section}'"
    else:
        old_detail = (
            f"Previous unscoped manifest entry for '{rev.display}' "
            f"(enclosing section header not shown in diff hunk)"
        )
        new_detail = (
            f"Updated unscoped manifest entry for '{aev.display}' "
            f"(enclosing section header not shown in diff hunk)"
        )
    evidence = [
        dep_line_evidence(file_diff, rev.line, old_detail, side="old"),
        dep_line_evidence(file_diff, aev.line, new_detail, side="new"),
    ]
    return _supply_chain_finding(finding_id, severity, title, evidence, impacts, checks)


def _build_scope_changed_finding(
    file_diff: FileDiffProto,
    rev: DepEvent,
    aev: DepEvent,
) -> dict[str, Any]:
    spec_note = (
        f" (specification changed from '{rev.spec}' to '{aev.spec}')"
        if rev.spec != aev.spec
        else ""
    )
    if rev.scope == "runtime" and aev.scope == "dev":
        severity = "medium"
        title = "Dependency scope changed (runtime to dev)"
        impacts = [
            "dependency moved from runtime to development scope; verify package is not required at runtime",
        ]
        checks = ["dependency-graph-review", "regression-test-check"]
    else:
        severity = "high"
        title = "Dependency scope changed (dev to runtime)"
        impacts = [
            "previously development-only third-party executable code moved into runtime scope",
            "additional transitive runtime dependencies",
        ]
        checks = _CHECKS_ADD

    evidence = [
        dep_line_evidence(
            file_diff,
            rev.line,
            f"Dependency '{rev.display}' was in {rev.scope} scope before change{spec_note}",
            side="old",
        ),
        dep_line_evidence(
            file_diff,
            aev.line,
            f"Dependency '{aev.display}' is in {aev.scope} scope after change{spec_note}",
            side="new",
        ),
    ]
    return _supply_chain_finding(
        "dependency-scope-changed", severity, title, evidence, impacts, checks
    )


def build_lockfile_finding(
    file_diff: FileDiffProto,
    evidence: list[dict[str, Any]],
    *,
    has_companion_manifest: bool,
) -> dict[str, Any]:
    if has_companion_manifest:
        return _supply_chain_finding(
            "lockfile-changed",
            "low",
            "Lockfile dependency entry changed",
            evidence[:MAX_EVIDENCE_ITEMS],
            ["resolved direct or transitive package versions or hashes changed"],
            _CHECKS_LOCK,
        )
    return _supply_chain_finding(
        "lockfile-only-change",
        "medium",
        "Lock-file-only dependency change",
        evidence[:MAX_EVIDENCE_ITEMS],
        [
            "resolved direct or transitive package versions or hashes changed without a direct manifest change",
            "third-party executable code resolved at install time may have changed",
        ],
        [
            "dependency-vulnerability-scan",
            "lockfile-integrity-check",
            "provenance-check",
        ],
    )
