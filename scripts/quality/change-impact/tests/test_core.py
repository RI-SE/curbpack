from __future__ import annotations

import json
import pathlib
import sys
import types
import unittest
from unittest import mock

SRC_DIR = pathlib.Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

FIXTURES_DIR = pathlib.Path(__file__).resolve().parent / "fixtures"


class TestPackageImportSafety(unittest.TestCase):
    def test_imports_work_without_detectors_package(self) -> None:
        import change_impact
        from change_impact.analyse import analyse
        from change_impact.diff_parser import parse_diff
        from change_impact.models import FileDiff, Line, SCHEMA_VERSION

        self.assertEqual(SCHEMA_VERSION, "0.1.0")
        self.assertTrue(callable(parse_diff))
        self.assertTrue(callable(analyse))
        self.assertIs(change_impact.parse_diff, parse_diff)
        self.assertIs(change_impact.FileDiff, FileDiff)
        self.assertIs(change_impact.Line, Line)


class TestDiffParser(unittest.TestCase):
    def setUp(self) -> None:
        from change_impact.diff_parser import parse_diff
        from change_impact.models import FileDiff, Line

        self.parse_diff = parse_diff
        self.FileDiff = FileDiff
        self.Line = Line

    def test_empty_and_whitespace_diffs(self) -> None:
        self.assertEqual(self.parse_diff(""), [])
        self.assertEqual(self.parse_diff("\n\n   \t\n"), [])

    def test_standard_git_modified_file_multiple_hunks(self) -> None:
        diff_text = (
            "diff --git a/app/main.py b/app/main.py\n"
            "index 1111111..2222222 100644\n"
            "--- a/app/main.py\n"
            "+++ b/app/main.py\n"
            "@@ -1,3 +1,4 @@\n"
            " import os\n"
            "-import sys\n"
            "+import pathlib\n"
            "+import json\n"
            " \n"
            "@@ -10 +11 @@ def run():\n"
            "-    return 0\n"
            "+    return 1\n"
        )
        files = self.parse_diff(diff_text)
        self.assertEqual(len(files), 1)
        f = files[0]
        self.assertEqual(f.old_path, "app/main.py")
        self.assertEqual(f.new_path, "app/main.py")
        self.assertFalse(f.binary)
        self.assertEqual(
            f.metadata,
            [
                "diff --git a/app/main.py b/app/main.py",
                "index 1111111..2222222 100644",
                "--- a/app/main.py",
                "+++ b/app/main.py",
            ],
        )
        self.assertEqual(
            f.lines,
            [
                self.Line(" ", "import os", 1, 1),
                self.Line("-", "import sys", 2, None),
                self.Line("+", "import pathlib", None, 2),
                self.Line("+", "import json", None, 3),
                self.Line(" ", "", 3, 4),
                self.Line("-", "    return 0", 10, None),
                self.Line("+", "    return 1", None, 11),
            ],
        )

    def test_added_and_deleted_files_with_dev_null(self) -> None:
        diff_text = (
            "diff --git a/new_mod.py b/new_mod.py\n"
            "new file mode 100644\n"
            "index 0000000..aaaaaaa\n"
            "--- /dev/null\n"
            "+++ b/new_mod.py\n"
            "@@ -0,0 +1,2 @@\n"
            "+x = 1\n"
            "+y = 2\n"
            "diff --git a/old_mod.py b/old_mod.py\n"
            "deleted file mode 100644\n"
            "index bbbbbbb..0000000\n"
            "--- a/old_mod.py\n"
            "+++ /dev/null\n"
            "@@ -1 +0,0 @@\n"
            "-legacy = True\n"
        )
        files = self.parse_diff(diff_text)
        self.assertEqual(len(files), 2)

        added, deleted = files
        self.assertIsNone(added.old_path)
        self.assertEqual(added.new_path, "new_mod.py")
        self.assertFalse(added.binary)
        self.assertEqual(
            added.lines,
            [
                self.Line("+", "x = 1", None, 1),
                self.Line("+", "y = 2", None, 2),
            ],
        )

        self.assertEqual(deleted.old_path, "old_mod.py")
        self.assertIsNone(deleted.new_path)
        self.assertFalse(deleted.binary)
        self.assertEqual(
            deleted.lines,
            [self.Line("-", "legacy = True", 1, None)],
        )

    def test_empty_new_and_deleted_files_and_mode_only_change(self) -> None:
        diff_text = (
            "diff --git a/empty_new.txt b/empty_new.txt\n"
            "new file mode 100644\n"
            "index 0000000..e69de29\n"
            "diff --git a/empty_old.txt b/empty_old.txt\n"
            "deleted file mode 100644\n"
            "index e69de29..0000000\n"
            "diff --git a/scripts/run.sh b/scripts/run.sh\n"
            "old mode 100644\n"
            "new mode 100755\n"
        )
        files = self.parse_diff(diff_text)
        self.assertEqual(len(files), 3)

        self.assertIsNone(files[0].old_path)
        self.assertEqual(files[0].new_path, "empty_new.txt")
        self.assertEqual(files[0].lines, [])
        self.assertFalse(files[0].binary)

        self.assertEqual(files[1].old_path, "empty_old.txt")
        self.assertIsNone(files[1].new_path)
        self.assertEqual(files[1].lines, [])
        self.assertFalse(files[1].binary)

        self.assertEqual(files[2].old_path, "scripts/run.sh")
        self.assertEqual(files[2].new_path, "scripts/run.sh")
        self.assertEqual(files[2].lines, [])
        self.assertIn("old mode 100644", files[2].metadata)
        self.assertIn("new mode 100755", files[2].metadata)

    def test_pure_rename_and_rename_with_edits_and_spaces(self) -> None:
        diff_text = (
            "diff --git a/old dir/my file.py b/new dir/my file.py\n"
            "similarity index 100%\n"
            "rename from old dir/my file.py\n"
            "rename to new dir/my file.py\n"
            "diff --git a/dir a/old b/name.py b/dir b/new name.py\n"
            "similarity index 80%\n"
            "rename from dir a/old b/name.py\n"
            "rename to dir b/new name.py\n"
            "index 1111111..2222222 100644\n"
            "--- a/dir a/old b/name.py\t\n"
            "+++ b/dir b/new name.py\t\n"
            "@@ -1,2 +1,2 @@\n"
            " keep\n"
            "-old\n"
            "+new\n"
        )
        files = self.parse_diff(diff_text)
        self.assertEqual(len(files), 2)

        pure, edited = files
        self.assertEqual(pure.old_path, "old dir/my file.py")
        self.assertEqual(pure.new_path, "new dir/my file.py")
        self.assertEqual(pure.lines, [])
        self.assertIn("rename from old dir/my file.py", pure.metadata)
        self.assertIn("rename to new dir/my file.py", pure.metadata)

        self.assertEqual(edited.old_path, "dir a/old b/name.py")
        self.assertEqual(edited.new_path, "dir b/new name.py")
        self.assertEqual(
            edited.lines,
            [
                self.Line(" ", "keep", 1, 1),
                self.Line("-", "old", 2, None),
                self.Line("+", "new", None, 2),
            ],
        )

    def test_copy_metadata(self) -> None:
        diff_text = (
            "diff --git a/base.cfg b/copy.cfg\n"
            "similarity index 100%\n"
            "copy from base.cfg\n"
            "copy to copy.cfg\n"
        )
        files = self.parse_diff(diff_text)
        self.assertEqual(len(files), 1)
        self.assertEqual(files[0].old_path, "base.cfg")
        self.assertEqual(files[0].new_path, "copy.cfg")
        self.assertIn("copy from base.cfg", files[0].metadata)

    def test_git_c_quoted_paths_utf8_and_escapes(self) -> None:
        diff_text = (
            'diff --git "a/H\\303\\244mta/\\"quoted\\" \\\\tab\\tfile.txt" '
            '"b/H\\303\\244mta/\\"quoted\\" \\\\tab\\tfile.txt"\n'
            "index 1111111..2222222 100644\n"
            '--- "a/H\\303\\244mta/\\"quoted\\" \\\\tab\\tfile.txt"\n'
            '+++ "b/H\\303\\244mta/\\"quoted\\" \\\\tab\\tfile.txt"\n'
            "@@ -1 +1 @@\n"
            "-before\n"
            "+after\n"
        )
        files = self.parse_diff(diff_text)
        self.assertEqual(len(files), 1)
        expected_path = 'Hämta/"quoted" \\tab\tfile.txt'
        self.assertEqual(files[0].old_path, expected_path)
        self.assertEqual(files[0].new_path, expected_path)

    def test_git_mixed_quoted_and_unquoted_rename(self) -> None:
        diff_text = (
            'diff --git a/plain name.txt "b/H\\303\\244mta.txt"\n'
            "similarity index 100%\n"
            "rename from plain name.txt\n"
            'rename to "H\\303\\244mta.txt"\n'
            'diff --git "a/H\\303\\244mta.txt" b/plain name.txt\n'
            "similarity index 100%\n"
            'rename from "H\\303\\244mta.txt"\n'
            "rename to plain name.txt\n"
        )
        files = self.parse_diff(diff_text)
        self.assertEqual(len(files), 2)
        self.assertEqual(files[0].old_path, "plain name.txt")
        self.assertEqual(files[0].new_path, "Hämta.txt")
        self.assertEqual(files[1].old_path, "Hämta.txt")
        self.assertEqual(files[1].new_path, "plain name.txt")

    def test_no_newline_at_end_of_file_markers(self) -> None:
        diff_text = (
            "diff --git a/no_nl.txt b/no_nl.txt\n"
            "index 1111111..2222222 100644\n"
            "--- a/no_nl.txt\n"
            "+++ b/no_nl.txt\n"
            "@@ -1,2 +1,2 @@\n"
            " first\n"
            "-old_last\n"
            "\\ No newline at end of file\n"
            "+new_last\n"
            "\\ No newline at end of file\n"
        )
        files = self.parse_diff(diff_text)
        self.assertEqual(len(files), 1)
        self.assertEqual(
            files[0].lines,
            [
                self.Line(" ", "first", 1, 1),
                self.Line("-", "old_last", 2, None),
                self.Line("+", "new_last", None, 2),
            ],
        )

    def test_hunk_lines_starting_with_header_like_tokens(self) -> None:
        diff_text = (
            "diff --git a/doc.md b/doc.md\n"
            "index 1111111..2222222 100644\n"
            "--- a/doc.md\n"
            "+++ b/doc.md\n"
            "@@ -1,3 +1,3 @@\n"
            "--- old rule\n"
            "+++ new rule\n"
            "-diff --git a/fake b/fake\n"
            "+diff --git a/other b/other\n"
            " end\n"
        )
        files = self.parse_diff(diff_text)
        self.assertEqual(len(files), 1)
        self.assertEqual(
            files[0].lines,
            [
                self.Line("-", "-- old rule", 1, None),
                self.Line("+", "++ new rule", None, 1),
                self.Line("-", "diff --git a/fake b/fake", 2, None),
                self.Line("+", "diff --git a/other b/other", None, 2),
                self.Line(" ", "end", 3, 3),
            ],
        )

    def test_crlf_line_endings(self) -> None:
        diff_text = (
            "diff --git a/win.txt b/win.txt\r\n"
            "index 1111111..2222222 100644\r\n"
            "--- a/win.txt\r\n"
            "+++ b/win.txt\r\n"
            "@@ -1 +1 @@\r\n"
            "-a\r\n"
            "+b\r\n"
        )
        files = self.parse_diff(diff_text)
        self.assertEqual(len(files), 1)
        self.assertEqual(
            files[0].lines,
            [
                self.Line("-", "a", 1, None),
                self.Line("+", "b", None, 1),
            ],
        )

    def test_plain_unified_diffs_and_timestamps(self) -> None:
        diff_text = (
            "--- dir/old file.py\t2026-01-01 00:00:00 +0000\n"
            "+++ dir/new file.py\t2026-01-01 00:00:01 +0000\n"
            "@@ -1,2 +1,2 @@\n"
            " a = 1\n"
            "-b = 2\n"
            "+b = 3\n"
            "--- /dev/null\t1970-01-01 00:00:00 +0000\n"
            "+++ added.py\t2026-01-01 00:00:02 +0000\n"
            "@@ -0,0 +1 @@\n"
            "+hello = True\n"
            "--- a/real_a_dir.py\n"
            "+++ a/real_a_dir.py\n"
            "@@ -1 +1 @@\n"
            "-x\n"
            "+y\n"
        )
        files = self.parse_diff(diff_text)
        self.assertEqual(len(files), 3)

        self.assertEqual(files[0].old_path, "dir/old file.py")
        self.assertEqual(files[0].new_path, "dir/new file.py")
        self.assertEqual(len(files[0].lines), 3)

        self.assertIsNone(files[1].old_path)
        self.assertEqual(files[1].new_path, "added.py")
        self.assertEqual(files[1].lines, [self.Line("+", "hello = True", None, 1)])

        # Both sides start with a/, so 'a/' is a real directory, not git a/b prefix.
        self.assertEqual(files[2].old_path, "a/real_a_dir.py")
        self.assertEqual(files[2].new_path, "a/real_a_dir.py")

    def test_binary_diffs_git_and_plain_and_git_binary_patch(self) -> None:
        diff_text = (
            "diff --git a/img.png b/img.png\n"
            "index 1111111..2222222 100644\n"
            "Binary files a/img.png and b/img.png differ\n"
            "diff --git a/added.bin b/added.bin\n"
            "new file mode 100644\n"
            "index 0000000..3333333\n"
            "Binary files /dev/null and b/added.bin differ\n"
            "diff --git a/removed.bin b/removed.bin\n"
            "deleted file mode 100644\n"
            "index 4444444..0000000\n"
            "Binary files a/removed.bin and /dev/null differ\n"
            "diff --git a/patch.bin b/patch.bin\n"
            "index 5555555..6666666 100644\n"
            "GIT binary patch\n"
            "literal 4\n"
            "LcmZQzU|<0R00001\n"
            "\n"
            "literal 0\n"
            "HcmV?d00001\n"
            "\n"
            "diff --git a/after.txt b/after.txt\n"
            "index 7777777..8888888 100644\n"
            "--- a/after.txt\n"
            "+++ b/after.txt\n"
            "@@ -1 +1 @@\n"
            "-old\n"
            "+new\n"
        )
        files = self.parse_diff(diff_text)
        self.assertEqual(len(files), 5)

        self.assertTrue(files[0].binary)
        self.assertEqual(files[0].old_path, "img.png")
        self.assertEqual(files[0].new_path, "img.png")
        self.assertEqual(files[0].lines, [])

        self.assertTrue(files[1].binary)
        self.assertIsNone(files[1].old_path)
        self.assertEqual(files[1].new_path, "added.bin")

        self.assertTrue(files[2].binary)
        self.assertEqual(files[2].old_path, "removed.bin")
        self.assertIsNone(files[2].new_path)

        self.assertTrue(files[3].binary)
        self.assertEqual(files[3].old_path, "patch.bin")
        self.assertEqual(files[3].new_path, "patch.bin")
        self.assertIn("GIT binary patch", files[3].metadata)

        self.assertFalse(files[4].binary)
        self.assertEqual(files[4].new_path, "after.txt")
        self.assertEqual(len(files[4].lines), 2)

    def test_standalone_plain_binary_line(self) -> None:
        files = self.parse_diff("Binary files a/my img.png and b/my img.png differ\n")
        self.assertEqual(len(files), 1)
        self.assertTrue(files[0].binary)
        self.assertEqual(files[0].old_path, "my img.png")
        self.assertEqual(files[0].new_path, "my img.png")

    def test_malformed_diffs_raise_value_error(self) -> None:
        malformed_cases = [
            "just some random text\n",
            "diff --git a/only_one_path\nindex 111..222\n",
            "diff --git a/bare.py b/bare.py\n",
            "diff --git a/x.py b/x.py\nunknown garbage header\n",
            "--- a/only_minus.py\n",
            "+++ b/only_plus.py\n",
            "--- a/no_hunks.py\n+++ b/no_hunks.py\n",
            "@@ -1,1 +1,1 @@\n-orphan\n+hunk\n",
            "--- a/x.py\n+++ b/x.py\n@@ invalid @@\n-a\n+b\n",
            "--- a/x.py\n+++ b/x.py\n@@ -0,1 +1,1 @@\n-a\n+b\n",
            "--- a/x.py\n+++ b/x.py\n@@ -0,0 +0,0 @@\n",
            # Hunk too few lines (EOF)
            "--- a/x.py\n+++ b/x.py\n@@ -1,2 +1,2 @@\n a\n-b\n",
            # Hunk too many lines
            "--- a/x.py\n+++ b/x.py\n@@ -1,1 +1,1 @@\n-a\n+b\n+extra\n",
            # Hunk side overflow (new_count exhausted)
            "--- a/x.py\n+++ b/x.py\n@@ -1,2 +1,1 @@\n a\n+extra_new\n-old\n",
            # Invalid line prefix inside hunk
            "--- a/x.py\n+++ b/x.py\n@@ -1,1 +1,1 @@\n?bad\n",
            # Blank line inside hunk
            "--- a/x.py\n+++ b/x.py\n@@ -1,2 +1,2 @@\n\n-a\n+b\n",
            # Stray no-newline marker at start of hunk
            "--- a/x.py\n+++ b/x.py\n@@ -1,1 +1,1 @@\n\\ No newline at end of file\n-a\n+b\n",
            # Doubled no-newline marker
            (
                "--- a/x.py\n+++ b/x.py\n@@ -1,1 +1,1 @@\n"
                "-a\n\\ No newline at end of file\n\\ No newline at end of file\n+b\n"
            ),
            # Bad git quoting
            'diff --git "a/unterminated b/x.py\nindex 111..222\n',
            'diff --git "a/bad\\xescape" "b/bad\\xescape"\nindex 111..222\n',
            'diff --git "a/bad\\999octal" "b/bad\\999octal"\nindex 111..222\n',
            # Both /dev/null
            "--- /dev/null\n+++ /dev/null\n@@ -1 +1 @@\n-a\n+b\n",
            "Binary files /dev/null and /dev/null differ\n",
            # Empty rename path
            "diff --git a/x.py b/y.py\nrename from \nrename to y.py\n",
            # Truncated / garbage GIT binary patch
            "diff --git a/p.bin b/p.bin\nGIT binary patch\n",
            "diff --git a/p.bin b/p.bin\nGIT binary patch\nnot valid payload\n",
        ]
        for idx, bad in enumerate(malformed_cases):
            with self.subTest(case=idx, sample=bad[:50]):
                with self.assertRaises(ValueError):
                    self.parse_diff(bad)


class TestAnalyse(unittest.TestCase):
    def setUp(self) -> None:
        from change_impact.analyse import analyse

        self.analyse = analyse

    def test_golden_report_schema_0_1_0(self) -> None:
        diff_text = (FIXTURES_DIR / "golden_sample.diff").read_text(encoding="utf-8")
        expected = json.loads(
            (FIXTURES_DIR / "golden_report.json").read_text(encoding="utf-8")
        )

        def stub_dependency_detector(diff, sensitive_paths=None):
            findings = []
            for file_diff in diff:
                if file_diff.new_path == "pyproject.toml":
                    for line in file_diff.lines:
                        if line.kind == "+" and "requests" in line.text:
                            findings.append(
                                {
                                    "id": "dependency-added",
                                    "category": "supply-chain",
                                    "severity": "high",
                                    "detection": "deterministic",
                                    "title": "Runtime dependency added",
                                    "evidence": [
                                        {
                                            "file": "pyproject.toml",
                                            "line": line.new_lineno,
                                            "change": f"+{line.text}",
                                            "detail": "Dependency 'requests' was added",
                                        }
                                    ],
                                    "possible_impacts": [
                                        "third-party executable code",
                                        "additional transitive dependencies",
                                    ],
                                    "suggested_checks": [
                                        "dependency-vulnerability-scan",
                                        "licence-check",
                                        "provenance-check",
                                    ],
                                }
                            )
            return findings

        source = {
            "type": "git",
            "repository": None,
            "from": "abc123",
            "to": "def456",
            "dirty": False,
            "commit": None,
        }
        with mock.patch("change_impact.analyse.DETECTORS", (stub_dependency_detector,)):
            report = self.analyse(diff_text, source=source)

        self.assertEqual(report, expected)
        # Ensure strict JSON serialisability and no numeric confidence field.
        roundtrip = json.loads(json.dumps(report))
        self.assertEqual(roundtrip, expected)
        for finding in report["findings"]:
            self.assertNotIn("confidence", finding)

    def test_empty_diff_report_and_default_source(self) -> None:
        with mock.patch("change_impact.analyse.DETECTORS", ()):
            report = self.analyse("")

        self.assertEqual(report["schema_version"], "0.1.0")
        self.assertEqual(
            report["source"],
            {
                "type": "diff",
                "repository": None,
                "from": None,
                "to": None,
                "dirty": False,
                "commit": None,
            },
        )
        self.assertEqual(
            report["summary"],
            {"files_changed": 0, "findings": 0, "highest_severity": None},
        )
        self.assertEqual(report["findings"], [])
        self.assertEqual(report["errors"], [])
        self.assertIn(
            "Static observations do not establish runtime behaviour",
            report["limitations"],
        )
        self.assertIn("No package metadata was retrieved", report["limitations"])
        self.assertNotIn("No semantic code analysis was performed", report["limitations"])

    def test_source_merge_preserves_extra_fields_without_mutation(self) -> None:
        caller_source = {
            "type": "git",
            "dirty": True,
            "untracked_files": ["untracked.py"],
        }
        with mock.patch("change_impact.analyse.DETECTORS", ()):
            report = self.analyse("", source=caller_source)

        self.assertEqual(caller_source, {"type": "git", "dirty": True, "untracked_files": ["untracked.py"]})
        self.assertEqual(report["source"]["type"], "git")
        self.assertTrue(report["source"]["dirty"])
        self.assertIsNone(report["source"]["repository"])
        self.assertEqual(report["source"]["untracked_files"], ["untracked.py"])

    def test_detector_error_isolation_and_severity_ranking(self) -> None:
        diff_text = (
            "diff --git a/a.py b/a.py\n"
            "index 1111111..2222222 100644\n"
            "--- a/a.py\n"
            "+++ b/a.py\n"
            "@@ -1 +1 @@\n"
            "-x = 1\n"
            "+x = 2\n"
        )

        def det_low(diff, sensitive_paths=None):
            return [
                {
                    "id": "low-hit",
                    "category": "testing",
                    "severity": "low",
                    "detection": "deterministic",
                    "title": "Low finding",
                    "evidence": [],
                    "possible_impacts": [],
                    "suggested_checks": [],
                }
            ]

        def det_broken(diff, sensitive_paths=None):
            raise RuntimeError("detector crashed")

        def det_bad_return(diff, sensitive_paths=None):
            return "not-a-list"  # type: ignore[return-value]

        def det_medium(diff, sensitive_paths=None):
            return [
                {
                    "id": "med-hit",
                    "category": "delivery",
                    "severity": "medium",
                    "detection": "deterministic",
                    "title": "Medium finding",
                    "evidence": [],
                    "possible_impacts": [],
                    "suggested_checks": [],
                }
            ]

        with mock.patch(
            "change_impact.analyse.DETECTORS",
            (det_low, det_broken, det_bad_return, det_medium),
        ):
            report = self.analyse(diff_text)

        self.assertEqual(report["summary"]["files_changed"], 1)
        self.assertEqual(report["summary"]["findings"], 2)
        self.assertEqual(report["summary"]["highest_severity"], "medium")
        self.assertEqual([f["id"] for f in report["findings"]], ["low-hit", "med-hit"])
        self.assertEqual(len(report["errors"]), 2)
        self.assertEqual(report["errors"][0]["detector"], "det_broken")
        self.assertIn("RuntimeError: detector crashed", report["errors"][0]["error"])
        self.assertEqual(report["errors"][1]["detector"], "det_bad_return")
        self.assertTrue(
            any("det_broken" in item for item in report["limitations"])
        )

    def test_sensitive_paths_passed_to_detectors(self) -> None:
        diff_text = (
            "diff --git a/auth/login.py b/auth/login.py\n"
            "index 1111111..2222222 100644\n"
            "--- a/auth/login.py\n"
            "+++ b/auth/login.py\n"
            "@@ -1 +1 @@\n"
            "-pass\n"
            "+return True\n"
        )
        seen: list[object] = []

        def det_one(diff, sensitive_paths=None):
            seen.append(list(sensitive_paths) if sensitive_paths is not None else None)
            return []

        def det_two(diff, sensitive_paths=None):
            seen.append(list(sensitive_paths) if sensitive_paths is not None else None)
            return []

        with mock.patch("change_impact.analyse.DETECTORS", (det_one, det_two)):
            # Generator must remain consumable by every detector.
            self.analyse(diff_text, sensitive_paths=(p for p in ("auth/", "crypto/")))

        self.assertEqual(seen, [["auth/", "crypto/"], ["auth/", "crypto/"]])

    def test_loads_detectors_from_detectors_submodule(self) -> None:
        fake_mod = types.ModuleType("change_impact.detectors")

        def fake_detector(diff, sensitive_paths=None):
            return [
                {
                    "id": "from-submodule",
                    "category": "testing",
                    "severity": "info",
                    "detection": "deterministic",
                    "title": "From submodule",
                    "evidence": [],
                    "possible_impacts": [],
                    "suggested_checks": [],
                }
            ]

        fake_mod.DETECTORS = (fake_detector,)  # type: ignore[attr-defined]
        with mock.patch("change_impact.analyse.DETECTORS", None):
            with mock.patch.dict(sys.modules, {"change_impact.detectors": fake_mod}):
                report = self.analyse("")

        self.assertEqual(report["summary"]["findings"], 1)
        self.assertEqual(report["summary"]["highest_severity"], "info")
        self.assertEqual(report["findings"][0]["id"], "from-submodule")

    def test_malformed_diff_propagates_value_error(self) -> None:
        with mock.patch("change_impact.analyse.DETECTORS", ()):
            with self.assertRaises(ValueError):
                self.analyse("not a valid diff\n")

    def test_bare_string_sensitive_paths_rejected(self) -> None:
        with mock.patch("change_impact.analyse.DETECTORS", ()):
            with self.assertRaises(TypeError):
                self.analyse("", sensitive_paths="auth/")  # type: ignore[arg-type]

    def test_non_callable_source_loader_rejected(self) -> None:
        with mock.patch("change_impact.analyse.DETECTORS", ()):
            with self.assertRaises(TypeError):
                self.analyse("", source_loader="not-callable")  # type: ignore[arg-type]

    def test_file_diff_extended_fields_defaults_and_isolation(self) -> None:
        from change_impact.models import FileDiff

        first = FileDiff("a.py", "a.py")
        second = FileDiff("b.py", "b.py")
        self.assertIsNone(first.old_source)
        self.assertIsNone(first.new_source)
        self.assertEqual(first.limitations, [])
        first.limitations.append("only-first")
        self.assertEqual(second.limitations, [])

    def test_source_loader_populates_only_nonbinary_python_sides(self) -> None:
        diff_text = (
            "diff --git a/mod.py b/mod.py\n"
            "index 1111111..2222222 100644\n"
            "--- a/mod.py\n"
            "+++ b/mod.py\n"
            "@@ -1 +1 @@\n"
            "-x = 1\n"
            "+x = 2\n"
            "diff --git a/added.py b/added.py\n"
            "new file mode 100644\n"
            "index 0000000..1111111\n"
            "--- /dev/null\n"
            "+++ b/added.py\n"
            "@@ -0,0 +1 @@\n"
            "+y = 1\n"
            "diff --git a/deleted.py b/deleted.py\n"
            "deleted file mode 100644\n"
            "index 1111111..0000000\n"
            "--- a/deleted.py\n"
            "+++ /dev/null\n"
            "@@ -1 +0,0 @@\n"
            "-z = 1\n"
            "diff --git a/old_name.py b/new_name.py\n"
            "similarity index 80%\n"
            "rename from old_name.py\n"
            "rename to new_name.py\n"
            "--- a/old_name.py\n"
            "+++ b/new_name.py\n"
            "@@ -1 +1 @@\n"
            "-a = 1\n"
            "+a = 2\n"
            "diff --git a/legacy.py b/notes.txt\n"
            "similarity index 100%\n"
            "rename from legacy.py\n"
            "rename to notes.txt\n"
            "diff --git a/draft.txt b/final.py\n"
            "similarity index 100%\n"
            "rename from draft.txt\n"
            "rename to final.py\n"
            "diff --git a/README.md b/README.md\n"
            "--- a/README.md\n"
            "+++ b/README.md\n"
            "@@ -1 +1 @@\n"
            "-hi\n"
            "+hello\n"
            "diff --git a/bin.py b/bin.py\n"
            "Binary files a/bin.py and b/bin.py differ\n"
        )
        calls: list[tuple[str, str]] = []
        observed: list[tuple[str | None, str | None, str | None, str | None]] = []

        def loader(side: str, path: str) -> str | None:
            calls.append((side, path))
            return f"{side}:{path}"

        def inspector(diff, sensitive_paths=None):
            for fd in diff:
                observed.append((fd.old_path, fd.new_path, fd.old_source, fd.new_source))
            return []

        with mock.patch("change_impact.analyse.DETECTORS", (inspector,)):
            report = self.analyse(diff_text, source_loader=loader)

        self.assertEqual(
            calls,
            [
                ("old", "mod.py"),
                ("new", "mod.py"),
                ("new", "added.py"),
                ("old", "deleted.py"),
                ("old", "old_name.py"),
                ("new", "new_name.py"),
                ("old", "legacy.py"),
                ("new", "final.py"),
            ],
        )
        self.assertEqual(
            observed,
            [
                ("mod.py", "mod.py", "old:mod.py", "new:mod.py"),
                (None, "added.py", None, "new:added.py"),
                ("deleted.py", None, "old:deleted.py", None),
                ("old_name.py", "new_name.py", "old:old_name.py", "new:new_name.py"),
                ("legacy.py", "notes.txt", "old:legacy.py", None),
                ("draft.txt", "final.py", None, "new:final.py"),
                ("README.md", "README.md", None, None),
                ("bin.py", "bin.py", None, None),
            ],
        )
        self.assertIn(
            "Static observations do not establish runtime behaviour",
            report["limitations"],
        )
        self.assertNotIn("No semantic code analysis was performed", report["limitations"])
        self.assertIn("No package metadata was retrieved", report["limitations"])
        self.assertIn(
            "Binary file content was not inspected: bin.py", report["limitations"]
        )

    def test_per_file_limitations_aggregated_after_detectors_and_deduplicated(self) -> None:
        diff_text = (
            "diff --git a/a.py b/a.py\n"
            "--- a/a.py\n"
            "+++ b/a.py\n"
            "@@ -1 +1 @@\n"
            "-x = 1\n"
            "+x = 2\n"
            "diff --git a/b.py b/b.py\n"
            "--- a/b.py\n"
            "+++ b/b.py\n"
            "@@ -1 +1 @@\n"
            "-y = 1\n"
            "+y = 2\n"
        )

        def det_adds_limits(diff, sensitive_paths=None):
            diff[0].limitations.append("AST fallback for a.py")
            diff[0].limitations.append("shared limitation")
            diff[1].limitations.append("shared limitation")
            diff[1].limitations.append("AST fallback for b.py")
            return []

        with mock.patch("change_impact.analyse.DETECTORS", (det_adds_limits,)):
            report = self.analyse(diff_text)

        self.assertIn(
            "Static observations do not establish runtime behaviour",
            report["limitations"],
        )
        self.assertIn("AST fallback for a.py", report["limitations"])
        self.assertIn("AST fallback for b.py", report["limitations"])
        self.assertEqual(report["limitations"].count("shared limitation"), 1)

    def test_source_loader_exception_isolated_and_recorded_as_limitation(self) -> None:
        diff_text = (
            "diff --git a/a.py b/a.py\n"
            "--- a/a.py\n"
            "+++ b/a.py\n"
            "@@ -1 +1 @@\n"
            "-x = 1\n"
            "+x = 2\n"
        )
        seen: list[tuple[str | None, str | None]] = []

        def partial_loader(side: str, path: str) -> str | None:
            if side == "old":
                raise OSError("blob unreadable")
            return "x = 2\n"

        def inspector(diff, sensitive_paths=None):
            seen.append((diff[0].old_source, diff[0].new_source))
            return []

        with mock.patch("change_impact.analyse.DETECTORS", (inspector,)):
            report = self.analyse(diff_text, source_loader=partial_loader)

        self.assertEqual(report["errors"], [])
        self.assertEqual(seen, [(None, "x = 2\n")])
        self.assertTrue(
            any(
                "Could not load old source for a.py" in item
                and "blob unreadable" in item
                for item in report["limitations"]
            ),
            report["limitations"],
        )

    def test_base_limitations_unconditional_even_when_detector_fails(self) -> None:
        from change_impact.models import BASE_LIMITATIONS

        diff_text = (
            "diff --git a/a.py b/a.py\n"
            "--- a/a.py\n"
            "+++ b/a.py\n"
            "@@ -1 +1 @@\n"
            "-x = 1\n"
            "+x = 2\n"
        )

        def failing_detector(diff, sensitive_paths=None):
            raise RuntimeError("boom")

        with mock.patch(
            "change_impact.analyse.DETECTORS",
            (failing_detector,),
        ):
            report = self.analyse(
                diff_text,
                source_loader=lambda side, path: f"# {side}\n",
            )

        self.assertEqual(len(report["errors"]), 1)
        for item in BASE_LIMITATIONS:
            self.assertIn(item, report["limitations"])


if __name__ == "__main__":
    unittest.main()
