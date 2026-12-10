from __future__ import annotations

import json
from pathlib import Path
import sys
import unittest

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from change_impact.detectors import (  # noqa: E402
    DETECTORS,
    detect_cicd,
    detect_dependencies,
    detect_deployment,
    detect_functional_dependencies,
    detect_security_config,
    detect_sensitive_areas,
    detect_tests,
)
from change_impact.diff_parser import parse_diff  # noqa: E402

VALID_SEVERITIES = {"info", "low", "medium", "high", "critical"}
VALID_DETECTIONS = {"deterministic", "heuristic"}
EXPECTED_FINDING_KEYS = {
    "id",
    "category",
    "severity",
    "detection",
    "title",
    "evidence",
    "possible_impacts",
    "suggested_checks",
}
EXPECTED_EVIDENCE_KEYS = {"file", "line", "change", "detail"}
FORBIDDEN_CLAIM_TERMS = ("vulnerability", "breach", "violation", "malicious")


class DetectorTestMixin:
    def assertValidFindings(self, findings: list[dict]) -> None:
        self.assertIsInstance(findings, list)
        # Must round-trip cleanly as JSON.
        serialized = json.dumps(findings)
        self.assertEqual(json.loads(serialized), findings)

        for finding in findings:
            self.assertEqual(set(finding.keys()), EXPECTED_FINDING_KEYS)
            self.assertNotIn("confidence", finding)
            self.assertIsInstance(finding["id"], str)
            self.assertTrue(finding["id"])
            self.assertIsInstance(finding["category"], str)
            self.assertTrue(finding["category"])
            self.assertIn(finding["severity"], VALID_SEVERITIES)
            self.assertIn(finding["detection"], VALID_DETECTIONS)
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


class TestDetectorContract(unittest.TestCase, DetectorTestMixin):
    def test_detectors_tuple_exports_registered_callables(self) -> None:
        self.assertIsInstance(DETECTORS, tuple)
        self.assertEqual(len(DETECTORS), 7)
        self.assertEqual(
            DETECTORS,
            (
                detect_dependencies,
                detect_cicd,
                detect_deployment,
                detect_security_config,
                detect_tests,
                detect_sensitive_areas,
                detect_functional_dependencies,
            ),
        )
        for detector in DETECTORS:
            self.assertTrue(callable(detector))

    def test_empty_diff_produces_no_findings(self) -> None:
        diff = parse_diff("")
        for detector in DETECTORS:
            findings = detector(diff)
            self.assertEqual(findings, [])
            findings_with_paths = detector(diff, sensitive_paths=["custom/**"])
            self.assertEqual(findings_with_paths, [])

    def test_ordinary_code_and_binary_asset_produce_no_findings(self) -> None:
        raw = """diff --git a/src/utils/formatting.py b/src/utils/formatting.py
index 1111111..2222222 100644
--- a/src/utils/formatting.py
+++ b/src/utils/formatting.py
@@ -1,2 +1,3 @@
 def format_label(name: str) -> str:
-    return name.strip()
+    cleaned = name.strip()
+    return cleaned.title()
diff --git a/assets/logo.png b/assets/logo.png
index 3333333..4444444 100644
Binary files a/assets/logo.png and b/assets/logo.png differ
"""
        diff = parse_diff(raw)
        for detector in DETECTORS:
            self.assertEqual(detector(diff), [])

    def test_golden_sample_diff_produces_expected_finding(self) -> None:
        fixtures = Path(__file__).resolve().parent / "fixtures"
        diff_text = (fixtures / "golden_sample.diff").read_text(encoding="utf-8")
        expected_report = json.loads(
            (fixtures / "golden_report.json").read_text(encoding="utf-8")
        )
        diff = parse_diff(diff_text)
        all_findings: list[dict] = []
        for detector in DETECTORS:
            all_findings.extend(detector(diff))
        self.assertValidFindings(all_findings)
        self.assertEqual(all_findings, expected_report["findings"])


class TestDependenciesDetector(unittest.TestCase, DetectorTestMixin):
    def test_pyproject_pep621_add_remove_and_version_change(self) -> None:
        raw = """diff --git a/pyproject.toml b/pyproject.toml
index 1111111..2222222 100644
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -10,5 +10,5 @@
 [project]
 dependencies = [
-    "pydantic>=2.0,<2.5",
+    "pydantic>=2.7,<3.0",
-    "oldpkg==1.0.0",
+    "requests>=2.32",
 ]
"""
        findings = detect_dependencies(parse_diff(raw))
        self.assertValidFindings(findings)

        by_id = {f["id"]: f for f in findings}
        self.assertEqual(
            set(by_id.keys()),
            {"dependency-added", "dependency-removed", "dependency-version-changed"},
        )

        added = by_id["dependency-added"]
        self.assertEqual(added["category"], "supply-chain")
        self.assertEqual(added["severity"], "high")
        self.assertEqual(added["detection"], "deterministic")
        self.assertEqual(
            added["evidence"],
            [
                {
                    "file": "pyproject.toml",
                    "line": 13,
                    "change": '+    "requests>=2.32",',
                    "detail": "Dependency 'requests' was added",
                }
            ],
        )

        removed = by_id["dependency-removed"]
        self.assertEqual(removed["severity"], "medium")
        self.assertEqual(
            removed["evidence"],
            [
                {
                    "file": "pyproject.toml",
                    "line": 13,
                    "change": '-    "oldpkg==1.0.0",',
                    "detail": "Dependency 'oldpkg' was removed",
                }
            ],
        )

        changed = by_id["dependency-version-changed"]
        self.assertEqual(changed["severity"], "medium")
        self.assertEqual(len(changed["evidence"]), 2)
        self.assertEqual(changed["evidence"][0]["file"], "pyproject.toml")
        self.assertEqual(changed["evidence"][0]["line"], 12)
        self.assertEqual(
            changed["evidence"][0]["change"], '-    "pydantic>=2.0,<2.5",'
        )
        self.assertEqual(changed["evidence"][1]["file"], "pyproject.toml")
        self.assertEqual(changed["evidence"][1]["line"], 12)
        self.assertEqual(
            changed["evidence"][1]["change"], '+    "pydantic>=2.7,<3.0",'
        )

    def test_pyproject_dev_groups_and_poetry_sections(self) -> None:
        raw = """diff --git a/pyproject.toml b/pyproject.toml
index 1111111..2222222 100644
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -1,4 +1,5 @@
 [dependency-groups]
 dev = [
     "pytest>=8.0",
+    "ruff>=0.6.0",
 ]
@@ -20,3 +21,5 @@
 [tool.poetry.dependencies]
-python = "^3.11"
+python = "^3.12"
+httpx = "^0.27"
 [tool.poetry.group.dev.dependencies]
+mypy = "^1.10"
"""
        findings = detect_dependencies(parse_diff(raw))
        self.assertValidFindings(findings)

        # python constraint in poetry.dependencies is ignored; ruff & mypy are dev; httpx is runtime.
        summary = [(f["id"], f["evidence"][0]["change"]) for f in findings]
        self.assertIn(("dev-dependency-added", '+    "ruff>=0.6.0",'), summary)
        self.assertIn(("dependency-added", '+httpx = "^0.27"'), summary)
        self.assertIn(("dev-dependency-added", '+mypy = "^1.10"'), summary)
        self.assertEqual(len(findings), 3)

    def test_pyproject_unrelated_entries_produce_no_findings(self) -> None:
        raw = """diff --git a/pyproject.toml b/pyproject.toml
index 1111111..2222222 100644
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -1,9 +1,10 @@
 [project]
 name = "curbpack"
-version = "0.1.0"
+version = "0.2.0"
 description = "Assurance tooling"
 requires-python = ">=3.9"
 classifiers = [
+    "Development Status :: 4 - Beta",
 ]
 [tool.ruff]
-line-length = 88
+line-length = 100
"""
        findings = detect_dependencies(parse_diff(raw))
        self.assertEqual(findings, [])

    def test_pyproject_unscoped_hunk_is_conservative(self) -> None:
        raw = """diff --git a/pyproject.toml b/pyproject.toml
index 1111111..2222222 100644
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -40,2 +40,4 @@
     "click>=8.1",
+    "urllib3>=2.2.0",
+    "security",
 ]
"""
        findings = detect_dependencies(parse_diff(raw))
        self.assertValidFindings(findings)
        # Only versioned PEP 508 spec triggers a narrow unscoped manifest observation;
        # bare string "security" is ignored.
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["id"], "dependency-manifest-entry-changed")
        self.assertEqual(findings[0]["evidence"][0]["line"], 41)
        self.assertEqual(findings[0]["evidence"][0]["change"], '+    "urllib3>=2.2.0",')

    def test_requirements_runtime_dev_and_near_miss(self) -> None:
        raw = """diff --git a/requirements.txt b/requirements.txt
index 1111111..2222222 100644
--- a/requirements.txt
+++ b/requirements.txt
@@ -1,2 +1,4 @@
 # core deps
-PyYAML==6.0.1
+pyyaml==6.0.2
+cryptography>=42.0
+# added comment only
diff --git a/requirements-dev.txt b/requirements-dev.txt
index 1111111..2222222 100644
--- a/requirements-dev.txt
+++ b/requirements-dev.txt
@@ -1 +1 @@
-flake8==7.0.0
+ruff==0.6.0
diff --git a/requirements/extract/notes.txt b/requirements/extract/notes.txt
index 1111111..2222222 100644
--- a/requirements/extract/notes.txt
+++ b/requirements/extract/notes.txt
@@ -1 +1,2 @@
 article 10
+requests>=2.0
diff --git a/docs/testing/requirements_traceability.md b/docs/testing/requirements_traceability.md
index 1111111..2222222 100644
--- a/docs/testing/requirements_traceability.md
+++ b/docs/testing/requirements_traceability.md
@@ -1 +1,2 @@
 # Traceability
+flask==3.0.0
"""
        findings = detect_dependencies(parse_diff(raw))
        self.assertValidFindings(findings)

        ids_and_files = [(f["id"], f["evidence"][0]["file"]) for f in findings]
        self.assertIn(("dependency-version-changed", "requirements.txt"), ids_and_files)
        self.assertIn(("dependency-added", "requirements.txt"), ids_and_files)
        self.assertIn(("dev-dependency-removed", "requirements-dev.txt"), ids_and_files)
        self.assertIn(("dev-dependency-added", "requirements-dev.txt"), ids_and_files)
        self.assertEqual(len(findings), 4)

    def test_pipfile_packages_dev_and_unrelated_sections(self) -> None:
        raw = """diff --git a/Pipfile b/Pipfile
index 1111111..2222222 100644
--- a/Pipfile
+++ b/Pipfile
@@ -1,7 +1,8 @@
 [packages]
-requests = "==2.31.0"
+requests = "==2.32.3"
+flask = ">=3.0"
 [dev-packages]
-pytest = "*"
 [requires]
-python_version = "3.11"
+python_version = "3.12"
 [scripts]
+lint = "ruff check ."
"""
        findings = detect_dependencies(parse_diff(raw))
        self.assertValidFindings(findings)

        ids = {f["id"] for f in findings}
        self.assertEqual(
            ids,
            {
                "dependency-version-changed",
                "dependency-added",
                "dev-dependency-removed",
            },
        )
        self.assertEqual(len(findings), 3)

    def test_poetry_lock_only_vs_accompanied_and_unscoped_fragment(self) -> None:
        lock_only_raw = """diff --git a/poetry.lock b/poetry.lock
index 1111111..2222222 100644
--- a/poetry.lock
+++ b/poetry.lock
@@ -10,3 +10,3 @@
 [[package]]
 name = "requests"
-version = "2.31.0"
+version = "2.32.3"
"""
        findings = detect_dependencies(parse_diff(lock_only_raw))
        self.assertValidFindings(findings)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["id"], "lockfile-only-change")
        self.assertIn("requests", findings[0]["evidence"][0]["detail"])
        self.assertEqual(findings[0]["evidence"][0]["line"], 12)
        self.assertEqual(findings[0]["evidence"][0]["change"], '-version = "2.31.0"')
        self.assertEqual(findings[0]["evidence"][1]["line"], 12)
        self.assertEqual(findings[0]["evidence"][1]["change"], '+version = "2.32.3"')

        with_manifest_raw = (
            """diff --git a/pyproject.toml b/pyproject.toml
index 1111111..2222222 100644
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -1,2 +1,2 @@
 [tool.poetry.dependencies]
-requests = "^2.31.0"
+requests = "^2.32.3"
"""
            + lock_only_raw
        )
        findings_both = detect_dependencies(parse_diff(with_manifest_raw))
        self.assertValidFindings(findings_both)
        lock_findings = [
            f for f in findings_both if f["evidence"][0]["file"] == "poetry.lock"
        ]
        self.assertEqual(len(lock_findings), 1)
        self.assertEqual(lock_findings[0]["id"], "lockfile-changed")

        hash_only_raw = """diff --git a/poetry.lock b/poetry.lock
index 1111111..2222222 100644
--- a/poetry.lock
+++ b/poetry.lock
@@ -90,1 +90,1 @@
-    {file = "pkg-1.0.whl", hash = "sha256:aaaa"},
+    {file = "pkg-1.0.whl", hash = "sha256:bbbb"},
"""
        hash_findings = detect_dependencies(parse_diff(hash_only_raw))
        self.assertValidFindings(hash_findings)
        self.assertEqual(len(hash_findings), 1)
        self.assertEqual(hash_findings[0]["id"], "lockfile-only-change")
        self.assertIn("not shown", hash_findings[0]["evidence"][0]["detail"].lower())

    def test_package_json_trailing_comma_and_unrelated_sections(self) -> None:
        raw = """diff --git a/package.json b/package.json
index 1111111..2222222 100644
--- a/package.json
+++ b/package.json
@@ -1,14 +1,17 @@
 {
   "name": "curbpack-ui",
-  "version": "1.0.0",
+  "version": "1.0.1",
   "scripts": {
+    "lint": "eslint ."
   },
   "engines": {
+    "node": ">=20.0.0"
   },
   "dependencies": {
-    "axios": "^1.6.0"
+    "axios": "^1.6.0",
+    "@scope/widget": "^2.1.0"
   },
   "devDependencies": {
-    "vitest": "^1.0.0"
+    "vitest": "^2.0.0"
   }
 }
"""
        findings = detect_dependencies(parse_diff(raw))
        self.assertValidFindings(findings)

        # axios only gained a trailing comma -> must NOT be reported.
        # version, scripts, engines -> must NOT be reported.
        self.assertEqual(len(findings), 2)
        by_id = {f["id"]: f for f in findings}
        self.assertEqual(
            set(by_id.keys()), {"dependency-added", "dev-dependency-version-changed"}
        )
        self.assertEqual(
            by_id["dependency-added"]["evidence"][0]["change"],
            '+    "@scope/widget": "^2.1.0"',
        )
        self.assertEqual(by_id["dependency-added"]["evidence"][0]["line"], 12)
        self.assertEqual(
            by_id["dev-dependency-version-changed"]["evidence"][0]["change"],
            '-    "vitest": "^1.0.0"',
        )
        self.assertEqual(
            by_id["dev-dependency-version-changed"]["evidence"][1]["change"],
            '+    "vitest": "^2.0.0"',
        )

    def test_package_lock_json_root_version_ignored_vs_node_modules_change(self) -> None:
        root_only_raw = """diff --git a/package-lock.json b/package-lock.json
index 1111111..2222222 100644
--- a/package-lock.json
+++ b/package-lock.json
@@ -1,4 +1,4 @@
 {
   "name": "curbpack-ui",
-  "version": "1.0.0",
+  "version": "1.0.1",
   "lockfileVersion": 3
"""
        self.assertEqual(detect_dependencies(parse_diff(root_only_raw)), [])

        dep_lock_raw = """diff --git a/package-lock.json b/package-lock.json
index 1111111..2222222 100644
--- a/package-lock.json
+++ b/package-lock.json
@@ -25,4 +25,4 @@
     "node_modules/axios": {
-      "version": "1.6.0",
+      "version": "1.7.2",
       "resolved": "https://registry.npmjs.org/axios/-/axios-1.7.2.tgz"
     }
"""
        findings = detect_dependencies(parse_diff(dep_lock_raw))
        self.assertValidFindings(findings)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["id"], "lockfile-only-change")
        self.assertIn("axios", findings[0]["evidence"][0]["detail"])
        self.assertEqual(findings[0]["evidence"][0]["line"], 26)

        accompanied_raw = (
            """diff --git a/package.json b/package.json
index 1111111..2222222 100644
--- a/package.json
+++ b/package.json
@@ -5,3 +5,3 @@
   "dependencies": {
-    "axios": "^1.6.0"
+    "axios": "^1.7.2"
   }
"""
            + dep_lock_raw
        )
        acc_findings = detect_dependencies(parse_diff(accompanied_raw))
        self.assertValidFindings(acc_findings)
        lock_acc = [
            f for f in acc_findings if f["evidence"][0]["file"] == "package-lock.json"
        ]
        self.assertEqual(len(lock_acc), 1)
        self.assertEqual(lock_acc[0]["id"], "lockfile-changed")

        unscoped_pkg_json = """diff --git a/package.json b/package.json
index 1111111..2222222 100644
--- a/package.json
+++ b/package.json
@@ -40,2 +40,4 @@
     "react": "^18.2.0",
+    "zod": "^3.22.0",
+    "build": "vite build"
   }
"""
        unscoped_findings = detect_dependencies(parse_diff(unscoped_pkg_json))
        self.assertValidFindings(unscoped_findings)
        self.assertEqual(len(unscoped_findings), 1)
        self.assertEqual(unscoped_findings[0]["id"], "dependency-manifest-entry-changed")
        self.assertEqual(unscoped_findings[0]["evidence"][0]["line"], 41)

    def test_package_json_overrides_resolutions_and_bundle_not_runtime_deps(
        self,
    ) -> None:
        raw = """diff --git a/package.json b/package.json
index 1111111..2222222 100644
--- a/package.json
+++ b/package.json
@@ -1,11 +1,16 @@
 {
   "name": "curbpack-ui",
   "overrides": {
-    "minimist": "1.2.6"
+    "minimist": "1.2.8",
+    "foo": {
+      "bar": "2.0.0"
+    }
   },
   "resolutions": {
+    "semver": "7.6.0"
   },
   "bundledDependencies": [
+    "helper-pkg"
   ],
-  "bundleDependencies": false
+  "bundleDependencies": true
 }
"""
        findings = detect_dependencies(parse_diff(raw))
        self.assertValidFindings(findings)
        self.assertEqual(len(findings), 4)

        for finding in findings:
            self.assertEqual(finding["id"], "dependency-manifest-entry-changed")
            self.assertNotIn("runtime", finding["title"].lower())
            self.assertNotIn("direct", finding["title"].lower())
            for ev in finding["evidence"]:
                self.assertNotIn("runtime dependency", ev["detail"].lower())

        details = " ".join(ev["detail"] for f in findings for ev in f["evidence"])
        self.assertIn("minimist", details)
        self.assertIn("foo > bar", details)
        self.assertIn("semver", details)
        self.assertIn("helper-pkg", details)

    def test_package_json_inline_objects_and_compact_single_line_manifest(
        self,
    ) -> None:
        inline_raw = """diff --git a/package.json b/package.json
index 1111111..2222222 100644
--- a/package.json
+++ b/package.json
@@ -1,6 +1,6 @@
 {
   "name": "app",
-  "dependencies": {"axios": "^1.6.0"},
+  "dependencies": {"axios": "^1.6.0", "lodash": "^4.17.21"},
-  "devDependencies": {"vitest": "^1.0.0"},
+  "devDependencies": {"vitest": "^2.0.0"},
-  "scripts": {"test": "vitest"}
+  "scripts": {"test": "vitest --run"}
 }
"""
        inline_findings = detect_dependencies(parse_diff(inline_raw))
        self.assertValidFindings(inline_findings)
        self.assertEqual(len(inline_findings), 2)
        by_id = {f["id"]: f for f in inline_findings}
        self.assertEqual(
            set(by_id.keys()), {"dependency-added", "dev-dependency-version-changed"}
        )
        self.assertIn("lodash", by_id["dependency-added"]["evidence"][0]["detail"])
        self.assertEqual(by_id["dependency-added"]["evidence"][0]["line"], 3)
        self.assertIn(
            "vitest", by_id["dev-dependency-version-changed"]["evidence"][0]["detail"]
        )

        compact_raw = """diff --git a/package.json b/package.json
index 1111111..2222222 100644
--- a/package.json
+++ b/package.json
@@ -1 +1 @@
-{"name":"app","version":"1.0.0","dependencies":{"axios":"^1.6.0"},"overrides":{"minimist":"1.2.6"},"scripts":{"test":"vitest"}}
+{"name":"app","version":"1.0.1","dependencies":{"axios":"^1.7.0","lodash":"^4.17.21"},"devDependencies":{"vitest":"^2.0.0"},"overrides":{"minimist":"1.2.8"},"scripts":{"test":"vitest --run"}}
"""
        compact_findings = detect_dependencies(parse_diff(compact_raw))
        self.assertValidFindings(compact_findings)
        compact_ids = {f["id"] for f in compact_findings}
        self.assertEqual(
            compact_ids,
            {
                "dependency-version-changed",
                "dependency-added",
                "dev-dependency-added",
                "dependency-manifest-entry-changed",
            },
        )
        self.assertEqual(len(compact_findings), 4)

        reformat_raw = """diff --git a/package.json b/package.json
index 1111111..2222222 100644
--- a/package.json
+++ b/package.json
@@ -1 +1,7 @@
-{"name":"app","dependencies":{"axios":"^1.6.0"}}
+{
+  "name": "app",
+  "dependencies": {
+    "axios": "^1.6.0",
+    "zod": "^3.22.0"
+  }
+}
"""
        reformat_findings = detect_dependencies(parse_diff(reformat_raw))
        self.assertValidFindings(reformat_findings)
        self.assertEqual(len(reformat_findings), 1)
        self.assertEqual(reformat_findings[0]["id"], "dependency-added")
        self.assertIn("zod", reformat_findings[0]["evidence"][0]["detail"])
        self.assertEqual(reformat_findings[0]["evidence"][0]["line"], 5)

    def test_package_json_independent_per_side_stacks_and_scope_adjustments(
        self,
    ) -> None:
        # 1. Section-name replacement with unchanged context line underneath (runtime -> dev).
        header_rename_raw = """diff --git a/package.json b/package.json
index 1111111..2222222 100644
--- a/package.json
+++ b/package.json
@@ -1,5 +1,5 @@
 {
-  "dependencies": {
+  "devDependencies": {
     "axios": "^1.6.0"
   }
 }
"""
        rename_findings = detect_dependencies(parse_diff(header_rename_raw))
        self.assertValidFindings(rename_findings)
        self.assertEqual(len(rename_findings), 1)
        self.assertEqual(rename_findings[0]["id"], "dependency-scope-changed")
        self.assertEqual(rename_findings[0]["severity"], "medium")
        self.assertIn("runtime to dev", rename_findings[0]["title"].lower())
        self.assertEqual(rename_findings[0]["evidence"][0]["line"], 2)
        self.assertEqual(
            rename_findings[0]["evidence"][0]["change"], '-  "dependencies": {'
        )
        self.assertEqual(rename_findings[0]["evidence"][1]["line"], 2)
        self.assertEqual(
            rename_findings[0]["evidence"][1]["change"], '+  "devDependencies": {'
        )

        # 2. Section-name replacement PLUS line edit underneath: old side must stay runtime!
        header_and_ver_raw = """diff --git a/package.json b/package.json
index 1111111..2222222 100644
--- a/package.json
+++ b/package.json
@@ -1,5 +1,5 @@
 {
-  "dependencies": {
+  "devDependencies": {
-    "axios": "^1.6.0"
+    "axios": "^1.7.0"
   }
 }
"""
        both_findings = detect_dependencies(parse_diff(header_and_ver_raw))
        self.assertValidFindings(both_findings)
        self.assertEqual(len(both_findings), 1)
        self.assertEqual(both_findings[0]["id"], "dependency-scope-changed")
        self.assertEqual(both_findings[0]["evidence"][0]["line"], 3)
        self.assertEqual(
            both_findings[0]["evidence"][0]["change"], '-    "axios": "^1.6.0"'
        )
        self.assertEqual(both_findings[0]["evidence"][1]["line"], 3)
        self.assertEqual(
            both_findings[0]["evidence"][1]["change"], '+    "axios": "^1.7.0"'
        )

        # 3. Moving lines between dependencies and devDependencies (runtime->dev and dev->runtime).
        move_raw = """diff --git a/package.json b/package.json
index 1111111..2222222 100644
--- a/package.json
+++ b/package.json
@@ -1,10 +1,10 @@
 {
   "dependencies": {
-    "eslint": "^8.57.0",
-    "react": "^18.2.0"
+    "react": "^18.2.0",
+    "zod": "^3.22.0"
   },
   "devDependencies": {
-    "zod": "^3.22.0",
+    "eslint": "^8.57.0",
     "vitest": "^1.0.0"
   }
 }
"""
        move_findings = detect_dependencies(parse_diff(move_raw))
        self.assertValidFindings(move_findings)
        self.assertEqual(len(move_findings), 2)
        by_title = {f["title"]: f for f in move_findings}
        self.assertIn("Dependency scope changed (runtime to dev)", by_title)
        self.assertIn("Dependency scope changed (dev to runtime)", by_title)
        self.assertEqual(
            by_title["Dependency scope changed (runtime to dev)"]["severity"],
            "medium",
        )
        self.assertEqual(
            by_title["Dependency scope changed (dev to runtime)"]["severity"],
            "high",
        )

        # 4. Replacing "scripts" block with "dependencies" block does not misclassify old script lines.
        scripts_to_deps_raw = """diff --git a/package.json b/package.json
index 1111111..2222222 100644
--- a/package.json
+++ b/package.json
@@ -1,5 +1,5 @@
 {
-  "scripts": {
-    "lint": "eslint ."
+  "dependencies": {
+    "zod": "^3.22.0"
   }
 }
"""
        s2d_findings = detect_dependencies(parse_diff(scripts_to_deps_raw))
        self.assertValidFindings(s2d_findings)
        self.assertEqual(len(s2d_findings), 1)
        self.assertEqual(s2d_findings[0]["id"], "dependency-added")
        self.assertIn("zod", s2d_findings[0]["evidence"][0]["detail"])

    def test_csproj_package_references_vs_property_group(self) -> None:
        raw = """diff --git a/src/App/App.csproj b/src/App/App.csproj
index 1111111..2222222 100644
--- a/src/App/App.csproj
+++ b/src/App/App.csproj
@@ -1,12 +1,14 @@
 <Project Sdk="Microsoft.NET.Sdk">
   <PropertyGroup>
     <TargetFramework>net8.0</TargetFramework>
-    <Version>1.0.0</Version>
+    <Version>1.1.0</Version>
   </PropertyGroup>
   <ItemGroup>
-    <PackageReference Include="Newtonsoft.Json" Version="13.0.1" />
+    <PackageReference Include="Newtonsoft.Json" Version="13.0.3" />
+    <PackageReference Include="Serilog" Version="4.0.0" />
+    <PackageReference Include="StyleCop.Analyzers" Version="1.2.0" PrivateAssets="all" />
     <PackageReference Include="Polly">
-      <Version>8.0.0</Version>
+      <Version>8.4.0</Version>
     </PackageReference>
   </ItemGroup>
 </Project>
diff --git a/tests/App.Tests/App.Tests.csproj b/tests/App.Tests/App.Tests.csproj
index 1111111..2222222 100644
--- a/tests/App.Tests/App.Tests.csproj
+++ b/tests/App.Tests/App.Tests.csproj
@@ -5,2 +5,3 @@
   <ItemGroup>
+    <PackageReference Include="xunit" Version="2.9.0" />
   </ItemGroup>
"""
        findings = detect_dependencies(parse_diff(raw))
        self.assertValidFindings(findings)

        summary = [
            (f["id"], f["evidence"][0]["file"], f["evidence"][0]["change"].strip())
            for f in findings
        ]
        self.assertIn(
            (
                "dependency-version-changed",
                "src/App/App.csproj",
                '-    <PackageReference Include="Newtonsoft.Json" Version="13.0.1" />',
            ),
            summary,
        )
        self.assertIn(
            (
                "dependency-added",
                "src/App/App.csproj",
                '+    <PackageReference Include="Serilog" Version="4.0.0" />',
            ),
            summary,
        )
        self.assertIn(
            (
                "dev-dependency-added",
                "src/App/App.csproj",
                '+    <PackageReference Include="StyleCop.Analyzers" Version="1.2.0" PrivateAssets="all" />',
            ),
            summary,
        )
        self.assertIn(
            (
                "dependency-version-changed",
                "src/App/App.csproj",
                "-      <Version>8.0.0</Version>",
            ),
            summary,
        )
        self.assertIn(
            (
                "dev-dependency-added",
                "tests/App.Tests/App.Tests.csproj",
                '+    <PackageReference Include="xunit" Version="2.9.0" />',
            ),
            summary,
        )
        # PropertyGroup <Version> must NOT be reported.
        self.assertEqual(len(findings), 5)


class TestCicdDetector(unittest.TestCase, DetectorTestMixin):
    def test_workflow_modified_and_gitlab_added_and_azure_deleted(self) -> None:
        raw = """diff --git a/.github/workflows/ci.yml b/.github/workflows/ci.yml
index 1111111..2222222 100644
--- a/.github/workflows/ci.yml
+++ b/.github/workflows/ci.yml
@@ -10,3 +10,4 @@
 jobs:
   test:
-    runs-on: ubuntu-22.04
+    runs-on: ubuntu-24.04
+    permissions: write-all
diff --git a/.gitlab-ci.yml b/.gitlab-ci.yml
new file mode 100644
index 0000000..1111111
--- /dev/null
+++ b/.gitlab-ci.yml
@@ -0,0 +1,2 @@
+stages:
+  - test
diff --git a/azure-pipelines.yml b/azure-pipelines.yml
deleted file mode 100644
index 1111111..0000000
--- a/azure-pipelines.yml
+++ /dev/null
@@ -1,2 +0,0 @@
-trigger:
-  - main
diff --git a/Jenkinsfile b/Jenkinsfile
index 1111111..2222222 100644
--- a/Jenkinsfile
+++ b/Jenkinsfile
@@ -1,2 +1,2 @@
 pipeline {
-  agent any
+  agent { docker { image 'python:3.12' } }
"""
        findings = detect_cicd(parse_diff(raw))
        self.assertValidFindings(findings)
        self.assertEqual(len(findings), 4)

        by_file = {f["evidence"][0]["file"]: f for f in findings}
        gh = by_file[".github/workflows/ci.yml"]
        self.assertEqual(gh["id"], "cicd-config-modified")
        self.assertEqual(gh["category"], "delivery")
        self.assertEqual(gh["detection"], "deterministic")
        self.assertEqual(gh["evidence"][0]["line"], 12)
        self.assertEqual(gh["evidence"][0]["change"], "-    runs-on: ubuntu-22.04")
        self.assertEqual(gh["evidence"][1]["line"], 12)
        self.assertEqual(gh["evidence"][1]["change"], "+    runs-on: ubuntu-24.04")

        gl = by_file[".gitlab-ci.yml"]
        self.assertEqual(gl["id"], "cicd-config-added")
        self.assertEqual(gl["evidence"][0]["line"], 1)

        az = by_file["azure-pipelines.yml"]
        self.assertEqual(az["id"], "cicd-config-deleted")
        self.assertEqual(az["evidence"][0]["file"], "azure-pipelines.yml")
        self.assertEqual(az["evidence"][0]["line"], 1)
        self.assertEqual(az["evidence"][0]["change"], "-trigger:")

        jk = by_file["Jenkinsfile"]
        self.assertEqual(jk["id"], "cicd-config-modified")

    def test_cicd_rename_side_correct_evidence_and_near_misses(self) -> None:
        raw = """diff --git a/.github/workflows/old.yml b/docs/archived-old.yml
similarity index 100%
rename from .github/workflows/old.yml
rename to docs/archived-old.yml
diff --git a/.github/ISSUE_TEMPLATE/bug.md b/.github/ISSUE_TEMPLATE/bug.md
index 1111111..2222222 100644
--- a/.github/ISSUE_TEMPLATE/bug.md
+++ b/.github/ISSUE_TEMPLATE/bug.md
@@ -1 +1,2 @@
 # Bug
+steps
diff --git a/src/jenkins_client.py b/src/jenkins_client.py
index 1111111..2222222 100644
--- a/src/jenkins_client.py
+++ b/src/jenkins_client.py
@@ -1 +1,2 @@
 x = 1
+y = 2
"""
        findings = detect_cicd(parse_diff(raw))
        self.assertValidFindings(findings)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["id"], "cicd-config-deleted")
        self.assertEqual(findings[0]["evidence"][0]["file"], ".github/workflows/old.yml")
        self.assertIsNone(findings[0]["evidence"][0]["line"])


class TestDeploymentDetector(unittest.TestCase, DetectorTestMixin):
    def test_container_k8s_helm_and_deploy_scripts(self) -> None:
        raw = """diff --git a/Dockerfile.prod b/Dockerfile.prod
index 1111111..2222222 100644
--- a/Dockerfile.prod
+++ b/Dockerfile.prod
@@ -1,2 +1,2 @@
-FROM python:3.11-slim
+FROM python:3.12-slim
 WORKDIR /app
diff --git a/docker-compose.yml b/docker-compose.yml
index 1111111..2222222 100644
--- a/docker-compose.yml
+++ b/docker-compose.yml
@@ -3,2 +3,3 @@
   web:
     ports:
+      - "0.0.0.0:8080:8080"
diff --git a/k8s/deployment.yaml b/k8s/deployment.yaml
new file mode 100644
index 0000000..1111111
--- /dev/null
+++ b/k8s/deployment.yaml
@@ -0,0 +1,2 @@
+apiVersion: apps/v1
+kind: Deployment
diff --git a/charts/app/Chart.yaml b/charts/app/Chart.yaml
index 1111111..2222222 100644
--- a/charts/app/Chart.yaml
+++ b/charts/app/Chart.yaml
@@ -1,2 +1,2 @@
 name: app
-version: 0.1.0
+version: 0.2.0
diff --git a/scripts/deploy/rollout.sh b/scripts/deploy/rollout.sh
deleted file mode 100644
index 1111111..0000000
--- a/scripts/deploy/rollout.sh
+++ /dev/null
@@ -1,2 +0,0 @@
-#!/usr/bin/env bash
-kubectl apply -f k8s/
"""
        findings = detect_deployment(parse_diff(raw))
        self.assertValidFindings(findings)
        self.assertEqual(len(findings), 5)

        by_file = {f["evidence"][0]["file"]: f for f in findings}
        self.assertEqual(by_file["Dockerfile.prod"]["category"], "deployment")
        self.assertEqual(by_file["Dockerfile.prod"]["id"], "deployment-config-modified")
        self.assertEqual(by_file["k8s/deployment.yaml"]["id"], "deployment-config-added")
        self.assertEqual(
            by_file["scripts/deploy/rollout.sh"]["id"], "deployment-config-deleted"
        )
        self.assertEqual(by_file["scripts/deploy/rollout.sh"]["evidence"][0]["line"], 1)
        self.assertEqual(
            by_file["scripts/deploy/rollout.sh"]["evidence"][0]["change"],
            "-#!/usr/bin/env bash",
        )

    def test_ordinary_yaml_files_are_not_deployment_configs(self) -> None:
        raw = """diff --git a/config/settings.yaml b/config/settings.yaml
index 1111111..2222222 100644
--- a/config/settings.yaml
+++ b/config/settings.yaml
@@ -1 +1,2 @@
 theme: light
+locale: en
diff --git a/docs/openapi.yml b/docs/openapi.yml
index 1111111..2222222 100644
--- a/docs/openapi.yml
+++ b/docs/openapi.yml
@@ -1 +1,2 @@
 openapi: 3.1.0
+info: {}
diff --git a/.github/workflows/ci.yml b/.github/workflows/ci.yml
index 1111111..2222222 100644
--- a/.github/workflows/ci.yml
+++ b/.github/workflows/ci.yml
@@ -1 +1,2 @@
 name: CI
+on: push
"""
        self.assertEqual(detect_deployment(parse_diff(raw)), [])


class TestSecurityConfigDetector(unittest.TestCase, DetectorTestMixin):
    def test_named_security_configs_across_subcategories(self) -> None:
        raw = """diff --git a/.gitleaks.toml b/.gitleaks.toml
index 1111111..2222222 100644
--- a/.gitleaks.toml
+++ b/.gitleaks.toml
@@ -1,3 +1,4 @@
 [allowlist]
 paths = [
+  "tests/fixtures/.*"
 ]
diff --git a/.semgrep.yml b/.semgrep.yml
new file mode 100644
index 0000000..1111111
--- /dev/null
+++ b/.semgrep.yml
@@ -0,0 +1,2 @@
+rules:
+  - id: custom-rule
diff --git a/.github/dependabot.yml b/.github/dependabot.yml
index 1111111..2222222 100644
--- a/.github/dependabot.yml
+++ b/.github/dependabot.yml
@@ -1,2 +1,2 @@
 version: 2
-updates: []
+updates: [{package-ecosystem: pip}]
diff --git a/config/rbac.yaml b/config/rbac.yaml
index 1111111..2222222 100644
--- a/config/rbac.yaml
+++ b/config/rbac.yaml
@@ -1,2 +1,3 @@
 roles:
   - viewer
+  - admin
diff --git a/k8s/network-policy.yaml b/k8s/network-policy.yaml
deleted file mode 100644
index 1111111..0000000
--- a/k8s/network-policy.yaml
+++ /dev/null
@@ -1,2 +0,0 @@
-apiVersion: networking.k8s.io/v1
-kind: NetworkPolicy
"""
        findings = detect_security_config(parse_diff(raw))
        self.assertValidFindings(findings)
        self.assertEqual(len(findings), 5)

        by_file = {f["evidence"][0]["file"]: f for f in findings}
        self.assertEqual(by_file[".gitleaks.toml"]["category"], "security-config")
        self.assertEqual(by_file[".gitleaks.toml"]["id"], "security-config-modified")
        self.assertEqual(by_file[".semgrep.yml"]["id"], "security-config-added")
        self.assertEqual(
            by_file["k8s/network-policy.yaml"]["id"], "security-config-deleted"
        )
        self.assertEqual(by_file["k8s/network-policy.yaml"]["evidence"][0]["line"], 1)
        self.assertEqual(
            by_file["k8s/network-policy.yaml"]["evidence"][0]["change"],
            "-apiVersion: networking.k8s.io/v1",
        )

    def test_arbitrary_files_with_security_words_not_matched(self) -> None:
        raw = """diff --git a/src/auth_helper.py b/src/auth_helper.py
index 1111111..2222222 100644
--- a/src/auth_helper.py
+++ b/src/auth_helper.py
@@ -1 +1,2 @@
 def helper():
+    return True
diff --git a/docs/security_notes.md b/docs/security_notes.md
index 1111111..2222222 100644
--- a/docs/security_notes.md
+++ b/docs/security_notes.md
@@ -1 +1,2 @@
 # Notes
+See rbac and network policy guidelines.
"""
        self.assertEqual(detect_security_config(parse_diff(raw)), [])


class TestTestsDetector(unittest.TestCase, DetectorTestMixin):
    def test_deleted_test_file_emits_single_deleted_finding_with_old_side_evidence(
        self,
    ) -> None:
        raw = """diff --git a/tests/test_auth.py b/tests/test_auth.py
deleted file mode 100644
index 1111111..0000000
--- a/tests/test_auth.py
+++ /dev/null
@@ -1,4 +0,0 @@
-def test_login():
-    assert True
-def test_logout():
-    assert True
"""
        findings = detect_tests(parse_diff(raw))
        self.assertValidFindings(findings)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["id"], "test-file-deleted")
        self.assertEqual(findings[0]["category"], "testing")
        self.assertEqual(findings[0]["evidence"][0]["file"], "tests/test_auth.py")
        self.assertEqual(findings[0]["evidence"][0]["line"], 1)
        self.assertEqual(findings[0]["evidence"][0]["change"], "-def test_login():")

    def test_removed_function_removed_assertion_and_added_skip(self) -> None:
        raw = """diff --git a/tests/test_policy.py b/tests/test_policy.py
index 1111111..2222222 100644
--- a/tests/test_policy.py
+++ b/tests/test_policy.py
@@ -1,12 +1,10 @@
 import pytest
 
+@pytest.mark.skip(reason="flaky")
 def test_active():
     result = run()
-    assert result.allowed
     return result
 
-def test_removed_check():
-    assert check()
 
 def test_updated_signature(x):
-    assert x == 1
+    assert x == 2
"""
        findings = detect_tests(parse_diff(raw))
        self.assertValidFindings(findings)

        by_id = {f["id"]: f for f in findings}
        # test_updated_signature replaced 1 assertion with 1 assertion -> not removed!
        self.assertEqual(
            set(by_id.keys()),
            {"test-skip-added", "test-assertion-removed", "test-function-removed"},
        )

        skip = by_id["test-skip-added"]
        self.assertEqual(skip["evidence"][0]["file"], "tests/test_policy.py")
        self.assertEqual(skip["evidence"][0]["line"], 3)
        self.assertEqual(
            skip["evidence"][0]["change"], '+@pytest.mark.skip(reason="flaky")'
        )

        assertion = by_id["test-assertion-removed"]
        self.assertEqual(assertion["evidence"][0]["file"], "tests/test_policy.py")
        self.assertEqual(assertion["evidence"][0]["line"], 5)
        self.assertEqual(assertion["evidence"][0]["change"], "-    assert result.allowed")

        func = by_id["test-function-removed"]
        self.assertEqual(func["evidence"][0]["file"], "tests/test_policy.py")
        self.assertEqual(func["evidence"][0]["line"], 8)
        self.assertEqual(func["evidence"][0]["change"], "-def test_removed_check():")

    def test_signature_edit_and_new_test_and_non_test_assert_are_not_flagged(
        self,
    ) -> None:
        raw = """diff --git a/tests/test_math.py b/tests/test_math.py
index 1111111..2222222 100644
--- a/tests/test_math.py
+++ b/tests/test_math.py
@@ -1,3 +1,7 @@
-def test_add(self):
+def test_add(self, fixture):
     # @pytest.mark.skip
-    self.assertEqual(1 + 1, 2)
+    self.assertEqual(1 + 1, 2)
+    self.assertEqual(2 + 2, 4)
+
+def test_subtract(self):
+    self.assertEqual(3 - 1, 2)
diff --git a/src/math_utils.py b/src/math_utils.py
index 1111111..2222222 100644
--- a/src/math_utils.py
+++ b/src/math_utils.py
@@ -1,3 +1,2 @@
 def divide(a, b):
-    assert b != 0
     return a / b
"""
        self.assertEqual(detect_tests(parse_diff(raw)), [])

    def test_test_config_files_and_pyproject_pytest_section(self) -> None:
        raw = """diff --git a/pytest.ini b/pytest.ini
index 1111111..2222222 100644
--- a/pytest.ini
+++ b/pytest.ini
@@ -1,2 +1,2 @@
 [pytest]
-addopts = -q
+addopts = -q -k "not slow"
diff --git a/pyproject.toml b/pyproject.toml
index 1111111..2222222 100644
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -1,2 +1,2 @@
 [project]
-version = "0.1.0"
+version = "0.2.0"
@@ -30,2 +30,2 @@
 [tool.coverage.report]
-fail_under = 90
+fail_under = 70
"""
        findings = detect_tests(parse_diff(raw))
        self.assertValidFindings(findings)
        self.assertEqual(len(findings), 2)
        by_file = {f["evidence"][0]["file"]: f for f in findings}
        self.assertEqual(by_file["pytest.ini"]["id"], "test-config-modified")
        self.assertEqual(by_file["pyproject.toml"]["id"], "test-config-modified")
        self.assertEqual(by_file["pyproject.toml"]["evidence"][0]["line"], 31)
        self.assertEqual(
            by_file["pyproject.toml"]["evidence"][0]["change"], "-fail_under = 90"
        )

    def test_js_skip_replacement_and_net_assertion_reduction(self) -> None:
        raw = """diff --git a/web/auth.test.ts b/web/auth.test.ts
index 1111111..2222222 100644
--- a/web/auth.test.ts
+++ b/web/auth.test.ts
@@ -1,5 +1,4 @@
-it("checks token", () => {
+it.skip("checks token", () => {
   const res = verify();
-  expect(res.ok).toBe(true);
-  expect(res.user).toBe("alice");
+  expect(res.ok).toBe(true);
 });
"""
        findings = detect_tests(parse_diff(raw))
        self.assertValidFindings(findings)
        ids = {f["id"] for f in findings}
        self.assertEqual(ids, {"test-skip-added", "test-assertion-removed"})
        self.assertNotIn("test-function-removed", ids)


class TestSensitiveAreasDetector(unittest.TestCase, DetectorTestMixin):
    def test_builtin_domains_detected_as_heuristic(self) -> None:
        raw = """diff --git a/src/auth/login.py b/src/auth/login.py
index 1111111..2222222 100644
--- a/src/auth/login.py
+++ b/src/auth/login.py
@@ -1,1 +1,2 @@
 def login(user):
+    return issue_token(user)
diff --git a/studio/pack/signing.py b/studio/pack/signing.py
index 1111111..2222222 100644
--- a/studio/pack/signing.py
+++ b/studio/pack/signing.py
@@ -10,1 +10,2 @@
 def verify_pack(data):
+    return verify_ed25519(data)
diff --git a/src/logging/audit_log.py b/src/logging/audit_log.py
index 1111111..2222222 100644
--- a/src/logging/audit_log.py
+++ b/src/logging/audit_log.py
@@ -5,1 +5,2 @@
 def record(event):
+    write_entry(event)
"""
        findings = detect_sensitive_areas(parse_diff(raw))
        self.assertValidFindings(findings)
        self.assertEqual(len(findings), 3)
        for finding in findings:
            self.assertEqual(finding["id"], "sensitive-area-changed")
            self.assertEqual(finding["category"], "security-sensitive-code")
            self.assertEqual(finding["detection"], "heuristic")

        by_file = {f["evidence"][0]["file"]: f for f in findings}
        self.assertIn("authentication", by_file["src/auth/login.py"]["title"].lower())
        self.assertIn("cryptography", by_file["studio/pack/signing.py"]["title"].lower())
        self.assertIn(
            "audit", by_file["src/logging/audit_log.py"]["title"].lower()
        )

    def test_builtin_code_pattern_in_generic_module(self) -> None:
        raw = """diff --git a/src/http_client.py b/src/http_client.py
index 1111111..2222222 100644
--- a/src/http_client.py
+++ b/src/http_client.py
@@ -12,2 +12,2 @@
 def fetch(url):
-    return requests.get(url)
+    return requests.get(url, verify=False)
"""
        findings = detect_sensitive_areas(parse_diff(raw))
        self.assertValidFindings(findings)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["detection"], "heuristic")
        self.assertEqual(findings[0]["evidence"][0]["file"], "src/http_client.py")
        self.assertEqual(findings[0]["evidence"][0]["line"], 13)
        self.assertEqual(
            findings[0]["evidence"][0]["change"],
            "+    return requests.get(url, verify=False)",
        )

    def test_custom_sensitive_paths_glob_matching_and_empty_sequence(self) -> None:
        raw = """diff --git a/billing/payout/transfer.py b/billing/payout/transfer.py
index 1111111..2222222 100644
--- a/billing/payout/transfer.py
+++ b/billing/payout/transfer.py
@@ -1,1 +1,2 @@
 def send_payout(amount):
+    return amount
"""
        # Without custom sensitive_paths, billing/payout/transfer.py is not matched.
        self.assertEqual(detect_sensitive_areas(parse_diff(raw)), [])
        self.assertEqual(
            detect_sensitive_areas(parse_diff(raw), sensitive_paths=[]), []
        )

        findings = detect_sensitive_areas(
            parse_diff(raw), sensitive_paths=["billing/payout/**"]
        )
        self.assertValidFindings(findings)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["detection"], "heuristic")
        self.assertEqual(
            findings[0]["evidence"][0]["file"], "billing/payout/transfer.py"
        )
        self.assertEqual(findings[0]["evidence"][0]["line"], 2)
        self.assertIn("billing/payout/**", findings[0]["evidence"][0]["detail"])

        # Directory trailing-slash pattern also works.
        dir_findings = detect_sensitive_areas(
            parse_diff(raw), sensitive_paths=["billing/payout/"]
        )
        self.assertValidFindings(dir_findings)
        self.assertEqual(len(dir_findings), 1)

    def test_near_misses_docs_tests_and_design_not_matched(self) -> None:
        raw = """diff --git a/docs/crypto_guide.md b/docs/crypto_guide.md
index 1111111..2222222 100644
--- a/docs/crypto_guide.md
+++ b/docs/crypto_guide.md
@@ -1 +1,2 @@
 # Crypto
+Use Ed25519 keys.
diff --git a/tests/test_auth.py b/tests/test_auth.py
index 1111111..2222222 100644
--- a/tests/test_auth.py
+++ b/tests/test_auth.py
@@ -1 +1,2 @@
 def test_auth():
+    assert True
diff --git a/src/design/layout.py b/src/design/layout.py
index 1111111..2222222 100644
--- a/src/design/layout.py
+++ b/src/design/layout.py
@@ -1 +1,2 @@
 def assign_column():
+    return 1
"""
        self.assertEqual(detect_sensitive_areas(parse_diff(raw)), [])

    def test_pure_rename_out_of_sensitive_area_uses_old_path_evidence(self) -> None:
        raw = """diff --git a/src/auth/login.py b/src/misc/helper.py
similarity index 100%
rename from src/auth/login.py
rename to src/misc/helper.py
"""
        findings = detect_sensitive_areas(parse_diff(raw))
        self.assertValidFindings(findings)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["detection"], "heuristic")
        self.assertEqual(findings[0]["evidence"][0]["file"], "src/auth/login.py")
        self.assertIsNone(findings[0]["evidence"][0]["line"])


if __name__ == "__main__":
    unittest.main()
