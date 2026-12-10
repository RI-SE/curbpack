"""Conservative partial-diff Python extraction using stdlib `tokenize` and `ast`.

Used only when full old/new source snapshots are unavailable (or a side failed
full-file parsing). Uses `tokenize.generate_tokens` instead of ad hoc text
scanning to split hunks into syntactically complete logical statements, extract
directly visible import changes, and extract directly visible call matches inside
parseable column-0 hunks without claiming full dependency knowledge or absent
relations outside shown hunks.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
import io
import textwrap
import tokenize
from typing import Any, Iterator, Sequence

from ._common import LineProto, iter_hunks
from ._funcdep_evidence import (
    build_import_finding,
    dedupe_lines,
    emit_call_edge_findings,
    index_changed_lines,
    narrow_import_lines,
)
from .python_bindings import (
    MODULE_SCOPE,
    CallEdge,
    ImportBinding,
    NameBindingSite,
    extract_import_bindings_from_snippet,
    extract_module_dependencies,
)

UNKNOWN_SCOPE = "<unknown>"

_SKIP_TOKEN_TYPES = frozenset(
    {
        tokenize.ENCODING,
        tokenize.COMMENT,
        tokenize.NL,
        tokenize.INDENT,
        tokenize.DEDENT,
        tokenize.ENDMARKER,
    }
)


@dataclass(frozen=True)
class _VisibleImport:
    binding: ImportBinding
    prefix: str | None
    lines: tuple[LineProto, ...]


def _indent_width(text: str) -> int:
    expanded = text.expandtabs(4)
    return len(expanded) - len(expanded.lstrip(" "))


def _line_no(ln: LineProto, side: str) -> int:
    val = ln.old_lineno if side == "old" else ln.new_lineno
    return val if val is not None else 1


def _iter_logical_statements(
    side_lines: Sequence[LineProto],
) -> Iterator[tuple[list[tokenize.TokenInfo], int, int, int]]:
    """Yield `(tokens, start_line, end_line, indent)` for complete statements in a hunk.

    Uses Python's stdlib `tokenize.generate_tokens`, automatically ignoring
    comments and multiline string bodies and stopping cleanly on truncated
    multiline constructs (`TokenError` / `IndentationError`).
    """
    if not side_lines:
        return
    source = "".join(ln.text + "\n" for ln in side_lines)
    current: list[tokenize.TokenInfo] = []
    try:
        for tok in tokenize.generate_tokens(io.StringIO(source).readline):
            if tok.type == tokenize.NEWLINE:
                if current:
                    start_line = current[0].start[0]
                    end_line = current[-1].end[0]
                    indent = _indent_width(side_lines[start_line - 1].text)
                    yield (current, start_line, end_line, indent)
                    current = []
                continue
            if tok.type in _SKIP_TOKEN_TYPES:
                continue
            current.append(tok)
    except (tokenize.TokenError, IndentationError):
        return


def _def_or_class_name(tokens: Sequence[tokenize.TokenInfo]) -> str | None:
    if not tokens or tokens[0].type != tokenize.NAME:
        return None
    if (
        tokens[0].string in ("def", "class")
        and len(tokens) >= 2
        and tokens[1].type == tokenize.NAME
    ):
        return tokens[1].string
    if (
        tokens[0].string == "async"
        and len(tokens) >= 3
        and tokens[1].type == tokenize.NAME
        and tokens[1].string == "def"
        and tokens[2].type == tokenize.NAME
    ):
        return tokens[2].string
    return None


def _module_assigned_name(tokens: Sequence[tokenize.TokenInfo]) -> str | None:
    if len(tokens) < 2 or tokens[0].type != tokenize.NAME:
        return None
    if tokens[1].type == tokenize.OP and tokens[1].string == "=":
        return tokens[0].string
    if tokens[1].type == tokenize.OP and tokens[1].string == ":":
        if any(tok.type == tokenize.OP and tok.string == "=" for tok in tokens[2:]):
            return tokens[0].string
    return None


def _extract_visible_imports(
    side_lines: Sequence[LineProto], side: str
) -> tuple[list[_VisibleImport], set[str], bool]:
    """Extract syntactically complete visible import statements from one hunk side."""
    visible: list[_VisibleImport] = []
    module_shadowed: set[str] = set()
    has_module_wildcard = False

    anchored = False
    scope_stack: list[tuple[int, str]] = []

    for tokens, start_line, end_line, indent in _iter_logical_statements(side_lines):
        first = tokens[0]
        def_name = _def_or_class_name(tokens)

        if indent == 0:
            anchored = True
            scope_stack = []
            if def_name is not None:
                scope_stack.append((0, def_name))
                module_shadowed.add(def_name)
            else:
                assigned = _module_assigned_name(tokens)
                if assigned is not None:
                    module_shadowed.add(assigned)
        elif anchored:
            scope_stack = [(ind, name) for ind, name in scope_stack if ind < indent]
            if def_name is not None:
                scope_stack.append((indent, def_name))

        if first.type != tokenize.NAME or first.string not in ("import", "from"):
            continue

        stmt_lines = tuple(side_lines[start_line - 1 : end_line])
        if indent == 0:
            scope = MODULE_SCOPE
        elif anchored:
            enclosing = [name for ind, name in scope_stack if ind < indent]
            scope = ".".join(enclosing) if enclosing else MODULE_SCOPE
        else:
            scope = UNKNOWN_SCOPE

        snippet = textwrap.dedent("\n".join(item.text for item in stmt_lines))
        try:
            parsed = extract_import_bindings_from_snippet(snippet, scope=scope)
        except (SyntaxError, ValueError):
            continue

        real_start = _line_no(stmt_lines[0], side)
        real_end = _line_no(stmt_lines[-1], side)
        for binding, prefix in parsed:
            alias_rel_start = max(1, binding.lineno) - 1
            alias_rel_end = max(1, binding.end_lineno) - 1
            real_alias_start = (
                _line_no(stmt_lines[alias_rel_start], side)
                if alias_rel_start < len(stmt_lines)
                else real_start
            )
            real_alias_end = (
                _line_no(stmt_lines[alias_rel_end], side)
                if alias_rel_end < len(stmt_lines)
                else real_end
            )
            remapped = replace(
                binding,
                lineno=real_alias_start,
                end_lineno=real_alias_end,
                stmt_lineno=real_start,
                stmt_end_lineno=real_end,
            )
            visible.append(_VisibleImport(binding=remapped, prefix=prefix, lines=stmt_lines))
            if indent == 0:
                if prefix is None:
                    has_module_wildcard = True
                else:
                    module_shadowed.discard(remapped.alias)

    return (visible, module_shadowed, has_module_wildcard)


def _hunk_starts_at_col_zero(side_lines: Sequence[LineProto]) -> bool:
    for ln in side_lines:
        stripped = ln.text.strip()
        if not stripped or stripped.startswith("#"):
            continue
        return _indent_width(ln.text) == 0
    return True


def _map_hunk_lineno(
    ast_lineno: int | None, side_lines: Sequence[LineProto], side: str
) -> int | None:
    if ast_lineno is None or not side_lines:
        return None
    idx = ast_lineno - 1
    if 0 <= idx < len(side_lines):
        return _line_no(side_lines[idx], side)
    return _line_no(side_lines[-1], side)


def _remap_hunk_calls(
    calls: Sequence[CallEdge],
    side_lines: Sequence[LineProto],
    side: str,
    seeded_bindings: set[ImportBinding],
) -> list[CallEdge]:
    """Map hunk-local AST line numbers back to real file line numbers."""
    remapped: list[CallEdge] = []
    for edge in calls:
        via = edge.via_binding
        if via not in seeded_bindings:
            via = replace(
                via,
                lineno=_map_hunk_lineno(via.lineno, side_lines, side) or 1,
                end_lineno=_map_hunk_lineno(via.end_lineno, side_lines, side) or 1,
                stmt_lineno=_map_hunk_lineno(via.stmt_lineno, side_lines, side) or 1,
                stmt_end_lineno=_map_hunk_lineno(via.stmt_end_lineno, side_lines, side)
                or 1,
            )
        remapped.append(
            replace(
                edge,
                lineno=_map_hunk_lineno(edge.lineno, side_lines, side) or 1,
                end_lineno=_map_hunk_lineno(edge.end_lineno, side_lines, side) or 1,
                func_lineno=_map_hunk_lineno(edge.func_lineno, side_lines, side) or 1,
                func_end_lineno=_map_hunk_lineno(edge.func_end_lineno, side_lines, side)
                or 1,
                via_binding=via,
                scope_lineno=_map_hunk_lineno(edge.scope_lineno, side_lines, side),
                scope_end_lineno=_map_hunk_lineno(
                    edge.scope_end_lineno, side_lines, side
                ),
                enclosing_header_lines=tuple(
                    mapped
                    for ln in edge.enclosing_header_lines
                    for mapped in (_map_hunk_lineno(ln, side_lines, side),)
                    if mapped is not None
                ),
            )
        )
    return remapped


def _remap_binding_sites(
    sites: Sequence[NameBindingSite], side_lines: Sequence[LineProto], side: str
) -> list[NameBindingSite]:
    return [
        replace(
            site,
            lineno=_map_hunk_lineno(site.lineno, side_lines, side) or 1,
            end_lineno=_map_hunk_lineno(site.end_lineno, side_lines, side) or 1,
        )
        for site in sites
    ]


def _build_module_import_seeds(
    visible_imports: Sequence[_VisibleImport],
    module_shadowed: set[str],
    has_module_wildcard: bool,
) -> tuple[list[tuple[ImportBinding, str]], list[str]]:
    """Build non-conflicting visible `<module>` import seeds for partial hunk parsing."""
    if has_module_wildcard:
        # Cross-hunk ordering relative to `from ... import *` is unknown: do not seed.
        return ([], sorted(module_shadowed))

    by_alias: dict[str, list[tuple[ImportBinding, str]]] = {}
    for item in visible_imports:
        if item.binding.scope != MODULE_SCOPE or item.prefix is None:
            continue
        by_alias.setdefault(item.binding.alias, []).append((item.binding, item.prefix))

    seeds: list[tuple[ImportBinding, str]] = []
    shadowed = set(module_shadowed)
    for alias in sorted(by_alias):
        entries = by_alias[alias]
        prefixes = {prefix for _, prefix in entries}
        if len(prefixes) > 1 or alias in shadowed:
            shadowed.add(alias)
            continue
        seeds.extend(entries)
    return (seeds, sorted(shadowed))


def analyse_partial_diff(file_diff: Any) -> list[dict[str, Any]]:
    """Conservatively report only directly visible changes from raw diff hunks."""
    if not file_diff.lines:
        return []

    old_changed, new_changed = index_changed_lines(file_diff)
    hunk_sides: list[tuple[list[LineProto], list[LineProto]]] = []
    old_visible_imports: list[_VisibleImport] = []
    new_visible_imports: list[_VisibleImport] = []
    old_shadowed: set[str] = set()
    new_shadowed: set[str] = set()
    old_wildcard = False
    new_wildcard = False

    for hunk in iter_hunks(file_diff.lines):
        old_lines = [ln for ln in hunk if ln.kind in (" ", "-")]
        new_lines = [ln for ln in hunk if ln.kind in (" ", "+")]
        hunk_sides.append((old_lines, new_lines))

        old_imp, old_shad, old_wc = _extract_visible_imports(old_lines, "old")
        new_imp, new_shad, new_wc = _extract_visible_imports(new_lines, "new")
        old_visible_imports.extend(old_imp)
        new_visible_imports.extend(new_imp)
        old_shadowed.update(old_shad)
        new_shadowed.update(new_shad)
        old_wildcard = old_wildcard or old_wc
        new_wildcard = new_wildcard or new_wc

    findings: list[dict[str, Any]] = []

    # 1. Directly visible import binding changes.
    old_imp_by_key: dict[tuple[str, str, str], list[_VisibleImport]] = {}
    for item in old_visible_imports:
        key = (item.binding.scope, item.binding.target, item.binding.alias)
        old_imp_by_key.setdefault(key, []).append(item)

    new_imp_by_key: dict[tuple[str, str, str], list[_VisibleImport]] = {}
    for item in new_visible_imports:
        key = (item.binding.scope, item.binding.target, item.binding.alias)
        new_imp_by_key.setdefault(key, []).append(item)

    import_sides = (
        ("removed", "-", sorted(set(old_imp_by_key) - set(new_imp_by_key)), old_imp_by_key),
        ("added", "+", sorted(set(new_imp_by_key) - set(old_imp_by_key)), new_imp_by_key),
    )
    for action, marker, keys, imp_map in import_sides:
        for key in keys:
            items = imp_map[key]
            changed = dedupe_lines(
                [ln for item in items for ln in item.lines if ln.kind == marker]
            )
            if not changed:
                continue
            narrowed = narrow_import_lines(changed, items[0].binding)
            findings.append(
                build_import_finding(
                    file_diff,
                    items[0].binding,
                    action=action,
                    context="partial-diff",
                    diff_lines=narrowed,
                )
            )

    # 2. Directly visible call matches inside parseable top-level hunks only.
    old_seeds, old_seed_shadowed = _build_module_import_seeds(
        old_visible_imports, old_shadowed, old_wildcard
    )
    new_seeds, new_seed_shadowed = _build_module_import_seeds(
        new_visible_imports, new_shadowed, new_wildcard
    )
    old_seeded_set = {b for b, _ in old_seeds}
    new_seeded_set = {b for b, _ in new_seeds}

    old_calls_by_key: dict[tuple[str, str], list[CallEdge]] = {}
    new_calls_by_key: dict[tuple[str, str], list[CallEdge]] = {}
    old_sites: list[NameBindingSite] = []
    new_sites: list[NameBindingSite] = []

    for old_lines, new_lines in hunk_sides:
        if not (
            _hunk_starts_at_col_zero(old_lines) and _hunk_starts_at_col_zero(new_lines)
        ):
            continue
        old_src = "\n".join(ln.text for ln in old_lines) + ("\n" if old_lines else "")
        new_src = "\n".join(ln.text for ln in new_lines) + ("\n" if new_lines else "")
        try:
            old_deps = extract_module_dependencies(
                old_src,
                seed_module_imports=old_seeds,
                seed_module_shadowed=old_seed_shadowed,
            )
            new_deps = extract_module_dependencies(
                new_src,
                seed_module_imports=new_seeds,
                seed_module_shadowed=new_seed_shadowed,
            )
        except (SyntaxError, ValueError):
            continue

        old_sites.extend(_remap_binding_sites(old_deps.binding_sites, old_lines, "old"))
        new_sites.extend(_remap_binding_sites(new_deps.binding_sites, new_lines, "new"))
        for edge in _remap_hunk_calls(old_deps.calls, old_lines, "old", old_seeded_set):
            old_calls_by_key.setdefault((edge.caller_scope, edge.callee), []).append(edge)
        for edge in _remap_hunk_calls(new_deps.calls, new_lines, "new", new_seeded_set):
            new_calls_by_key.setdefault((edge.caller_scope, edge.callee), []).append(edge)

    findings.extend(
        emit_call_edge_findings(
            file_diff,
            old_calls_by_key,
            new_calls_by_key,
            old_changed,
            new_changed,
            context="partial-diff",
            old_binding_sites=old_sites,
            new_binding_sites=new_sites,
            record_unresolved_limitation=False,
        )
    )
    return findings
