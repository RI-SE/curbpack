"""Conservative stdlib AST analyzer for Python import bindings and call edges.

Inspects Python source text without executing code, resolving only static import
bindings (aliases, dotted imports, relative import syntax) and calls rooted at an
unshadowed, unambiguous imported binding. Calls on local variables, parameters,
non-imported receivers, shadowed names, wildcard-ambiguous bindings, conflicting
conditional imports, or dynamic callees are recorded as unresolved rather than
guessed.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass
from typing import Any, Sequence

MODULE_SCOPE = "<module>"


@dataclass(frozen=True)
class ImportBinding:
    """One static import binding within a Python scope."""

    scope: str
    target: str
    alias: str
    kind: str  # "import" | "import_from"
    is_relative: bool
    level: int
    lineno: int
    end_lineno: int
    stmt_lineno: int
    stmt_end_lineno: int
    imported_name: str


@dataclass(frozen=True)
class NameBindingSite:
    """One AST binding/shadowing/wildcard site for provable causal attribution."""

    scope: str
    name: str  # identifier name, or "*" for wildcard imports
    lineno: int
    end_lineno: int
    kind: str  # "local" | "param" | "import" | "wildcard_import" | "scope_decl"


@dataclass(frozen=True)
class CallEdge:
    """One static call site resolved through an active import binding."""

    caller_scope: str
    callee: str
    lineno: int
    end_lineno: int
    func_lineno: int
    func_end_lineno: int
    via_binding: ImportBinding
    scope_lineno: int | None
    scope_end_lineno: int | None
    enclosing_header_lines: tuple[int, ...] = ()
    lexical_scopes: tuple[str, ...] = ()


@dataclass(frozen=True)
class UnresolvedCall:
    """One call site that was intentionally left unresolved."""

    caller_scope: str
    expr: str
    reason: str
    lineno: int


@dataclass(frozen=True)
class ModuleDependencies:
    """Extracted static imports, resolved imported calls, unresolved calls, and binding sites."""

    imports: tuple[ImportBinding, ...]
    calls: tuple[CallEdge, ...]
    unresolved_calls: tuple[UnresolvedCall, ...]
    has_star_import: bool
    binding_sites: tuple[NameBindingSite, ...] = ()


@dataclass(frozen=True)
class _ImportSlot:
    prefix: str
    bindings: tuple[ImportBinding, ...]


@dataclass(frozen=True)
class _LocalSlot:
    pass


@dataclass(frozen=True)
class _AmbiguousSlot:
    reason: str = "ambiguous_import"


_Slot = Any  # _ImportSlot | _LocalSlot | _AmbiguousSlot
_Env = dict[str, _Slot]


@dataclass
class _ScopeFrame:
    kind: str  # "module" | "function" | "class" | "lambda" | "comprehension"
    qualified_name: str
    env: _Env
    lineno: int | None = None
    end_lineno: int | None = None
    global_names: frozenset[str] = frozenset()
    nonlocal_names: frozenset[str] = frozenset()


def _node_span(node: ast.AST) -> tuple[int, int]:
    lineno = getattr(node, "lineno", 1) or 1
    end_lineno = getattr(node, "end_lineno", None)
    if end_lineno is None or end_lineno < lineno:
        end_lineno = lineno
    return (lineno, end_lineno)


def _merge_slots(left: _Slot | None, right: _Slot | None) -> _Slot | None:
    if left is None:
        return right
    if right is None:
        return left
    if left == right:
        return left
    if (
        isinstance(left, _ImportSlot)
        and isinstance(right, _ImportSlot)
        and left.prefix == right.prefix
    ):
        merged = list(left.bindings)
        for binding in right.bindings:
            if binding not in merged:
                merged.append(binding)
        return _ImportSlot(prefix=left.prefix, bindings=tuple(merged))
    if isinstance(left, _LocalSlot) and isinstance(right, _LocalSlot):
        return _LocalSlot()
    if isinstance(left, _AmbiguousSlot) and left.reason == "wildcard_import_ambiguous":
        return left
    if isinstance(right, _AmbiguousSlot) and right.reason == "wildcard_import_ambiguous":
        return right
    return _AmbiguousSlot()


def _merge_envs(envs: Sequence[_Env]) -> _Env:
    if not envs:
        return {}
    keys: set[str] = set()
    for env in envs:
        keys.update(env.keys())
    merged: _Env = {}
    for name in sorted(keys):
        acc: _Slot | None = None
        for env in envs:
            slot = env.get(name)
            if slot is None and name != "*" and "*" in env:
                slot = env["*"]
            acc = _merge_slots(acc, slot)
        if acc is not None:
            merged[name] = acc
    return merged


def _iter_target_name_nodes(target: ast.AST) -> list[ast.Name]:
    """Return `ast.Name` nodes directly bound by an assignment/loop/with target."""
    if isinstance(target, ast.Name):
        return [target]
    if isinstance(target, (ast.Tuple, ast.List)):
        out: list[ast.Name] = []
        for elt in target.elts:
            out.extend(_iter_target_name_nodes(elt))
        return out
    if isinstance(target, ast.Starred):
        return _iter_target_name_nodes(target.value)
    return []


def _extract_target_names(target: ast.AST) -> list[str]:
    return [node.id for node in _iter_target_name_nodes(target)]


def _iter_arg_nodes(args: ast.arguments) -> list[ast.arg]:
    nodes: list[ast.arg] = []
    nodes.extend(getattr(args, "posonlyargs", ()))
    nodes.extend(args.args)
    if args.vararg is not None:
        nodes.append(args.vararg)
    nodes.extend(args.kwonlyargs)
    if args.kwarg is not None:
        nodes.append(args.kwarg)
    return nodes


def _extract_match_pattern_names(pattern: ast.AST) -> list[tuple[str, int, int]]:
    """Support Python 3.10+ match/case pattern bindings without requiring 3.10."""
    entries: list[tuple[str, int, int]] = []
    lineno, end_lineno = _node_span(pattern)
    for attr in ("name", "rest"):
        val = getattr(pattern, attr, None)
        if isinstance(val, str) and val != "_":
            entries.append((val, lineno, end_lineno))
    for child in ast.iter_child_nodes(pattern):
        entries.extend(_extract_match_pattern_names(child))
    return entries


def _scan_function_locals(
    stmts: Sequence[ast.stmt],
) -> tuple[set[str], set[str], set[str]]:
    """Scan a function body for statically bound local, global, and nonlocal names."""
    local_names: set[str] = set()
    global_names: set[str] = set()
    nonlocal_names: set[str] = set()

    def scan_expr(node: ast.AST) -> None:
        if isinstance(node, ast.Lambda):
            for default in node.args.defaults:
                scan_expr(default)
            for kw_default in node.args.kw_defaults:
                if kw_default is not None:
                    scan_expr(kw_default)
            return
        if isinstance(node, ast.NamedExpr):
            local_names.add(node.target.id)
        for child in ast.iter_child_nodes(node):
            scan_expr(child)

    def scan_stmts(body: Sequence[ast.stmt]) -> None:
        for stmt in body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                local_names.add(stmt.name)
                for dec in stmt.decorator_list:
                    scan_expr(dec)
                if isinstance(stmt, ast.ClassDef):
                    for base in stmt.bases:
                        scan_expr(base)
                    for kw in stmt.keywords:
                        scan_expr(kw.value)
                else:
                    for default in stmt.args.defaults:
                        scan_expr(default)
                    for kw_default in stmt.args.kw_defaults:
                        if kw_default is not None:
                            scan_expr(kw_default)
                continue
            if isinstance(stmt, ast.Global):
                global_names.update(stmt.names)
                continue
            if isinstance(stmt, ast.Nonlocal):
                nonlocal_names.update(stmt.names)
                continue
            if isinstance(stmt, ast.Import):
                for alias in stmt.names:
                    local_names.add(alias.asname or alias.name.split(".", 1)[0])
                continue
            if isinstance(stmt, ast.ImportFrom):
                for alias in stmt.names:
                    if alias.name != "*":
                        local_names.add(alias.asname or alias.name)
                continue
            if isinstance(stmt, ast.Assign):
                for target in stmt.targets:
                    local_names.update(_extract_target_names(target))
                scan_expr(stmt.value)
                continue
            if isinstance(stmt, ast.AnnAssign):
                if isinstance(stmt.target, ast.Name) and stmt.simple:
                    local_names.add(stmt.target.id)
                if stmt.value is not None:
                    scan_expr(stmt.value)
                continue
            if isinstance(stmt, ast.AugAssign):
                local_names.update(_extract_target_names(stmt.target))
                scan_expr(stmt.value)
                continue
            if isinstance(stmt, ast.Delete):
                for target in stmt.targets:
                    local_names.update(_extract_target_names(target))
                continue
            if isinstance(stmt, (ast.For, ast.AsyncFor)):
                local_names.update(_extract_target_names(stmt.target))
                scan_expr(stmt.iter)
                scan_stmts(stmt.body)
                scan_stmts(stmt.orelse)
                continue
            if isinstance(stmt, (ast.While, ast.If)):
                scan_expr(stmt.test)
                scan_stmts(stmt.body)
                scan_stmts(stmt.orelse)
                continue
            if isinstance(stmt, (ast.With, ast.AsyncWith)):
                for item in stmt.items:
                    scan_expr(item.context_expr)
                    if item.optional_vars is not None:
                        local_names.update(_extract_target_names(item.optional_vars))
                scan_stmts(stmt.body)
                continue
            if isinstance(stmt, ast.Try) or type(stmt).__name__ in ("Match", "TryStar"):
                for child in ast.iter_child_nodes(stmt):
                    if isinstance(child, ast.stmt):
                        scan_stmts([child])
                    elif isinstance(child, ast.ExceptHandler):
                        if child.type is not None:
                            scan_expr(child.type)
                        if child.name:
                            local_names.add(child.name)
                        scan_stmts(child.body)
                    elif type(child).__name__ == "match_case":
                        pattern = getattr(child, "pattern", None)
                        if pattern is not None:
                            local_names.update(
                                name for name, _, _ in _extract_match_pattern_names(pattern)
                            )
                        guard = getattr(child, "guard", None)
                        if guard is not None:
                            scan_expr(guard)
                        scan_stmts(getattr(child, "body", ()))
                    elif isinstance(child, ast.expr):
                        scan_expr(child)
                continue
            for child in ast.iter_child_nodes(stmt):
                if isinstance(child, ast.expr):
                    scan_expr(child)

    scan_stmts(stmts)
    return (local_names, global_names, nonlocal_names)


def _extract_call_chain(func_node: ast.expr) -> tuple[str, tuple[str, ...]] | None:
    """Return `(root_name, attrs)` for a static Name/Attribute chain, else None."""
    attrs: list[str] = []
    cur: ast.expr = func_node
    while isinstance(cur, ast.Attribute):
        attrs.append(cur.attr)
        cur = cur.value
    if isinstance(cur, ast.Name):
        attrs.reverse()
        return (cur.id, tuple(attrs))
    return None


def _select_via_binding(slot: _ImportSlot, callee: str) -> ImportBinding:
    """Choose the most specific import binding backing a resolved callee."""
    best = slot.bindings[0]
    best_len = -1
    for binding in slot.bindings:
        if callee == binding.target or callee.startswith(binding.target + "."):
            if len(binding.target) > best_len:
                best = binding
                best_len = len(binding.target)
    return best


def _build_import_bindings(
    stmt: ast.Import | ast.ImportFrom,
    scope: str,
) -> list[tuple[ImportBinding, str | None]]:
    """Build `(ImportBinding, prefix_or_None)` entries for one import statement."""
    stmt_lineno, stmt_end_lineno = _node_span(stmt)
    results: list[tuple[ImportBinding, str | None]] = []

    if isinstance(stmt, ast.Import):
        for alias in stmt.names:
            alias_lineno = getattr(alias, "lineno", None) or stmt_lineno
            alias_end = getattr(alias, "end_lineno", None) or stmt_end_lineno
            bound_name = alias.asname or alias.name.split(".", 1)[0]
            prefix = alias.name if alias.asname else bound_name
            binding = ImportBinding(
                scope=scope,
                target=alias.name,
                alias=bound_name,
                kind="import",
                is_relative=False,
                level=0,
                lineno=alias_lineno,
                end_lineno=alias_end,
                stmt_lineno=stmt_lineno,
                stmt_end_lineno=stmt_end_lineno,
                imported_name=alias.name,
            )
            results.append((binding, prefix))
        return results

    level = stmt.level or 0
    dots = "." * level
    module = stmt.module or ""
    for alias in stmt.names:
        alias_lineno = getattr(alias, "lineno", None) or stmt_lineno
        alias_end = getattr(alias, "end_lineno", None) or stmt_end_lineno
        target = f"{dots}{module}.{alias.name}" if module else f"{dots}{alias.name}"
        is_star = alias.name == "*"
        binding = ImportBinding(
            scope=scope,
            target=target,
            alias="*" if is_star else (alias.asname or alias.name),
            kind="import_from",
            is_relative=(level > 0),
            level=level,
            lineno=alias_lineno,
            end_lineno=alias_end,
            stmt_lineno=stmt_lineno,
            stmt_end_lineno=stmt_end_lineno,
            imported_name=alias.name,
        )
        results.append((binding, None if is_star else target))
    return results


def _bind_import_in_env(
    env: _Env,
    binding: ImportBinding,
    prefix: str | None,
) -> None:
    if prefix is None:
        # Wildcard import can overwrite any prior imported name in this scope.
        wildcard_slot = _AmbiguousSlot(reason="wildcard_import_ambiguous")
        for name, slot in list(env.items()):
            if isinstance(slot, _ImportSlot):
                env[name] = wildcard_slot
        env["*"] = wildcard_slot
        return

    new_slot = _ImportSlot(prefix=prefix, bindings=(binding,))
    existing = env.get(binding.alias)
    if (
        isinstance(existing, _ImportSlot)
        and existing.prefix == prefix
        and binding.kind == "import"
        and binding.alias == prefix
    ):
        bindings = list(existing.bindings)
        if binding not in bindings:
            bindings.append(binding)
        env[binding.alias] = _ImportSlot(prefix=prefix, bindings=tuple(bindings))
    else:
        env[binding.alias] = new_slot


class _DependencyAnalyzer:
    """Two-pass-per-scope static Python dependency extractor."""

    def __init__(
        self,
        seed_module_imports: Sequence[tuple[ImportBinding, str]] = (),
        seed_module_shadowed: Sequence[str] = (),
    ) -> None:
        self.imports: list[ImportBinding] = []
        self.calls: list[CallEdge] = []
        self.unresolved_calls: list[UnresolvedCall] = []
        self.binding_sites: list[NameBindingSite] = []
        self.has_star_import: bool = False
        self._frames: list[_ScopeFrame] = []
        self._seed_module_imports = tuple(seed_module_imports)
        self._seed_module_shadowed = frozenset(seed_module_shadowed)

    def analyze(self, tree: ast.Module) -> ModuleDependencies:
        initial_env: _Env = {}
        for binding, prefix in self._seed_module_imports:
            _bind_import_in_env(initial_env, binding, prefix)
        for shadowed_name in self._seed_module_shadowed:
            initial_env[shadowed_name] = _LocalSlot()

        module_frame = _ScopeFrame(
            kind="module",
            qualified_name=MODULE_SCOPE,
            env=initial_env,
        )
        self._frames.append(module_frame)
        try:
            self._run_scope_body(tree.body)
        finally:
            self._frames.pop()

        return ModuleDependencies(
            imports=tuple(self.imports),
            calls=tuple(self.calls),
            unresolved_calls=tuple(self.unresolved_calls),
            has_star_import=self.has_star_import,
            binding_sites=tuple(self.binding_sites),
        )

    def _current_frame(self) -> _ScopeFrame:
        return self._frames[-1]

    def _current_named_frame(self) -> _ScopeFrame:
        for frame in reversed(self._frames):
            if frame.kind in ("module", "function", "class"):
                return frame
        return self._frames[0]

    def _current_scope_name(self) -> str:
        return self._current_named_frame().qualified_name

    def _lexical_scope_names(self) -> tuple[str, ...]:
        """Return qualified names of scopes visible to lexical lookup from here."""
        names: list[str] = []
        top_idx = len(self._frames) - 1
        for idx in range(top_idx, -1, -1):
            frame = self._frames[idx]
            if frame.kind == "class" and idx != top_idx:
                continue
            if frame.qualified_name not in names:
                names.append(frame.qualified_name)
        return tuple(names)

    def _child_qualified_name(self, name: str) -> str:
        parent = self._current_scope_name()
        return name if parent == MODULE_SCOPE else f"{parent}.{name}"

    def _non_comprehension_frame(self) -> _ScopeFrame:
        for frame in reversed(self._frames):
            if frame.kind != "comprehension":
                return frame
        return self._frames[0]

    def _record_binding(
        self,
        name: str,
        lineno: int,
        end_lineno: int,
        kind: str,
        *,
        scope: str | None = None,
    ) -> None:
        self.binding_sites.append(
            NameBindingSite(
                scope=scope if scope is not None else self._current_scope_name(),
                name=name,
                lineno=lineno,
                end_lineno=end_lineno,
                kind=kind,
            )
        )

    def _bind_local_target(self, target: ast.AST, frame: _ScopeFrame) -> None:
        for name_node in _iter_target_name_nodes(target):
            frame.env[name_node.id] = _LocalSlot()
            lineno, end_lineno = _node_span(name_node)
            self._record_binding(name_node.id, lineno, end_lineno, "local")

    def _run_scope_body(self, stmts: Sequence[ast.stmt]) -> None:
        deferred: list[ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef] = []
        self._visit_block(stmts, deferred)
        for def_node in deferred:
            if isinstance(def_node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self._visit_function_body(def_node)
            else:
                self._visit_class_body(def_node)

    def _visit_block(
        self,
        stmts: Sequence[ast.stmt],
        deferred: list[ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef],
    ) -> None:
        for stmt in stmts:
            self._visit_stmt(stmt, deferred)

    def _visit_stmt(
        self,
        stmt: ast.stmt,
        deferred: list[ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef],
    ) -> None:
        frame = self._current_frame()

        if isinstance(stmt, (ast.Import, ast.ImportFrom)):
            scope_name = self._current_scope_name()
            for binding, prefix in _build_import_bindings(stmt, scope_name):
                self.imports.append(binding)
                if prefix is None:
                    self.has_star_import = True
                    self._record_binding(
                        "*",
                        binding.stmt_lineno,
                        binding.stmt_end_lineno,
                        "wildcard_import",
                        scope=scope_name,
                    )
                else:
                    self._record_binding(
                        binding.alias,
                        binding.stmt_lineno,
                        binding.stmt_end_lineno,
                        "import",
                        scope=scope_name,
                    )
                _bind_import_in_env(frame.env, binding, prefix)
            return

        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for dec in stmt.decorator_list:
                self._visit_expr(dec)
            for default in stmt.args.defaults:
                self._visit_expr(default)
            for kw_default in stmt.args.kw_defaults:
                if kw_default is not None:
                    self._visit_expr(kw_default)
            for arg in _iter_arg_nodes(stmt.args):
                if arg.annotation is not None:
                    self._visit_expr(arg.annotation)
            if stmt.returns is not None:
                self._visit_expr(stmt.returns)
            frame.env[stmt.name] = _LocalSlot()
            self._record_binding(stmt.name, stmt.lineno, stmt.lineno, "local")
            deferred.append(stmt)
            return

        if isinstance(stmt, ast.ClassDef):
            for dec in stmt.decorator_list:
                self._visit_expr(dec)
            for base in stmt.bases:
                self._visit_expr(base)
            for kw in stmt.keywords:
                self._visit_expr(kw.value)
            frame.env[stmt.name] = _LocalSlot()
            self._record_binding(stmt.name, stmt.lineno, stmt.lineno, "local")
            deferred.append(stmt)
            return

        if isinstance(stmt, ast.Assign):
            self._visit_expr(stmt.value)
            for target in stmt.targets:
                self._visit_target_subexprs(target)
                self._bind_local_target(target, frame)
            return

        if isinstance(stmt, ast.AnnAssign):
            self._visit_expr(stmt.annotation)
            if stmt.value is not None:
                self._visit_expr(stmt.value)
            self._visit_target_subexprs(stmt.target)
            if stmt.value is not None or (
                frame.kind == "function"
                and isinstance(stmt.target, ast.Name)
                and stmt.simple
            ):
                self._bind_local_target(stmt.target, frame)
            return

        if isinstance(stmt, ast.AugAssign):
            self._visit_expr(stmt.value)
            self._visit_target_subexprs(stmt.target)
            self._bind_local_target(stmt.target, frame)
            return

        if isinstance(stmt, ast.Delete):
            for target in stmt.targets:
                self._visit_target_subexprs(target)
                self._bind_local_target(target, frame)
            return

        if isinstance(stmt, (ast.Global, ast.Nonlocal)):
            lineno, end_lineno = _node_span(stmt)
            for name in stmt.names:
                self._record_binding(name, lineno, end_lineno, "scope_decl")
            return

        if isinstance(stmt, ast.If):
            self._visit_expr(stmt.test)
            before = dict(frame.env)
            frame.env = dict(before)
            self._visit_block(stmt.body, deferred)
            then_env = dict(frame.env)

            frame.env = dict(before)
            if stmt.orelse:
                self._visit_block(stmt.orelse, deferred)
            else_env = dict(frame.env)

            frame.env = _merge_envs([then_env, else_env])
            return

        if isinstance(stmt, (ast.For, ast.AsyncFor)):
            self._visit_expr(stmt.iter)
            before = dict(frame.env)
            frame.env = dict(before)
            self._visit_target_subexprs(stmt.target)
            self._bind_local_target(stmt.target, frame)
            self._visit_block(stmt.body, deferred)
            body_env = dict(frame.env)

            frame.env = dict(before)
            if stmt.orelse:
                self._visit_block(stmt.orelse, deferred)
            else_env = dict(frame.env)

            frame.env = _merge_envs([body_env, else_env])
            return

        if isinstance(stmt, ast.While):
            self._visit_expr(stmt.test)
            before = dict(frame.env)
            frame.env = dict(before)
            self._visit_block(stmt.body, deferred)
            body_env = dict(frame.env)

            frame.env = dict(before)
            if stmt.orelse:
                self._visit_block(stmt.orelse, deferred)
            else_env = dict(frame.env)

            frame.env = _merge_envs([body_env, else_env])
            return

        if isinstance(stmt, (ast.With, ast.AsyncWith)):
            for item in stmt.items:
                self._visit_expr(item.context_expr)
                if item.optional_vars is not None:
                    self._visit_target_subexprs(item.optional_vars)
                    self._bind_local_target(item.optional_vars, frame)
            self._visit_block(stmt.body, deferred)
            return

        if isinstance(stmt, ast.Try) or type(stmt).__name__ == "TryStar":
            before = dict(frame.env)
            frame.env = dict(before)
            self._visit_block(stmt.body, deferred)
            try_env = dict(frame.env)

            branch_envs: list[_Env] = []
            if stmt.orelse:
                frame.env = dict(try_env)
                self._visit_block(stmt.orelse, deferred)
                branch_envs.append(dict(frame.env))
            else:
                branch_envs.append(try_env)

            for handler in stmt.handlers:
                frame.env = dict(before)
                if handler.type is not None:
                    self._visit_expr(handler.type)
                if handler.name:
                    frame.env[handler.name] = _LocalSlot()
                    self._record_binding(
                        handler.name, handler.lineno, handler.lineno, "local"
                    )
                self._visit_block(handler.body, deferred)
                handler_env = dict(frame.env)
                if handler.name and handler.name not in before:
                    handler_env.pop(handler.name, None)
                branch_envs.append(handler_env)

            frame.env = _merge_envs(branch_envs)
            if stmt.finalbody:
                self._visit_block(stmt.finalbody, deferred)
            return

        if type(stmt).__name__ == "Match":
            subject = getattr(stmt, "subject", None)
            if isinstance(subject, ast.expr):
                self._visit_expr(subject)
            before = dict(frame.env)
            case_envs: list[_Env] = [dict(before)]
            for case in getattr(stmt, "cases", ()):
                frame.env = dict(before)
                pattern = getattr(case, "pattern", None)
                if pattern is not None:
                    for name, p_start, p_end in _extract_match_pattern_names(pattern):
                        frame.env[name] = _LocalSlot()
                        self._record_binding(name, p_start, p_end, "local")
                guard = getattr(case, "guard", None)
                if isinstance(guard, ast.expr):
                    self._visit_expr(guard)
                self._visit_block(getattr(case, "body", ()), deferred)
                case_envs.append(dict(frame.env))
            frame.env = _merge_envs(case_envs)
            return

        if isinstance(stmt, (ast.Pass, ast.Break, ast.Continue)):
            return

        for child in ast.iter_child_nodes(stmt):
            if isinstance(child, ast.expr):
                self._visit_expr(child)

    def _visit_function_body(
        self, node: ast.FunctionDef | ast.AsyncFunctionDef
    ) -> None:
        local_names, global_names, nonlocal_names = _scan_function_locals(node.body)
        arg_nodes = _iter_arg_nodes(node.args)
        param_names = {arg.arg for arg in arg_nodes}
        prebound = (local_names - global_names - nonlocal_names) | param_names
        func_env: _Env = {name: _LocalSlot() for name in prebound}
        lineno, end_lineno = _node_span(node)
        qualified = self._child_qualified_name(node.name)

        for arg in arg_nodes:
            arg_start, arg_end = _node_span(arg)
            self._record_binding(arg.arg, arg_start, arg_end, "param", scope=qualified)

        frame = _ScopeFrame(
            kind="function",
            qualified_name=qualified,
            env=func_env,
            lineno=lineno,
            end_lineno=end_lineno,
            global_names=frozenset(global_names),
            nonlocal_names=frozenset(nonlocal_names),
        )
        self._frames.append(frame)
        try:
            self._run_scope_body(node.body)
        finally:
            self._frames.pop()

    def _visit_class_body(self, node: ast.ClassDef) -> None:
        lineno, end_lineno = _node_span(node)
        frame = _ScopeFrame(
            kind="class",
            qualified_name=self._child_qualified_name(node.name),
            env={},
            lineno=lineno,
            end_lineno=end_lineno,
        )
        self._frames.append(frame)
        try:
            self._run_scope_body(node.body)
        finally:
            self._frames.pop()

    def _visit_target_subexprs(self, target: ast.AST) -> None:
        """Visit subscript/attribute expressions inside assignment targets."""
        if isinstance(target, ast.Name):
            return
        if isinstance(target, ast.Subscript):
            self._visit_expr(target.value)
            self._visit_expr(target.slice)
            return
        if isinstance(target, ast.Attribute):
            self._visit_expr(target.value)
            return
        for child in ast.iter_child_nodes(target):
            self._visit_target_subexprs(child)

    def _visit_expr(self, expr: ast.AST) -> None:
        if isinstance(expr, ast.Call):
            self._record_call(expr)
            self._visit_expr(expr.func)
            for arg in expr.args:
                self._visit_expr(arg)
            for kw in expr.keywords:
                self._visit_expr(kw.value)
            return

        if isinstance(expr, ast.Lambda):
            for default in expr.args.defaults:
                self._visit_expr(default)
            for kw_default in expr.args.kw_defaults:
                if kw_default is not None:
                    self._visit_expr(kw_default)
            arg_nodes = _iter_arg_nodes(expr.args)
            param_env: _Env = {arg.arg: _LocalSlot() for arg in arg_nodes}
            named = self._current_named_frame()
            for arg in arg_nodes:
                arg_start, arg_end = _node_span(arg)
                self._record_binding(
                    arg.arg, arg_start, arg_end, "param", scope=named.qualified_name
                )
            frame = _ScopeFrame(
                kind="lambda",
                qualified_name=named.qualified_name,
                env=param_env,
                lineno=named.lineno,
                end_lineno=named.end_lineno,
            )
            self._frames.append(frame)
            try:
                self._visit_expr(expr.body)
            finally:
                self._frames.pop()
            return

        if isinstance(
            expr, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
        ):
            if expr.generators:
                self._visit_expr(expr.generators[0].iter)
            named = self._current_named_frame()
            frame = _ScopeFrame(
                kind="comprehension",
                qualified_name=named.qualified_name,
                env={},
                lineno=named.lineno,
                end_lineno=named.end_lineno,
            )
            self._frames.append(frame)
            try:
                for idx, gen in enumerate(expr.generators):
                    if idx > 0:
                        self._visit_expr(gen.iter)
                    self._bind_local_target(gen.target, frame)
                    for cond in gen.ifs:
                        self._visit_expr(cond)
                if isinstance(expr, ast.DictComp):
                    self._visit_expr(expr.key)
                    self._visit_expr(expr.value)
                else:
                    self._visit_expr(expr.elt)
            finally:
                self._frames.pop()
            return

        if isinstance(expr, ast.NamedExpr):
            self._visit_expr(expr.value)
            target_frame = self._non_comprehension_frame()
            target_frame.env[expr.target.id] = _LocalSlot()
            t_start, t_end = _node_span(expr.target)
            self._record_binding(
                expr.target.id,
                t_start,
                t_end,
                "local",
                scope=target_frame.qualified_name,
            )
            return

        for child in ast.iter_child_nodes(expr):
            self._visit_expr(child)

    def _lookup_name(self, name: str) -> tuple[_Slot | None, bool]:
        """Resolve `name` using Python lexical scoping."""
        current = self._frames[-1]

        if name in current.global_names:
            if name in current.env:
                slot = current.env[name]
                outer_import = isinstance(self._frames[0].env.get(name), _ImportSlot)
                return (slot, isinstance(slot, _LocalSlot) and outer_import)
            return (self._frames[0].env.get(name), False)

        if name in current.nonlocal_names and name not in current.env:
            for frame in reversed(self._frames[1:-1]):
                if frame.kind == "function" and name in frame.env:
                    return (frame.env[name], False)
            return (None, False)

        found_slot: _Slot | None = None
        found_idx: int | None = None
        for idx in range(len(self._frames) - 1, -1, -1):
            frame = self._frames[idx]
            if frame.kind == "class" and idx != len(self._frames) - 1:
                continue
            if name in frame.env:
                found_slot = frame.env[name]
                found_idx = idx
                break

        if not isinstance(found_slot, _LocalSlot) or found_idx is None:
            return (found_slot, False)

        for idx in range(found_idx - 1, -1, -1):
            frame = self._frames[idx]
            if frame.kind == "class":
                continue
            if isinstance(frame.env.get(name), _ImportSlot):
                return (found_slot, True)
        return (found_slot, False)

    def _record_call(self, call: ast.Call) -> None:
        named = self._current_named_frame()
        caller_scope = named.qualified_name
        lineno, end_lineno = _node_span(call)
        func_lineno, func_end_lineno = _node_span(call.func)

        chain = _extract_call_chain(call.func)
        if chain is None:
            self.unresolved_calls.append(
                UnresolvedCall(
                    caller_scope=caller_scope,
                    expr="<dynamic>",
                    reason="dynamic_callee",
                    lineno=lineno,
                )
            )
            return

        root_name, attrs = chain
        expr_text = ".".join((root_name,) + attrs)
        slot, shadows_import = self._lookup_name(root_name)

        if isinstance(slot, _ImportSlot):
            callee = f"{slot.prefix}.{'.'.join(attrs)}" if attrs else slot.prefix
            via_binding = _select_via_binding(slot, callee)
            header_lines = tuple(
                frame.lineno
                for frame in reversed(self._frames)
                if frame.kind in ("function", "class") and frame.lineno is not None
            )
            self.calls.append(
                CallEdge(
                    caller_scope=caller_scope,
                    callee=callee,
                    lineno=lineno,
                    end_lineno=end_lineno,
                    func_lineno=func_lineno,
                    func_end_lineno=func_end_lineno,
                    via_binding=via_binding,
                    scope_lineno=named.lineno,
                    scope_end_lineno=named.end_lineno,
                    enclosing_header_lines=header_lines,
                    lexical_scopes=self._lexical_scope_names(),
                )
            )
            return

        if isinstance(slot, _AmbiguousSlot):
            reason = slot.reason
        elif isinstance(slot, _LocalSlot):
            if shadows_import:
                reason = "shadowed"
            elif attrs:
                reason = "attribute_on_non_import"
            else:
                reason = "local_or_param"
        else:
            reason = "attribute_on_non_import" if attrs else "unbound_or_builtin"

        self.unresolved_calls.append(
            UnresolvedCall(
                caller_scope=caller_scope,
                expr=expr_text,
                reason=reason,
                lineno=lineno,
            )
        )


def parse_python_source(source: str) -> ast.Module:
    """Parse Python source text conservatively (handling leading UTF-8 BOM)."""
    cleaned = source[1:] if source.startswith("\ufeff") else source
    return ast.parse(cleaned)


def extract_module_dependencies(
    source: str,
    *,
    seed_module_imports: Sequence[tuple[ImportBinding, str]] = (),
    seed_module_shadowed: Sequence[str] = (),
) -> ModuleDependencies:
    """Extract static import bindings, imported call edges, and unresolved calls."""
    tree = parse_python_source(source)
    analyzer = _DependencyAnalyzer(
        seed_module_imports=seed_module_imports,
        seed_module_shadowed=seed_module_shadowed,
    )
    return analyzer.analyze(tree)


def extract_import_bindings_from_snippet(
    snippet: str,
    *,
    scope: str,
) -> list[tuple[ImportBinding, str | None]]:
    """Parse a standalone import statement snippet and return its bindings."""
    tree = parse_python_source(snippet)
    results: list[tuple[ImportBinding, str | None]] = []
    for stmt in tree.body:
        if not isinstance(stmt, (ast.Import, ast.ImportFrom)):
            return []
        results.extend(_build_import_bindings(stmt, scope))
    return results
