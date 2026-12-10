"""Evidence selection and finding construction for Python functional dependencies.

Restricts causal evidence for every call edge to provable AST-backed diff lines:
1. Direct change on the callee expression or call span (`call-changed`).
2. Changed import statement backing the call (`import-rebound`).
3. Changed enclosing `def`/`class` header (`scope-changed`).
4. Changed AST binding/shadowing/wildcard site for the call's alias in the
   caller's lexical scope chain (`shadowing-changed`).

Arbitrary function-body lines or unrelated file lines are never claimed as
shadowing evidence. When no causal diff evidence can be proven (outside a pure
non-`.py` <-> `.py` file rename), the finding is omitted and a limitation is
recorded on ``file_diff.limitations``.
"""

from __future__ import annotations

import io
import tokenize
from typing import Any, Sequence

from ._common import (
    MAX_EVIDENCE_ITEMS,
    LineProto,
    file_level_evidence,
    line_evidence,
    make_finding,
)
from .python_bindings import (
    CallEdge,
    ImportBinding,
    ModuleDependencies,
    NameBindingSite,
)

CATEGORY = "functional-dependency"


def is_python_path(path: str | None) -> bool:
    return path is not None and path.endswith(".py")


def file_label(file_diff: Any) -> str:
    return file_diff.new_path or file_diff.old_path or "<unknown>"


def side_path(file_diff: Any, side: str) -> str:
    if side == "old":
        return (
            file_diff.old_path
            if file_diff.old_path is not None
            else (file_diff.new_path or "")
        )
    return (
        file_diff.new_path
        if file_diff.new_path is not None
        else (file_diff.old_path or "")
    )


def add_limitation(file_diff: Any, message: str) -> None:
    limitations = getattr(file_diff, "limitations", None)
    if isinstance(limitations, list) and message not in limitations:
        limitations.append(message)


def is_python_extension_rename(file_diff: Any) -> bool:
    """Return True when a pure rename converted a file into or out of `.py`."""
    return (
        not file_diff.lines
        and file_diff.old_path is not None
        and file_diff.new_path is not None
        and file_diff.old_path != file_diff.new_path
        and (is_python_path(file_diff.old_path) != is_python_path(file_diff.new_path))
    )


def index_changed_lines(
    file_diff: Any,
) -> tuple[dict[int, LineProto], dict[int, LineProto]]:
    old_changed: dict[int, LineProto] = {
        ln.old_lineno: ln
        for ln in file_diff.lines
        if ln.kind == "-" and ln.old_lineno is not None
    }
    new_changed: dict[int, LineProto] = {
        ln.new_lineno: ln
        for ln in file_diff.lines
        if ln.kind == "+" and ln.new_lineno is not None
    }
    return (old_changed, new_changed)


def dedupe_lines(lines: Sequence[LineProto]) -> list[LineProto]:
    seen: set[tuple[str, int | None, int | None, str]] = set()
    result: list[LineProto] = []
    for ln in lines:
        key = (ln.kind, ln.old_lineno, ln.new_lineno, ln.text)
        if key not in seen:
            seen.add(key)
            result.append(ln)
    return result


def changed_lines_in_span(
    changed_map: dict[int, LineProto], start: int, end: int
) -> list[LineProto]:
    return [changed_map[n] for n in sorted(changed_map) if start <= n <= end]


def _line_code_tokens(text: str) -> list[tuple[int, str]]:
    """Lex a single line with stdlib `tokenize`, ignoring comments and strings."""
    tokens: list[tuple[int, str]] = []
    try:
        for tok in tokenize.generate_tokens(io.StringIO(text + "\n").readline):
            if tok.type in (tokenize.NAME, tokenize.OP):
                tokens.append((tok.type, tok.string))
    except (tokenize.TokenError, IndentationError):
        pass
    return tokens


def _has_token_sequence(
    tokens: Sequence[tuple[int, str]], target: Sequence[tuple[int, str]]
) -> bool:
    if not target or len(target) > len(tokens):
        return False
    width = len(target)
    for idx in range(len(tokens) - width + 1):
        if tuple(tokens[idx : idx + width]) == tuple(target):
            return True
    return False


def _name_tokens(dotted_name: str) -> tuple[tuple[int, str], ...]:
    if dotted_name == "*":
        return ((tokenize.OP, "*"),)
    parts = dotted_name.split(".")
    seq: list[tuple[int, str]] = []
    for idx, part in enumerate(parts):
        if idx > 0:
            seq.append((tokenize.OP, "."))
        if part:
            seq.append((tokenize.NAME, part))
    return tuple(seq)


def narrow_import_lines(
    lines: list[LineProto], binding: ImportBinding
) -> list[LineProto]:
    """Narrow multiline import diff lines to the line(s) naming `binding`."""
    if len(lines) <= 1:
        return lines

    tokenized = [(ln, _line_code_tokens(ln.text)) for ln in lines]

    if binding.alias != "*" and binding.alias != binding.imported_name:
        as_seq = ((tokenize.NAME, "as"), (tokenize.NAME, binding.alias))
        as_matches = [
            ln for ln, toks in tokenized if _has_token_sequence(toks, as_seq)
        ]
        if as_matches:
            return as_matches

    candidates: list[tuple[tuple[int, str], ...]] = []
    if binding.imported_name:
        candidates.append(_name_tokens(binding.imported_name))
    if binding.alias and binding.alias != binding.imported_name:
        candidates.append(_name_tokens(binding.alias))

    matched = [
        ln
        for ln, toks in tokenized
        if any(_has_token_sequence(toks, seq) for seq in candidates)
    ]
    return matched if matched else lines


def select_import_diff_lines(
    binding: ImportBinding,
    side: str,
    old_changed: dict[int, LineProto],
    new_changed: dict[int, LineProto],
) -> list[LineProto]:
    changed_map = new_changed if side == "new" else old_changed
    direct = changed_lines_in_span(changed_map, binding.lineno, binding.end_lineno)
    if direct:
        return narrow_import_lines(direct, binding)
    stmt_lines = changed_lines_in_span(
        changed_map, binding.stmt_lineno, binding.stmt_end_lineno
    )
    if stmt_lines:
        return narrow_import_lines(stmt_lines, binding)
    return []


def _matching_binding_site_lines(
    edges: Sequence[CallEdge],
    binding_sites: Sequence[NameBindingSite],
    changed_map: dict[int, LineProto],
) -> list[LineProto]:
    """Return changed lines intersecting AST binding/wildcard sites for these edges."""
    if not binding_sites or not changed_map:
        return []

    matched: list[LineProto] = []
    for edge in edges:
        alias = edge.via_binding.alias
        if not alias:
            continue
        scopes = (
            set(edge.lexical_scopes)
            if edge.lexical_scopes
            else {edge.caller_scope}
        )
        for site in binding_sites:
            if site.scope in scopes and (site.name == alias or site.name == "*"):
                matched.extend(
                    changed_lines_in_span(changed_map, site.lineno, site.end_lineno)
                )
    return dedupe_lines(matched)


def select_call_causal_evidence(
    edges: Sequence[CallEdge],
    side: str,
    old_changed: dict[int, LineProto],
    new_changed: dict[int, LineProto],
    *,
    same_side_binding_sites: Sequence[NameBindingSite] = (),
    opposite_side_binding_sites: Sequence[NameBindingSite] = (),
) -> tuple[list[LineProto], str]:
    """Return `(diff_lines, trigger)` using only provable AST causal spans.

    Returns `([], "unresolved")` when no call, import, scope-header, or
    AST-matched shadowing/wildcard binding diff line explains the edge change.
    """
    changed_map = new_changed if side == "new" else old_changed
    other_map = old_changed if side == "new" else new_changed

    # 1. Direct change on the callee expression (`call.func`) or call span.
    func_lines = dedupe_lines(
        [
            ln
            for edge in edges
            for ln in changed_lines_in_span(
                changed_map, edge.func_lineno, edge.func_end_lineno
            )
        ]
    )
    if func_lines:
        return (func_lines, "call-changed")

    call_lines = dedupe_lines(
        [
            ln
            for edge in edges
            for ln in changed_lines_in_span(changed_map, edge.lineno, edge.end_lineno)
        ]
    )
    if call_lines:
        return (call_lines, "call-changed")

    # 2. Unchanged call rebound by a changed import statement.
    import_lines = dedupe_lines(
        [
            ln
            for edge in edges
            for ln in select_import_diff_lines(
                edge.via_binding, side, old_changed, new_changed
            )
        ]
    )
    if import_lines:
        return (import_lines, "import-rebound")

    # 3. Enclosing `def`/`class` scope header changed on this side.
    header_lines: list[LineProto] = []
    for edge in edges:
        headers = (
            edge.enclosing_header_lines
            if edge.enclosing_header_lines
            else ((edge.scope_lineno,) if edge.scope_lineno is not None else ())
        )
        for header_ln in headers:
            header_lines.extend(changed_lines_in_span(changed_map, header_ln, header_ln))
    header_lines = dedupe_lines(header_lines)
    if header_lines:
        return (header_lines, "scope-changed")

    # 4. Provably matching AST binding/shadowing/wildcard site in lexical scope chain.
    shadow_lines = dedupe_lines(
        _matching_binding_site_lines(edges, opposite_side_binding_sites, other_map)
        + _matching_binding_site_lines(edges, same_side_binding_sites, changed_map)
    )
    if shadow_lines:
        return (shadow_lines, "shadowing-changed")

    return ([], "unresolved")


def build_import_finding(
    file_diff: Any,
    binding: ImportBinding,
    *,
    action: str,
    context: str,
    diff_lines: Sequence[LineProto],
) -> dict[str, Any]:
    side = "new" if action == "added" else "old"
    path = side_path(file_diff, side)
    is_partial = context == "partial-diff"

    if action == "added":
        finding_id = "functional-dependency-import-added"
        title = (
            "Visible import binding added (partial context)"
            if is_partial
            else "Import binding added"
        )
        detail = (
            f"Import binding '{binding.target}' (alias '{binding.alias}') in scope "
            f"'{binding.scope}' was added"
            + (" in visible diff lines (partial file context)" if is_partial else "")
        )
        impacts = [
            "module or scope gained a new import dependency; runtime initialization or symbol coupling may have changed"
        ]
    else:
        finding_id = "functional-dependency-import-removed"
        title = (
            "Visible import binding removed (partial context)"
            if is_partial
            else "Import binding removed"
        )
        detail = (
            f"Import binding '{binding.target}' (alias '{binding.alias}') in scope "
            f"'{binding.scope}' was removed"
            + (
                " in visible diff lines (partial file context; other imports outside shown hunks were not inspected)"
                if is_partial
                else ""
            )
        )
        impacts = [
            "visible import binding was removed in diff hunk; full file context was not available to verify whether other imports remain"
            if is_partial
            else "import dependency was removed from scope; verify dependent code paths and re-exports"
        ]

    evidence = (
        [line_evidence(file_diff, ln, detail) for ln in diff_lines[:MAX_EVIDENCE_ITEMS]]
        if diff_lines
        else [file_level_evidence(file_diff, detail, preferred_side=side)]
    )

    finding = make_finding(
        finding_id=finding_id,
        category=CATEGORY,
        severity="low",
        detection="deterministic",
        title=title,
        evidence=evidence,
        possible_impacts=impacts,
        suggested_checks=["functional-dependency-review", "import-boundary-check"],
    )
    finding["relation"] = {
        "kind": "import",
        "action": action,
        "file": path,
        "scope": binding.scope,
        "target": binding.target,
        "alias": binding.alias,
        "import_kind": binding.kind,
        "is_relative": binding.is_relative,
        "context": context,
    }
    return finding


def _call_detail(
    caller_scope: str,
    callee: str,
    via_alias: str,
    *,
    action: str,
    trigger: str,
    is_partial: bool,
) -> str:
    verb = "binding unchanged call" if action == "added" else "removing call dependency"
    prep = f"in '{caller_scope}' to '{callee}'" if action == "added" else f"from '{caller_scope}' to '{callee}'"

    if trigger == "import-rebound":
        detail = f"Import binding for '{via_alias}' changed, {verb} {prep}"
    elif trigger == "scope-changed":
        op = "adding" if action == "added" else "removing"
        detail = f"Enclosing scope '{caller_scope}' changed, {op} call dependency to '{callee}'"
    elif trigger == "shadowing-changed":
        if action == "added":
            detail = f"Binding/shadowing change in lexical scope of '{caller_scope}' bound call to imported callee '{callee}'"
        else:
            detail = f"Binding/shadowing change in lexical scope of '{caller_scope}' removed call dependency to imported callee '{callee}'"
    elif trigger == "file-renamed":
        op = "introduced" if action == "added" else "removed"
        detail = f"File rename {op} Python call dependency from '{caller_scope}' to '{callee}'"
    elif action == "added":
        detail = f"Call from '{caller_scope}' to imported callee '{callee}' was added"
    else:
        detail = (
            f"Visible call site from '{caller_scope}' to imported callee '{callee}' was removed in diff hunk"
            if is_partial
            else f"Call from '{caller_scope}' to imported callee '{callee}' was removed"
        )

    if is_partial:
        suffix = (
            " (partial file context)"
            if action == "added"
            else " (partial file context; other call sites outside shown hunks were not inspected)"
        )
        detail += suffix
    return detail


def build_call_finding(
    file_diff: Any,
    caller_scope: str,
    callee: str,
    via_binding: ImportBinding,
    *,
    action: str,
    trigger: str,
    context: str,
    diff_lines: Sequence[LineProto],
) -> dict[str, Any]:
    side = "new" if action == "added" else "old"
    path = side_path(file_diff, side)
    is_partial = context == "partial-diff"

    if action == "added":
        finding_id = "functional-dependency-call-added"
        severity = "medium"
        title = (
            "Visible imported call added (partial context)"
            if is_partial
            else "Imported call dependency added"
        )
        impacts = [
            "visible call to an imported dependency was added in diff hunk; full file context was not available"
            if is_partial
            else "caller scope now invokes an imported dependency; control flow, side effects, or error handling may have changed"
        ]
    else:
        finding_id = "functional-dependency-call-removed"
        severity = "low"
        title = (
            "Visible imported call removed (partial context)"
            if is_partial
            else "Imported call dependency removed"
        )
        impacts = [
            "visible call site to an imported dependency was removed in diff hunk; full file context was not available to determine whether other call sites remain"
            if is_partial
            else "caller scope no longer invokes this imported dependency; verify intended behavior and callers"
        ]

    detail = _call_detail(
        caller_scope,
        callee,
        via_binding.alias,
        action=action,
        trigger=trigger,
        is_partial=is_partial,
    )
    evidence = (
        [line_evidence(file_diff, ln, detail) for ln in diff_lines[:MAX_EVIDENCE_ITEMS]]
        if diff_lines
        else [file_level_evidence(file_diff, detail, preferred_side=side)]
    )

    finding = make_finding(
        finding_id=finding_id,
        category=CATEGORY,
        severity=severity,
        detection="deterministic",
        title=title,
        evidence=evidence,
        possible_impacts=impacts,
        suggested_checks=["functional-dependency-review", "call-site-behavior-check"],
    )
    finding["relation"] = {
        "kind": "call",
        "action": action,
        "file": path,
        "caller": caller_scope,
        "callee": callee,
        "via_target": via_binding.target,
        "via_alias": via_binding.alias,
        "trigger": trigger,
        "context": context,
    }
    return finding


def emit_call_edge_findings(
    file_diff: Any,
    old_calls: dict[tuple[str, str], list[CallEdge]],
    new_calls: dict[tuple[str, str], list[CallEdge]],
    old_changed: dict[int, LineProto],
    new_changed: dict[int, LineProto],
    *,
    context: str,
    old_binding_sites: Sequence[NameBindingSite] = (),
    new_binding_sites: Sequence[NameBindingSite] = (),
    record_unresolved_limitation: bool = True,
) -> list[dict[str, Any]]:
    """Emit deterministic added/removed unique call-edge findings with causal evidence."""
    findings: list[dict[str, Any]] = []
    allow_rename_fallback = is_python_extension_rename(file_diff)

    sides = (
        (
            "removed",
            "old",
            sorted(set(old_calls.keys()) - set(new_calls.keys())),
            old_calls,
            old_binding_sites,
            new_binding_sites,
        ),
        (
            "added",
            "new",
            sorted(set(new_calls.keys()) - set(old_calls.keys())),
            new_calls,
            new_binding_sites,
            old_binding_sites,
        ),
    )

    for action, side, keys, edge_map, same_sites, opp_sites in sides:
        path = side_path(file_diff, side)
        for caller_scope, callee in keys:
            edges = edge_map[(caller_scope, callee)]
            lines, trigger = select_call_causal_evidence(
                edges,
                side,
                old_changed,
                new_changed,
                same_side_binding_sites=same_sites,
                opposite_side_binding_sites=opp_sites,
            )
            if not lines:
                if allow_rename_fallback:
                    trigger = "file-renamed"
                else:
                    if record_unresolved_limitation:
                        add_limitation(
                            file_diff,
                            f"Omitted functional-dependency call edge ({action}) "
                            f"'{caller_scope}' -> '{callee}' in '{path}': "
                            f"no matching causal diff evidence could be attributed",
                        )
                    continue
            findings.append(
                build_call_finding(
                    file_diff,
                    caller_scope,
                    callee,
                    edges[0].via_binding,
                    action=action,
                    trigger=trigger,
                    context=context,
                    diff_lines=lines,
                )
            )
    return findings


def diff_module_dependencies(
    file_diff: Any,
    old_deps: ModuleDependencies,
    new_deps: ModuleDependencies,
    *,
    context: str,
) -> list[dict[str, Any]]:
    """Compute deterministic import and call findings from old vs new AST deps."""
    old_changed, new_changed = index_changed_lines(file_diff)
    allow_rename_fallback = is_python_extension_rename(file_diff)
    findings: list[dict[str, Any]] = []

    old_imports: dict[tuple[str, str, str], list[ImportBinding]] = {}
    for binding in old_deps.imports:
        old_imports.setdefault((binding.scope, binding.target, binding.alias), []).append(
            binding
        )

    new_imports: dict[tuple[str, str, str], list[ImportBinding]] = {}
    for binding in new_deps.imports:
        new_imports.setdefault((binding.scope, binding.target, binding.alias), []).append(
            binding
        )

    import_sides = (
        ("removed", "old", sorted(set(old_imports) - set(new_imports)), old_imports),
        ("added", "new", sorted(set(new_imports) - set(old_imports)), new_imports),
    )
    for action, side, keys, imp_map in import_sides:
        path = side_path(file_diff, side)
        for key in keys:
            bindings = imp_map[key]
            lines = dedupe_lines(
                [
                    ln
                    for binding in bindings
                    for ln in select_import_diff_lines(
                        binding, side, old_changed, new_changed
                    )
                ]
            )
            if not lines and not allow_rename_fallback:
                add_limitation(
                    file_diff,
                    f"Omitted functional-dependency import ({action}) "
                    f"'{bindings[0].target}' (alias '{bindings[0].alias}') in '{path}': "
                    f"no matching causal diff evidence could be attributed",
                )
                continue
            findings.append(
                build_import_finding(
                    file_diff,
                    bindings[0],
                    action=action,
                    context=context,
                    diff_lines=lines,
                )
            )

    old_calls: dict[tuple[str, str], list[CallEdge]] = {}
    for edge in old_deps.calls:
        old_calls.setdefault((edge.caller_scope, edge.callee), []).append(edge)

    new_calls: dict[tuple[str, str], list[CallEdge]] = {}
    for edge in new_deps.calls:
        new_calls.setdefault((edge.caller_scope, edge.callee), []).append(edge)

    findings.extend(
        emit_call_edge_findings(
            file_diff,
            old_calls,
            new_calls,
            old_changed,
            new_changed,
            context=context,
            old_binding_sites=old_deps.binding_sites,
            new_binding_sites=new_deps.binding_sites,
            record_unresolved_limitation=True,
        )
    )
    return findings
