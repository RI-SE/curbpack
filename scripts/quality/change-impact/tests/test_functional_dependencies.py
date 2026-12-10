from __future__ import annotations

from dataclasses import dataclass, field
import difflib
import json
from pathlib import Path
import sys
import unittest

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from change_impact.detectors.functional_dependencies import (  # noqa: E402
    detect_functional_dependencies,
)
from change_impact.detectors.python_bindings import (  # noqa: E402
    extract_module_dependencies,
)
from change_impact.diff_parser import parse_diff  # noqa: E402
from change_impact.models import FileDiff, Line  # noqa: E402

VALID_SEVERITIES = {"info", "low", "medium", "high", "critical"}
EXPECTED_BASE_KEYS = {
    "id",
    "category",
    "severity",
    "detection",
    "title",
    "evidence",
    "possible_impacts",
    "suggested_checks",
    "relation",
}
EXPECTED_EVIDENCE_KEYS = {"file", "line", "change", "detail"}
FORBIDDEN_CLAIM_TERMS = ("vulnerability", "breach", "violation", "malicious")


@dataclass
class SnapshotFileDiff:
    """Extended FileDiff carrying optional full snapshots and mutable limitations."""

    old_path: str | None
    new_path: str | None
    binary: bool = False
    lines: list[Line] = field(default_factory=list)
    metadata: list[str] = field(default_factory=list)
    old_source: str | None = None
    new_source: str | None = None
    limitations: list[str] = field(default_factory=list)


def make_snapshot_diff(
    old_path: str | None,
    new_path: str | None,
    old_source: str | None,
    new_source: str | None,
    *,
    context_lines: int = 3,
    attach_snapshots: bool = True,
    metadata: list[str] | None = None,
) -> SnapshotFileDiff:
    """Build a realistic unified-diff SnapshotFileDiff from old/new source texts."""
    old_text = "" if old_source is None else old_source
    new_text = "" if new_source is None else new_source

    fromfile = "/dev/null" if old_path is None else f"a/{old_path}"
    tofile = "/dev/null" if new_path is None else f"b/{new_path}"
    unified = list(
        difflib.unified_diff(
            old_text.splitlines(keepends=True),
            new_text.splitlines(keepends=True),
            fromfile=fromfile,
            tofile=tofile,
            n=context_lines,
        )
    )
    if unified:
        header_old = old_path or new_path or "file.py"
        header_new = new_path or old_path or "file.py"
        extra_meta: list[str] = [f"diff --git a/{header_old} b/{header_new}"]
        if old_path is None:
            extra_meta.append("new file mode 100644")
        elif new_path is None:
            extra_meta.append("deleted file mode 100644")
        elif old_path != new_path:
            extra_meta.append(f"rename from {old_path}")
            extra_meta.append(f"rename to {new_path}")
        raw_diff = "\n".join(extra_meta) + "\n" + "".join(unified)
        parsed = parse_diff(raw_diff)[0]
        parsed_lines = parsed.lines
        parsed_meta = parsed.metadata
    else:
        parsed_lines = []
        parsed_meta = list(metadata) if metadata is not None else []
        if not parsed_meta and old_path is not None and new_path is not None:
            parsed_meta = [f"diff --git a/{old_path} b/{new_path}"]
            if old_path != new_path:
                parsed_meta.extend(
                    [
                        "similarity index 100%",
                        f"rename from {old_path}",
                        f"rename to {new_path}",
                    ]
                )

    return SnapshotFileDiff(
        old_path=old_path,
        new_path=new_path,
        binary=False,
        lines=parsed_lines,
        metadata=parsed_meta,
        old_source=old_source if attach_snapshots else None,
        new_source=new_source if attach_snapshots else None,
    )


def attach_limitations_wrapper(file_diff: FileDiff) -> SnapshotFileDiff:
    return SnapshotFileDiff(
        old_path=file_diff.old_path,
        new_path=file_diff.new_path,
        binary=file_diff.binary,
        lines=list(file_diff.lines),
        metadata=list(file_diff.metadata),
        old_source=None,
        new_source=None,
    )


class FunctionalDepTestMixin:
    def assertValidFindings(self, findings: list[dict]) -> None:
        self.assertIsInstance(findings, list)
        serialized = json.dumps(findings)
        self.assertEqual(json.loads(serialized), findings)

        for finding in findings:
            self.assertEqual(set(finding.keys()), EXPECTED_BASE_KEYS)
            self.assertNotIn("confidence", finding)
            self.assertEqual(finding["category"], "functional-dependency")
            self.assertEqual(finding["detection"], "deterministic")
            self.assertIn(finding["severity"], VALID_SEVERITIES)
            self.assertIsInstance(finding["id"], str)
            self.assertTrue(finding["id"])
            self.assertIsInstance(finding["title"], str)
            self.assertTrue(finding["title"])

            lower_title = finding["title"].lower()
            for term in FORBIDDEN_CLAIM_TERMS:
                self.assertNotIn(term, lower_title)

            evidence = finding["evidence"]
            self.assertIsInstance(evidence, list)
            self.assertGreater(len(evidence), 0)
            for item in evidence:
                self.assertEqual(set(item.keys()), EXPECTED_EVIDENCE_KEYS)
                self.assertIsInstance(item["file"], str)
                self.assertTrue(item["file"])
                self.assertTrue(
                    item["line"] is None or isinstance(item["line"], int)
                )
                self.assertIsInstance(item["change"], str)
                self.assertTrue(item["change"])
                self.assertIsInstance(item["detail"], str)
                self.assertTrue(item["detail"])
                lower_detail = item["detail"].lower()
                for term in FORBIDDEN_CLAIM_TERMS:
                    self.assertNotIn(term, lower_detail)

            for list_field in ("possible_impacts", "suggested_checks"):
                values = finding[list_field]
                self.assertIsInstance(values, list)
                self.assertGreater(len(values), 0)
                for entry in values:
                    self.assertIsInstance(entry, str)
                    self.assertTrue(entry)

            relation = finding["relation"]
            self.assertIsInstance(relation, dict)
            self.assertIn(relation["kind"], {"import", "call"})
            self.assertIn(relation["action"], {"added", "removed"})
            self.assertIn(relation["context"], {"full-source", "partial-diff"})
            self.assertIsInstance(relation["file"], str)
            self.assertTrue(relation["file"])


class TestPythonBindingsAst(unittest.TestCase):
    def test_scopes_shadowing_obj_method_and_unresolved_distinction(self) -> None:
        source = """\
from pkg import helper, Client
from .utils import sign as do_sign
import os.path

class Service:
    helper = 42  # class attr must NOT shadow method lookup of module import

    def method_uses_import(self):
        return helper()

    def method_param_shadow(self, helper):
        return helper()

    def method_local_shadow(self):
        helper = lambda: 1
        return helper()

    def method_future_local_shadow(self):
        # Python treats `helper` as local throughout the function body.
        x = helper()
        helper = 1
        return x

    def method_obj_call(self, req):
        client = Client()
        client.send()
        req.get()
        self.method_uses_import()
        return do_sign(os.path.join("a", "b"))

def default_eval(helper=helper()):
    return helper()

def comprehension_and_lambda(items):
    a = [helper(item) for item in items]
    b = [helper() for helper in items]
    c = (lambda helper: helper())(1)
    d = (lambda x: do_sign(x))(2)
    return a, b, c, d

def dynamic_and_unbound():
    pkg_factory = Client()
    pkg_factory.build().execute()
    return unknown_func()
"""
        deps = extract_module_dependencies(source)
        edges = {(c.caller_scope, c.callee) for c in deps.calls}

        self.assertEqual(
            edges,
            {
                ("Service.method_uses_import", "pkg.helper"),
                ("Service.method_obj_call", "pkg.Client"),
                ("Service.method_obj_call", ".utils.sign"),
                ("Service.method_obj_call", "os.path.join"),
                ("<module>", "pkg.helper"),  # default_eval default arg
                ("comprehension_and_lambda", "pkg.helper"),
                ("comprehension_and_lambda", ".utils.sign"),
                ("dynamic_and_unbound", "pkg.Client"),
            },
        )

        unresolved_by_scope_expr = {
            (u.caller_scope, u.expr): u.reason for u in deps.unresolved_calls
        }
        self.assertEqual(
            unresolved_by_scope_expr[("Service.method_param_shadow", "helper")],
            "shadowed",
        )
        self.assertEqual(
            unresolved_by_scope_expr[("Service.method_local_shadow", "helper")],
            "shadowed",
        )
        self.assertEqual(
            unresolved_by_scope_expr[("Service.method_future_local_shadow", "helper")],
            "shadowed",
        )
        self.assertEqual(
            unresolved_by_scope_expr[("Service.method_obj_call", "client.send")],
            "attribute_on_non_import",
        )
        self.assertEqual(
            unresolved_by_scope_expr[("Service.method_obj_call", "req.get")],
            "attribute_on_non_import",
        )
        self.assertEqual(
            unresolved_by_scope_expr[
                ("Service.method_obj_call", "self.method_uses_import")
            ],
            "attribute_on_non_import",
        )
        self.assertEqual(
            unresolved_by_scope_expr[("default_eval", "helper")],
            "shadowed",
        )
        self.assertEqual(
            unresolved_by_scope_expr[("dynamic_and_unbound", "<dynamic>")],
            "dynamic_callee",
        )
        self.assertEqual(
            unresolved_by_scope_expr[("dynamic_and_unbound", "unknown_func")],
            "unbound_or_builtin",
        )

    def test_ambiguous_conditional_imports_and_star_imports_are_conservative(
        self,
    ) -> None:
        source = """\
try:
    import tomllib as toml
except ImportError:
    import tomli as toml

from wildcard_pkg import *

def load(text):
    a = toml.loads(text)
    b = mystery_helper(a)
    return b
"""
        deps = extract_module_dependencies(source)
        import_keys = {(i.scope, i.target, i.alias) for i in deps.imports}
        self.assertEqual(
            import_keys,
            {
                ("<module>", "tomllib", "toml"),
                ("<module>", "tomli", "toml"),
                ("<module>", "wildcard_pkg.*", "*"),
            },
        )
        self.assertTrue(deps.has_star_import)
        self.assertEqual(deps.calls, ())
        reasons = {(u.expr, u.reason) for u in deps.unresolved_calls}
        self.assertIn(("toml.loads", "ambiguous_import"), reasons)
        self.assertIn(("mystery_helper", "unbound_or_builtin"), reasons)

    def test_wildcard_import_overwrites_prior_bindings_conservatively(self) -> None:
        # 1. Wildcard after explicit import invalidates confident resolution for module & function calls.
        after_src = """\
from x import verify
verify()
from y import *
verify()

def check():
    return verify()
"""
        deps_after = extract_module_dependencies(after_src)
        self.assertEqual(
            [(c.caller_scope, c.callee, c.lineno) for c in deps_after.calls],
            [("<module>", "x.verify", 2)],
        )
        self.assertEqual(
            [(u.caller_scope, u.expr, u.reason, u.lineno) for u in deps_after.unresolved_calls],
            [
                ("<module>", "verify", "wildcard_import_ambiguous", 4),
                ("check", "verify", "wildcard_import_ambiguous", 7),
            ],
        )

        # 2. Explicit import after wildcard binds cleanly.
        before_src = """\
from y import *
from x import verify

def check():
    return verify()
"""
        deps_before = extract_module_dependencies(before_src)
        self.assertEqual(
            [(c.caller_scope, c.callee) for c in deps_before.calls],
            [("check", "x.verify")],
        )

        # 3. Conditional branch wildcard makes merged binding ambiguous.
        branch_src = """\
if flag:
    from x import verify
else:
    from y import *

verify()
"""
        deps_branch = extract_module_dependencies(branch_src)
        self.assertEqual(deps_branch.calls, ())
        self.assertEqual(
            [(u.expr, u.reason) for u in deps_branch.unresolved_calls],
            [("verify", "wildcard_import_ambiguous")],
        )

    def test_local_imports_do_not_leak_and_global_decl_resolves_module_import(
        self,
    ) -> None:
        source = """\
import json

def uses_local_import():
    import yaml
    return yaml.safe_load("a: 1")

def sibling():
    return yaml.safe_load("a: 1")

def uses_global():
    global json
    return json.dumps({})
"""
        deps = extract_module_dependencies(source)
        edges = {(c.caller_scope, c.callee) for c in deps.calls}
        self.assertEqual(
            edges,
            {
                ("uses_local_import", "yaml.safe_load"),
                ("uses_global", "json.dumps"),
            },
        )
        self.assertIn(
            ("sibling", "yaml.safe_load", "attribute_on_non_import"),
            {(u.caller_scope, u.expr, u.reason) for u in deps.unresolved_calls},
        )


class TestFunctionalDependenciesFullSource(unittest.TestCase, FunctionalDepTestMixin):
    def test_empty_non_python_and_binary_produce_no_findings(self) -> None:
        self.assertEqual(detect_functional_dependencies([]), [])
        self.assertEqual(
            detect_functional_dependencies([], sensitive_paths=["auth/**"]), []
        )

        raw = """diff --git a/README.md b/README.md
index 1111111..2222222 100644
--- a/README.md
+++ b/README.md
@@ -1 +1,2 @@
 # Title
+import os
diff --git a/src/mod.py b/src/mod.py
index 1111111..2222222 100644
Binary files a/src/mod.py and b/src/mod.py differ
"""
        self.assertEqual(detect_functional_dependencies(parse_diff(raw)), [])

    def test_pure_rename_mode_only_and_line_shifts_produce_no_findings(self) -> None:
        # 1. Pure rename without snapshots.
        pure_rename_raw = """diff --git a/src/old_mod.py b/src/new_mod.py
similarity index 100%
rename from src/old_mod.py
rename to src/new_mod.py
"""
        wrapped = [attach_limitations_wrapper(f) for f in parse_diff(pure_rename_raw)]
        self.assertEqual(detect_functional_dependencies(wrapped), [])
        self.assertEqual(wrapped[0].limitations, [])

        # 2. Pure rename with identical snapshots.
        src = "import json\n\ndef load(s):\n    return json.loads(s)\n"
        renamed_snap = make_snapshot_diff("src/old_mod.py", "src/new_mod.py", src, src)
        self.assertEqual(detect_functional_dependencies([renamed_snap]), [])
        self.assertEqual(renamed_snap.limitations, [])

        # 3. Line shifts (comments and blank lines inserted above imports and calls).
        shifted = """\
# Module header comment

import json


def load(s):
    # Parse incoming payload
    return json.loads(s)
"""
        shift_diff = make_snapshot_diff("src/mod.py", "src/mod.py", src, shifted)
        self.assertEqual(detect_functional_dependencies([shift_diff]), [])
        self.assertEqual(shift_diff.limitations, [])

    def test_imports_alone_added_and_removed_without_calls(self) -> None:
        old_src = """\
import os
from .legacy import old_helper as oh
from pkg.old import *
"""
        new_src = """\
import os
import hashlib as hl
from ..crypto import verify as check_sig
"""
        fd = make_snapshot_diff("src/service.py", "src/service.py", old_src, new_src)
        findings = detect_functional_dependencies([fd])
        self.assertValidFindings(findings)
        self.assertEqual(fd.limitations, [])

        summary = [
            (
                f["id"],
                f["relation"]["target"],
                f["relation"]["alias"],
                f["relation"]["is_relative"],
                f["evidence"][0]["file"],
                f["evidence"][0]["line"],
                f["evidence"][0]["change"],
            )
            for f in findings
        ]
        self.assertEqual(
            summary,
            [
                (
                    "functional-dependency-import-removed",
                    ".legacy.old_helper",
                    "oh",
                    True,
                    "src/service.py",
                    2,
                    "-from .legacy import old_helper as oh",
                ),
                (
                    "functional-dependency-import-removed",
                    "pkg.old.*",
                    "*",
                    False,
                    "src/service.py",
                    3,
                    "-from pkg.old import *",
                ),
                (
                    "functional-dependency-import-added",
                    "..crypto.verify",
                    "check_sig",
                    True,
                    "src/service.py",
                    3,
                    "+from ..crypto import verify as check_sig",
                ),
                (
                    "functional-dependency-import-added",
                    "hashlib",
                    "hl",
                    False,
                    "src/service.py",
                    2,
                    "+import hashlib as hl",
                ),
            ],
        )

    def test_new_calls_through_unchanged_import_and_module_level_calls(self) -> None:
        old_src = """\
import logging
from pkg import fetch

logger = logging.getLogger(__name__)

def existing_caller(url):
    return fetch(url)

def new_caller(url):
    return url
"""
        new_src = """\
import logging
from pkg import fetch

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

def existing_caller(url):
    fetch(url)
    return fetch(url)

def new_caller(url):
    return fetch(url)
"""
        fd = make_snapshot_diff("src/app.py", "src/app.py", old_src, new_src)
        findings = detect_functional_dependencies([fd])
        self.assertValidFindings(findings)

        # Unchanged imports, existing_caller -> pkg.fetch (even with second call added),
        # and <module> -> logging.getLogger must NOT be reported.
        self.assertEqual(len(findings), 2)
        relations = [
            (
                f["id"],
                f["relation"]["caller"],
                f["relation"]["callee"],
                f["relation"]["trigger"],
                f["evidence"][0]["line"],
                f["evidence"][0]["change"],
            )
            for f in findings
        ]
        self.assertEqual(
            relations,
            [
                (
                    "functional-dependency-call-added",
                    "<module>",
                    "logging.basicConfig",
                    "call-changed",
                    5,
                    "+logging.basicConfig(level=logging.INFO)",
                ),
                (
                    "functional-dependency-call-added",
                    "new_caller",
                    "pkg.fetch",
                    "call-changed",
                    12,
                    "+    return fetch(url)",
                ),
            ],
        )

    def test_rebind_unchanged_call_points_to_changed_import_and_names_callers(
        self,
    ) -> None:
        # Place callers far from the changed import so they are NOT in the diff hunk.
        padding = "\n".join(f"CONST_{i} = {i}" for i in range(15))
        old_src = (
            "from pkg_a import fetch\n"
            "import json\n"
            f"{padding}\n"
            "def caller_one(x):\n"
            "    return fetch(json.dumps(x))\n"
            "\n"
            "class Worker:\n"
            "    def run(self, x):\n"
            "        return fetch(x)\n"
        )
        new_src = (
            "from pkg_b import fetch\n"
            "import json\n"
            f"{padding}\n"
            "def caller_one(x):\n"
            "    return fetch(json.dumps(x))\n"
            "\n"
            "class Worker:\n"
            "    def run(self, x):\n"
            "        return fetch(x)\n"
        )
        fd = make_snapshot_diff("src/worker.py", "src/worker.py", old_src, new_src)
        findings = detect_functional_dependencies([fd])
        self.assertValidFindings(findings)

        # json.dumps in caller_one is unchanged -> must NOT be repeated.
        callees = {
            f["relation"]["callee"]
            for f in findings
            if f["relation"]["kind"] == "call"
        }
        self.assertNotIn("json.dumps", callees)

        call_findings = [f for f in findings if f["relation"]["kind"] == "call"]
        self.assertEqual(len(call_findings), 4)

        summary = [
            (
                f["id"],
                f["relation"]["caller"],
                f["relation"]["callee"],
                f["relation"]["trigger"],
                f["evidence"][0]["file"],
                f["evidence"][0]["line"],
                f["evidence"][0]["change"],
            )
            for f in call_findings
        ]
        self.assertEqual(
            summary,
            [
                (
                    "functional-dependency-call-removed",
                    "Worker.run",
                    "pkg_a.fetch",
                    "import-rebound",
                    "src/worker.py",
                    1,
                    "-from pkg_a import fetch",
                ),
                (
                    "functional-dependency-call-removed",
                    "caller_one",
                    "pkg_a.fetch",
                    "import-rebound",
                    "src/worker.py",
                    1,
                    "-from pkg_a import fetch",
                ),
                (
                    "functional-dependency-call-added",
                    "Worker.run",
                    "pkg_b.fetch",
                    "import-rebound",
                    "src/worker.py",
                    1,
                    "+from pkg_b import fetch",
                ),
                (
                    "functional-dependency-call-added",
                    "caller_one",
                    "pkg_b.fetch",
                    "import-rebound",
                    "src/worker.py",
                    1,
                    "+from pkg_b import fetch",
                ),
            ],
        )
        # Detail text must also name the actual caller.
        for f in call_findings:
            self.assertIn(f["relation"]["caller"], f["evidence"][0]["detail"])

    def test_alias_rename_with_updated_call_does_not_repeat_unchanged_edge(
        self,
    ) -> None:
        old_src = "from pkg import helper\n\ndef run():\n    return helper()\n"
        new_src = "from pkg import helper as h\n\ndef run():\n    return h()\n"
        fd = make_snapshot_diff("src/a.py", "src/a.py", old_src, new_src)
        findings = detect_functional_dependencies([fd])
        self.assertValidFindings(findings)

        # Only the import alias binding changed; ("run", "pkg.helper") is unchanged.
        self.assertEqual(
            [(f["id"], f["relation"]["target"], f["relation"]["alias"]) for f in findings],
            [
                ("functional-dependency-import-removed", "pkg.helper", "helper"),
                ("functional-dependency-import-added", "pkg.helper", "h"),
            ],
        )

    def test_dotted_imports_and_shared_root_package(self) -> None:
        old_src = """\
import urllib.parse

def build(path):
    return urllib.parse.quote(path)
"""
        new_src = """\
import urllib.parse
import urllib.request
import http.client as hc

def build(path):
    return urllib.parse.quote(path)

def fetch(url):
    conn = hc.HTTPSConnection("example.com")
    return urllib.request.urlopen(url), conn
"""
        fd = make_snapshot_diff("src/net.py", "src/net.py", old_src, new_src)
        findings = detect_functional_dependencies([fd])
        self.assertValidFindings(findings)

        import_added = [
            (f["relation"]["target"], f["relation"]["alias"])
            for f in findings
            if f["id"] == "functional-dependency-import-added"
        ]
        self.assertEqual(
            import_added,
            [
                ("http.client", "hc"),
                ("urllib.request", "urllib"),
            ],
        )

        calls_added = [
            (
                f["relation"]["caller"],
                f["relation"]["callee"],
                f["relation"]["via_target"],
                f["relation"]["via_alias"],
            )
            for f in findings
            if f["id"] == "functional-dependency-call-added"
        ]
        self.assertEqual(
            calls_added,
            [
                ("fetch", "http.client.HTTPSConnection", "http.client", "hc"),
                ("fetch", "urllib.request.urlopen", "urllib.request", "urllib"),
            ],
        )

    def test_multiline_imports_and_multiline_calls(self) -> None:
        old_src = """\
from pkg.sub import (
    alpha,
    gamma,
)

def run(x):
    return alpha(
        x,
    )
"""
        new_src = """\
from pkg.sub import (
    alpha,
    beta as b,
    gamma,
)
from pkg.extra import \\
    delta, \\
    epsilon

def run(x):
    val = alpha(
        x,
        strict=True,
    )
    return b(
        val,
        flag=True,
    )
"""
        fd = make_snapshot_diff("src/multi.py", "src/multi.py", old_src, new_src)
        findings = detect_functional_dependencies([fd])
        self.assertValidFindings(findings)

        # alpha call only added an argument -> edge ("run", "pkg.sub.alpha") unchanged.
        by_target = {
            (f["relation"]["kind"], f["relation"].get("target") or f["relation"].get("callee")): f
            for f in findings
        }
        self.assertEqual(
            set(by_target.keys()),
            {
                ("import", "pkg.sub.beta"),
                ("import", "pkg.extra.delta"),
                ("import", "pkg.extra.epsilon"),
                ("call", "pkg.sub.beta"),
            },
        )

        imp_f = by_target[("import", "pkg.sub.beta")]
        self.assertEqual(imp_f["id"], "functional-dependency-import-added")
        self.assertEqual(imp_f["relation"]["alias"], "b")
        self.assertEqual(imp_f["evidence"][0]["line"], 3)
        self.assertEqual(imp_f["evidence"][0]["change"], "+    beta as b,")

        delta_f = by_target[("import", "pkg.extra.delta")]
        self.assertEqual(delta_f["evidence"][0]["line"], 7)
        self.assertEqual(delta_f["evidence"][0]["change"], "+    delta, \\")

        eps_f = by_target[("import", "pkg.extra.epsilon")]
        self.assertEqual(eps_f["evidence"][0]["line"], 8)
        self.assertEqual(eps_f["evidence"][0]["change"], "+    epsilon")

        call_f = by_target[("call", "pkg.sub.beta")]
        self.assertEqual(call_f["id"], "functional-dependency-call-added")
        self.assertEqual(call_f["relation"]["caller"], "run")
        self.assertEqual(call_f["evidence"][0]["line"], 15)
        self.assertEqual(call_f["evidence"][0]["change"], "+    return b(")

    def test_decorators_class_body_nested_functions_and_scope_rename(self) -> None:
        old_src = """\
import functools
from dataclasses import field
from pkg import helper

def old_outer():
    def inner():
        return helper()
    return inner
"""
        new_src = """\
import functools
from dataclasses import field
from pkg import helper

class Config:
    items = field(default_factory=list)

@functools.lru_cache(maxsize=16)
def new_outer():
    def inner():
        return helper()
    return inner
"""
        fd = make_snapshot_diff("src/scopes.py", "src/scopes.py", old_src, new_src)
        findings = detect_functional_dependencies([fd])
        self.assertValidFindings(findings)

        summary = [
            (f["id"], f["relation"]["caller"], f["relation"]["callee"], f["relation"]["trigger"])
            for f in findings
        ]
        self.assertEqual(
            summary,
            [
                (
                    "functional-dependency-call-removed",
                    "old_outer.inner",
                    "pkg.helper",
                    "scope-changed",
                ),
                (
                    "functional-dependency-call-added",
                    "<module>",
                    "functools.lru_cache",
                    "call-changed",
                ),
                (
                    "functional-dependency-call-added",
                    "Config",
                    "dataclasses.field",
                    "call-changed",
                ),
                (
                    "functional-dependency-call-added",
                    "new_outer.inner",
                    "pkg.helper",
                    "scope-changed",
                ),
            ],
        )

    def test_rename_with_edits_has_side_correct_old_and_new_evidence(self) -> None:
        old_src = "import old_mod\n\ndef run():\n    return old_mod.go()\n"
        new_src = "import new_mod\n\ndef run():\n    return new_mod.go()\n"
        fd = make_snapshot_diff("src/old.py", "src/new.py", old_src, new_src)
        findings = detect_functional_dependencies([fd])
        self.assertValidFindings(findings)

        removed = [f for f in findings if f["relation"]["action"] == "removed"]
        added = [f for f in findings if f["relation"]["action"] == "added"]
        self.assertEqual(len(removed), 2)
        self.assertEqual(len(added), 2)

        for f in removed:
            self.assertEqual(f["relation"]["file"], "src/old.py")
            for ev in f["evidence"]:
                self.assertEqual(ev["file"], "src/old.py")
                self.assertTrue(ev["change"].startswith("-"))

        for f in added:
            self.assertEqual(f["relation"]["file"], "src/new.py")
            for ev in f["evidence"]:
                self.assertEqual(ev["file"], "src/new.py")
                self.assertTrue(ev["change"].startswith("+"))

    def test_shadowing_change_exposes_or_hides_outer_import(self) -> None:
        old_src = """\
from pkg import fetch

def run():
    fetch = lambda: 1
    return fetch()
"""
        new_src = """\
from pkg import fetch

def run():
    return fetch()
"""
        fd = make_snapshot_diff("src/shadow.py", "src/shadow.py", old_src, new_src)
        findings = detect_functional_dependencies([fd])
        self.assertValidFindings(findings)

        self.assertEqual(len(findings), 1)
        f = findings[0]
        self.assertEqual(f["id"], "functional-dependency-call-added")
        self.assertEqual(f["relation"]["caller"], "run")
        self.assertEqual(f["relation"]["callee"], "pkg.fetch")
        self.assertEqual(f["relation"]["trigger"], "shadowing-changed")
        # Evidence points to the deleted shadowing line with exact old-side coordinates.
        self.assertEqual(f["evidence"][0]["file"], "src/shadow.py")
        self.assertEqual(f["evidence"][0]["line"], 4)
        self.assertEqual(f["evidence"][0]["change"], "-    fetch = lambda: 1")

    def test_adding_wildcard_import_attributes_removed_call_to_wildcard_line(
        self,
    ) -> None:
        old_src = "from x import verify\n\ndef check():\n    return verify()\n"
        new_src = "from x import verify\nfrom y import *\n\ndef check():\n    return verify()\n"
        fd = make_snapshot_diff("src/wc.py", "src/wc.py", old_src, new_src)
        findings = detect_functional_dependencies([fd])
        self.assertValidFindings(findings)
        self.assertEqual(fd.limitations, [])

        self.assertEqual(
            [
                (
                    f["id"],
                    f["relation"].get("target") or f["relation"].get("callee"),
                    f["relation"].get("trigger"),
                    f["evidence"][0]["line"],
                    f["evidence"][0]["change"],
                )
                for f in findings
            ],
            [
                ("functional-dependency-import-added", "y.*", None, 2, "+from y import *"),
                (
                    "functional-dependency-call-removed",
                    "x.verify",
                    "shadowing-changed",
                    2,
                    "+from y import *",
                ),
            ],
        )

    def test_unrelated_body_or_other_scope_lines_not_claimed_as_shadowing(
        self,
    ) -> None:
        # Synthetic mismatch where diff only contains unrelated edits (a body line in `run`
        # and a `fetch = 1` assignment in a DIFFERENT function `other`), while `new_source`
        # adds `fetch()` in `run`. Detector must NOT claim those unrelated lines as
        # `shadowing-changed`; it must omit the call finding and record a limitation.
        old_src = """\
from pkg import fetch

def run():
    note = 1
    return note

def other():
    fetch = 1
    return fetch
"""
        new_src = """\
from pkg import fetch

def run():
    note = 2
    return fetch()

def other():
    return 0
"""
        unrelated_only_diff = SnapshotFileDiff(
            old_path="src/causal.py",
            new_path="src/causal.py",
            lines=[
                Line("-", "    note = 1", 4, None),
                Line("+", "    note = 2", None, 4),
                Line("-", "    fetch = 1", 8, None),
            ],
            metadata=["diff --git a/src/causal.py b/src/causal.py"],
            old_source=old_src,
            new_source=new_src,
        )
        findings = detect_functional_dependencies([unrelated_only_diff])
        self.assertValidFindings(findings)
        self.assertEqual(findings, [])
        self.assertEqual(len(unrelated_only_diff.limitations), 1)
        self.assertIn("Omitted functional-dependency call edge", unrelated_only_diff.limitations[0])
        self.assertIn("run", unrelated_only_diff.limitations[0])
        self.assertIn("pkg.fetch", unrelated_only_diff.limitations[0])

    def test_pure_extension_rename_with_snapshot_uses_file_rename_evidence(
        self,
    ) -> None:
        new_src = "import json\n\ndef dump(x):\n    return json.dumps(x)\n"
        fd = make_snapshot_diff(
            "docs/script.txt",
            "src/script.py",
            None,
            new_src,
            attach_snapshots=True,
        )
        # Simulate pure 100% rename with no diff hunks.
        fd.lines = []
        fd.metadata = [
            "diff --git a/docs/script.txt b/src/script.py",
            "similarity index 100%",
            "rename from docs/script.txt",
            "rename to src/script.py",
        ]
        findings = detect_functional_dependencies([fd])
        self.assertValidFindings(findings)
        self.assertEqual(fd.limitations, [])
        self.assertEqual(
            [
                (f["id"], f["relation"].get("trigger"), f["evidence"][0]["line"])
                for f in findings
            ],
            [
                ("functional-dependency-import-added", None, None),
                ("functional-dependency-call-added", "file-renamed", None),
            ],
        )

    def test_deterministic_ordering_regardless_of_statement_order(self) -> None:
        old_src = "import z_mod\nimport a_mod\n\ndef z_fn():\n    z_mod.go()\n\ndef a_fn():\n    a_mod.go()\n"
        new_src = "import m_mod\nimport b_mod\n\ndef m_fn():\n    m_mod.go()\n\ndef b_fn():\n    b_mod.go()\n"
        fd = make_snapshot_diff("src/order.py", "src/order.py", old_src, new_src)

        first = detect_functional_dependencies([fd])
        second = detect_functional_dependencies([fd])
        self.assertValidFindings(first)
        self.assertEqual(first, second)

        keys = [
            (
                f["relation"]["kind"],
                f["relation"]["action"],
                f["relation"].get("target") or f["relation"].get("caller"),
                f["relation"].get("alias") or f["relation"].get("callee"),
            )
            for f in first
        ]
        self.assertEqual(
            keys,
            [
                ("import", "removed", "a_mod", "a_mod"),
                ("import", "removed", "z_mod", "z_mod"),
                ("import", "added", "b_mod", "b_mod"),
                ("import", "added", "m_mod", "m_mod"),
                ("call", "removed", "a_fn", "a_mod.go"),
                ("call", "removed", "z_fn", "z_mod.go"),
                ("call", "added", "b_fn", "b_mod.go"),
                ("call", "added", "m_fn", "m_mod.go"),
            ],
        )


class TestFunctionalDependenciesRawDiffAndMalformed(
    unittest.TestCase, FunctionalDepTestMixin
):
    def test_full_added_and_deleted_files_reconstruct_without_snapshots(self) -> None:
        raw = """diff --git a/src/added.py b/src/added.py
new file mode 100644
index 0000000..1111111
--- /dev/null
+++ b/src/added.py
@@ -0,0 +1,4 @@
+import json
+
+def encode(obj):
+    return json.dumps(obj)
diff --git a/src/deleted.py b/src/deleted.py
deleted file mode 100644
index 1111111..0000000
--- a/src/deleted.py
+++ /dev/null
@@ -1,4 +0,0 @@
-from pkg import clean
-
-def tidy(x):
-    return clean(x)
"""
        diffs = [attach_limitations_wrapper(f) for f in parse_diff(raw)]
        findings = detect_functional_dependencies(diffs)
        self.assertValidFindings(findings)

        # Full reconstruction succeeds -> NO partial-context limitations!
        self.assertEqual(diffs[0].limitations, [])
        self.assertEqual(diffs[1].limitations, [])

        summary = [
            (
                f["id"],
                f["relation"]["context"],
                f["relation"]["file"],
                f["relation"].get("target") or f["relation"].get("callee"),
                f["evidence"][0]["line"],
                f["evidence"][0]["change"],
            )
            for f in findings
        ]
        self.assertEqual(
            summary,
            [
                (
                    "functional-dependency-import-added",
                    "full-source",
                    "src/added.py",
                    "json",
                    1,
                    "+import json",
                ),
                (
                    "functional-dependency-call-added",
                    "full-source",
                    "src/added.py",
                    "json.dumps",
                    4,
                    "+    return json.dumps(obj)",
                ),
                (
                    "functional-dependency-import-removed",
                    "full-source",
                    "src/deleted.py",
                    "pkg.clean",
                    1,
                    "-from pkg import clean",
                ),
                (
                    "functional-dependency-call-removed",
                    "full-source",
                    "src/deleted.py",
                    "pkg.clean",
                    4,
                    "-    return clean(x)",
                ),
            ],
        )

    def test_raw_diff_without_snapshots_reports_visible_changes_with_limitations(
        self,
    ) -> None:
        raw = """diff --git a/src/partial.py b/src/partial.py
index 1111111..2222222 100644
--- a/src/partial.py
+++ b/src/partial.py
@@ -1,2 +1,3 @@
 import json
+import yaml
 
@@ -40,2 +41,2 @@
 def parse_doc(text):
-    return json.loads(text)
+    return yaml.safe_load(text)
"""
        diffs = [attach_limitations_wrapper(f) for f in parse_diff(raw)]
        findings = detect_functional_dependencies(diffs)
        self.assertValidFindings(findings)

        # Must record partial-context limitation.
        self.assertEqual(len(diffs[0].limitations), 1)
        self.assertIn("Partial Python diff context", diffs[0].limitations[0])

        for f in findings:
            self.assertEqual(f["relation"]["context"], "partial-diff")
            self.assertIn("partial", f["title"].lower())

        summary = [
            (
                f["id"],
                f["relation"].get("target") or f["relation"].get("callee"),
                f["evidence"][0]["line"],
                f["evidence"][0]["change"],
            )
            for f in findings
        ]
        self.assertEqual(
            summary,
            [
                (
                    "functional-dependency-import-added",
                    "yaml",
                    2,
                    "+import yaml",
                ),
                (
                    "functional-dependency-call-removed",
                    "json.loads",
                    41,
                    "-    return json.loads(text)",
                ),
                (
                    "functional-dependency-call-added",
                    "yaml.safe_load",
                    42,
                    "+    return yaml.safe_load(text)",
                ),
            ],
        )

        # Removed call detail must NOT claim absent relation across the whole file.
        removed_call = [
            f for f in findings if f["id"] == "functional-dependency-call-removed"
        ][0]
        self.assertIn("partial file context", removed_call["evidence"][0]["detail"].lower())

    def test_raw_diff_indented_hunk_and_truncated_import_do_not_guess(self) -> None:
        raw = """diff --git a/src/mid.py b/src/mid.py
index 1111111..2222222 100644
--- a/src/mid.py
+++ b/src/mid.py
@@ -10,3 +10,4 @@
     alpha,
+    beta,
     gamma,
 )
@@ -50,1 +51,3 @@
     x = 1
+    import secret_helper
+    return unknown_mod.run(x)
"""
        diffs = [attach_limitations_wrapper(f) for f in parse_diff(raw)]
        findings = detect_functional_dependencies(diffs)
        self.assertValidFindings(findings)
        self.assertEqual(len(diffs[0].limitations), 1)

        # Truncated multiline import `beta,` must NOT be guessed.
        # Indented `unknown_mod.run(x)` with hidden scope/import must NOT be guessed.
        # Complete visible `+    import secret_helper` IS reported with scope `<unknown>`.
        self.assertEqual(len(findings), 1)
        f = findings[0]
        self.assertEqual(f["id"], "functional-dependency-import-added")
        self.assertEqual(f["relation"]["target"], "secret_helper")
        self.assertEqual(f["relation"]["scope"], "<unknown>")
        self.assertEqual(f["relation"]["context"], "partial-diff")
        self.assertEqual(f["evidence"][0]["line"], 52)
        self.assertEqual(f["evidence"][0]["change"], "+    import secret_helper")

    def test_raw_diff_docstring_import_ignored_and_plain_filediff_compatible(
        self,
    ) -> None:
        raw = '''diff --git a/src/doc.py b/src/doc.py
index 1111111..2222222 100644
--- a/src/doc.py
+++ b/src/doc.py
@@ -1,4 +1,5 @@
 """
 Example:
+import fake_doc_module
 """
 x = 1
'''
        # Plain FileDiff (without .old_source/.new_source/.limitations) must work cleanly.
        plain_diffs = parse_diff(raw)
        self.assertEqual(detect_functional_dependencies(plain_diffs), [])

    def test_raw_diff_visible_rebind_in_same_hunk_and_non_py_rename_limitation(
        self,
    ) -> None:
        raw = """diff --git a/src/rebind.py b/src/rebind.py
index 1111111..2222222 100644
--- a/src/rebind.py
+++ b/src/rebind.py
@@ -1,3 +1,3 @@
-from pkg_a import fetch
+from pkg_b import fetch
 def run():
     return fetch()
diff --git a/docs/notes.txt b/src/converted.py
similarity index 100%
rename from docs/notes.txt
rename to src/converted.py
"""
        diffs = [attach_limitations_wrapper(f) for f in parse_diff(raw)]
        findings = detect_functional_dependencies(diffs)
        self.assertValidFindings(findings)

        self.assertEqual(len(diffs[0].limitations), 1)
        self.assertEqual(len(diffs[1].limitations), 1)

        calls = [f for f in findings if f["relation"]["kind"] == "call"]
        self.assertEqual(
            [
                (
                    f["id"],
                    f["relation"]["caller"],
                    f["relation"]["callee"],
                    f["relation"]["trigger"],
                    f["relation"]["context"],
                    f["evidence"][0]["change"],
                )
                for f in calls
            ],
            [
                (
                    "functional-dependency-call-removed",
                    "run",
                    "pkg_a.fetch",
                    "import-rebound",
                    "partial-diff",
                    "-from pkg_a import fetch",
                ),
                (
                    "functional-dependency-call-added",
                    "run",
                    "pkg_b.fetch",
                    "import-rebound",
                    "partial-diff",
                    "+from pkg_b import fetch",
                ),
            ],
        )

    def test_malformed_python_records_limitation_without_crashing(self) -> None:
        # 1. Malformed new snapshot alongside valid old snapshot.
        old_src = "import os\n\ndef ok():\n    return os.getcwd()\n"
        bad_new = "import os\n\ndef broken(:\n    return 1\n"
        fd_bad_new = make_snapshot_diff("src/bad.py", "src/bad.py", old_src, bad_new)
        findings = detect_functional_dependencies([fd_bad_new])
        self.assertValidFindings(findings)
        self.assertEqual(findings, [])
        self.assertTrue(
            any("Could not parse Python AST for new side" in m for m in fd_bad_new.limitations)
        )

        # 2. Malformed newly added file (raw diff without snapshot).
        raw_bad_add = """diff --git a/src/broken_new.py b/src/broken_new.py
new file mode 100644
index 0000000..1111111
--- /dev/null
+++ b/src/broken_new.py
@@ -0,0 +1,2 @@
+def broken(:
+    pass
"""
        bad_add_diffs = [attach_limitations_wrapper(f) for f in parse_diff(raw_bad_add)]
        self.assertEqual(detect_functional_dependencies(bad_add_diffs), [])
        self.assertTrue(
            any(
                "Could not parse Python AST for new side" in m
                for m in bad_add_diffs[0].limitations
            )
        )

        # 3. Null byte in snapshot triggers ValueError in ast.parse -> graceful limitation.
        fd_null = make_snapshot_diff(
            "src/null.py", "src/null.py", "x = 1\n", "import os\x00\n"
        )
        self.assertEqual(detect_functional_dependencies([fd_null]), [])
        self.assertTrue(
            any("Could not parse Python AST" in m for m in fd_null.limitations)
        )

        # 4. UTF-8 BOM in valid Python snapshot parses cleanly.
        fd_bom = make_snapshot_diff(
            None, "src/bom.py", None, "\ufeffimport json\njson.dumps({})\n"
        )
        bom_findings = detect_functional_dependencies([fd_bom])
        self.assertValidFindings(bom_findings)
        self.assertEqual(fd_bom.limitations, [])
        self.assertEqual(len(bom_findings), 2)


if __name__ == "__main__":
    unittest.main()
