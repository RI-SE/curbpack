"""Acceptance and unit tests for the change-impact CLI and Git acquisition."""

from __future__ import annotations

import io
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import textwrap
import unittest
from unittest import mock

TOOL_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = TOOL_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from change_impact import cli, git_source  # noqa: E402


def _git(repo: Path, *args: str, env: dict[str, str] | None = None) -> str:
    run_env = os.environ.copy()
    run_env.setdefault("GIT_AUTHOR_NAME", "Test User")
    run_env.setdefault("GIT_AUTHOR_EMAIL", "test@example.com")
    run_env.setdefault("GIT_COMMITTER_NAME", "Test User")
    run_env.setdefault("GIT_COMMITTER_EMAIL", "test@example.com")
    if env:
        run_env.update(env)
    proc = subprocess.run(
        ["git", *args],
        cwd=str(repo),
        env=run_env,
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout.strip()


def _init_repo(repo: Path) -> None:
    repo.mkdir(parents=True, exist_ok=True)
    _git(repo, "init", "-b", "main")
    _git(repo, "config", "user.name", "Test User")
    _git(repo, "config", "user.email", "test@example.com")
    _git(repo, "config", "commit.gpgsign", "false")


def _commit_file(
    repo: Path,
    relpath: str,
    content: str,
    message: str,
    timestamp: str,
) -> str:
    target = repo / relpath
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    _git(repo, "add", relpath)
    _git(
        repo,
        "commit",
        "-m",
        message,
        env={
            "GIT_AUTHOR_DATE": timestamp,
            "GIT_COMMITTER_DATE": timestamp,
        },
    )
    return _git(repo, "rev-parse", "HEAD")


class _CliSubprocessMixin:
    """Helpers for invoking ``python3 -m change_impact`` in a subprocess."""

    def assertCleanCliError(
        self, proc: subprocess.CompletedProcess[str], context: str = ""
    ) -> None:
        self.assertNotEqual(proc.returncode, 0, f"expected non-zero exit ({context})")
        self.assertEqual(proc.stdout, "", f"stdout must be empty on error ({context})")
        self.assertTrue(proc.stderr.strip(), f"stderr must explain error ({context})")
        self.assertNotIn("Traceback", proc.stderr, f"unexpected traceback ({context})")
        self.assertNotIn(
            "ModuleNotFoundError", proc.stderr, f"unexpected import error ({context})"
        )

    def run_cli_subprocess(
        self,
        args: list[str],
        *,
        cwd: Path,
        stdin_text: str | None = None,
        extra_env: dict[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        pythonpath_entries = [str(SRC_DIR)]
        if env.get("PYTHONPATH"):
            pythonpath_entries.append(env["PYTHONPATH"])
        env["PYTHONPATH"] = os.pathsep.join(pythonpath_entries)
        if extra_env:
            env.update(extra_env)
        return subprocess.run(
            [sys.executable, "-m", "change_impact", *args],
            cwd=str(cwd),
            input=stdin_text,
            capture_output=True,
            text=True,
            env=env,
        )


class TestPyprojectMetadata(unittest.TestCase):
    """Verify packaging configuration supports Python 3.9 and setuptools script."""

    def test_pyproject_toml_fields(self) -> None:
        pyproject = TOOL_ROOT / "pyproject.toml"
        self.assertTrue(pyproject.is_file(), "pyproject.toml must exist")
        text = pyproject.read_text(encoding="utf-8")
        self.assertIn("setuptools.build_meta", text)
        self.assertIn('name = "change-impact"', text)
        self.assertIn('requires-python = ">=3.9"', text)
        self.assertIn("dependencies = []", text)
        self.assertIn('change-impact = "change_impact.cli:main"', text)
        self.assertIn('"src"', text)


class TestNonGitModes(_CliSubprocessMixin, unittest.TestCase):
    """Test --diff and --stdin outside any Git repository."""

    def setUp(self) -> None:
        super().setUp()
        self.tmpdir = Path(tempfile.mkdtemp(prefix="change_impact_nogit_"))
        self.addCleanup(shutil.rmtree, self.tmpdir, ignore_errors=True)
        self.valid_diff = textwrap.dedent(
            """\
            diff --git a/app.py b/app.py
            index 1111111..2222222 100644
            --- a/app.py
            +++ b/app.py
            @@ -1 +1,2 @@
             print("hello")
            +print("world")
            """
        )

    def test_diff_file_outside_git_repo(self) -> None:
        diff_file = self.tmpdir / "sample.diff"
        diff_file.write_text(self.valid_diff, encoding="utf-8")

        proc = self.run_cli_subprocess(["--diff", str(diff_file)], cwd=self.tmpdir)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stderr, "")
        self.assertEqual(len(proc.stdout.strip().splitlines()), 1)
        data = json.loads(proc.stdout)
        self.assertEqual(data["schema_version"], "0.1.0")
        self.assertEqual(data["source"]["type"], "diff-file")
        self.assertIsNone(data["source"]["repository"])
        self.assertFalse(data["source"]["dirty"])
        self.assertEqual(data["summary"]["files_changed"], 1)

    def test_stdin_outside_git_repo_and_pretty_output(self) -> None:
        proc = self.run_cli_subprocess(
            ["--stdin", "--pretty"], cwd=self.tmpdir, stdin_text=self.valid_diff
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stderr, "")
        self.assertGreater(len(proc.stdout.splitlines()), 3)
        data = json.loads(proc.stdout)
        self.assertEqual(data["schema_version"], "0.1.0")
        self.assertEqual(data["source"]["type"], "stdin")
        self.assertIsNone(data["source"]["repository"])
        self.assertEqual(data["summary"]["files_changed"], 1)

    def test_stdin_empty_diff_succeeds(self) -> None:
        proc = self.run_cli_subprocess(
            ["--stdin"], cwd=self.tmpdir, stdin_text=""
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["summary"]["files_changed"], 0)

    def test_malformed_diff_file_and_stdin_return_nonzero(self) -> None:
        bad_file = self.tmpdir / "bad.diff"
        bad_file.write_text("this is not a unified diff\n", encoding="utf-8")

        for args, stdin_text in (
            (["--diff", str(bad_file)], None),
            (["--stdin"], "not a diff at all\n"),
        ):
            proc = self.run_cli_subprocess(
                args, cwd=self.tmpdir, stdin_text=stdin_text
            )
            self.assertCleanCliError(proc, str(args))

    def test_missing_diff_file_returns_nonzero(self) -> None:
        proc = self.run_cli_subprocess(
            ["--diff", str(self.tmpdir / "does-not-exist.diff")],
            cwd=self.tmpdir,
        )
        self.assertCleanCliError(proc, "missing --diff")

    def test_output_file_option_writes_file_and_keeps_stdout_empty(self) -> None:
        out_path = self.tmpdir / "report.json"
        proc = self.run_cli_subprocess(
            ["--stdin", "--pretty", "--output", str(out_path)],
            cwd=self.tmpdir,
            stdin_text=self.valid_diff,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout, "")
        self.assertEqual(proc.stderr, "")
        data = json.loads(out_path.read_text(encoding="utf-8"))
        self.assertEqual(data["schema_version"], "0.1.0")
        self.assertEqual(data["source"]["type"], "stdin")

    def test_output_file_named_history_not_confused_with_subcommand(self) -> None:
        proc = self.run_cli_subprocess(
            ["--output", "history", "--stdin"],
            cwd=self.tmpdir,
            stdin_text=self.valid_diff,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout, "")
        out_file = self.tmpdir / "history"
        self.assertTrue(out_file.is_file())
        data = json.loads(out_file.read_text(encoding="utf-8"))
        self.assertEqual(data["source"]["type"], "stdin")

    def test_unwritable_output_path_fails_cleanly(self) -> None:
        bad_out = self.tmpdir / "no-such-dir" / "report.json"
        proc = self.run_cli_subprocess(
            ["--stdin", "--output", str(bad_out)],
            cwd=self.tmpdir,
            stdin_text=self.valid_diff,
        )
        self.assertCleanCliError(proc, "unwritable --output")

    def test_git_modes_outside_git_repo_fail_cleanly(self) -> None:
        for args in ([], ["HEAD"], ["HEAD~1", "HEAD"], ["history", "--all"]):
            proc = self.run_cli_subprocess(args, cwd=self.tmpdir)
            self.assertCleanCliError(proc, f"outside git repo {args}")
            self.assertIn("git", proc.stderr.lower())

    def test_conflicting_and_invalid_cli_arguments(self) -> None:
        diff_file = self.tmpdir / "sample.diff"
        diff_file.write_text(self.valid_diff, encoding="utf-8")
        bad_invocations = [
            ["--diff", str(diff_file), "--stdin"],
            ["--diff", str(diff_file), "HEAD"],
            ["--stdin", "HEAD"],
            ["a", "b", "c"],
            ["history"],
            ["history", "--all", "HEAD"],
            ["history", "a", "b"],
            ["--sensitive-path", "", "--stdin"],
        ]
        for args in bad_invocations:
            proc = self.run_cli_subprocess(args, cwd=self.tmpdir, stdin_text="")
            self.assertCleanCliError(proc, f"invalid args {args}")

    def test_sensitive_path_end_to_end_via_subprocess(self) -> None:
        custom_diff = textwrap.dedent(
            """\
            diff --git a/custom_zone/guard.py b/custom_zone/guard.py
            index 1111111..2222222 100644
            --- a/custom_zone/guard.py
            +++ b/custom_zone/guard.py
            @@ -1 +1,2 @@
             ALLOW = False
            +ALLOW = True
            """
        )
        proc = self.run_cli_subprocess(
            [
                "--stdin",
                "--sensitive-path",
                "other/*",
                "--sensitive-path",
                "custom_zone/*",
            ],
            cwd=self.tmpdir,
            stdin_text=custom_diff,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertGreaterEqual(data["summary"]["findings"], 1)
        self.assertTrue(
            any(
                f.get("category") == "security-sensitive-code"
                for f in data["findings"]
            ),
            f"expected sensitive-area finding, got {data['findings']}",
        )


class TestGitModesAndReadOnlyGuarantees(_CliSubprocessMixin, unittest.TestCase):
    """Test real temp Git repo: working tree, refs, subdirs, history, hardening."""

    def setUp(self) -> None:
        super().setUp()
        self.root = Path(tempfile.mkdtemp(prefix="change_impact_git_"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.repo = self.root / "sample-repo"
        _init_repo(self.repo)

        # Build a non-trivial history:
        # C1 (root) -> C2 (main) -------------> M (merge) -> C4 (main)
        #           \-> C3 (feature) ---------/
        #           \-> C5 (unmerged-side)
        (self.repo / ".gitignore").write_text("*.ignored\n", encoding="utf-8")
        self.c1 = _commit_file(
            self.repo,
            "README.md",
            "initial\n",
            "root commit",
            "2025-01-01T00:00:00+00:00",
        )
        _git(self.repo, "add", ".gitignore")
        _git(
            self.repo,
            "commit",
            "--amend",
            "--no-edit",
            env={
                "GIT_AUTHOR_DATE": "2025-01-01T00:00:00+00:00",
                "GIT_COMMITTER_DATE": "2025-01-01T00:00:00+00:00",
            },
        )
        self.c1 = _git(self.repo, "rev-parse", "HEAD")

        self.c2 = _commit_file(
            self.repo,
            "pkg/core.py",
            "def f():\n    return 1\n",
            "add core",
            "2025-01-02T00:00:00+00:00",
        )

        # Side branch from C1 (will be merged)
        _git(self.repo, "checkout", "-b", "feature", self.c1)
        self.c3 = _commit_file(
            self.repo,
            "pkg/feature.py",
            "def feat():\n    return True\n",
            "add feature",
            "2025-01-03T00:00:00+00:00",
        )

        # Unmerged branch from C1 (to test --all)
        _git(self.repo, "checkout", "-b", "side", self.c1)
        self.c5 = _commit_file(
            self.repo,
            "side.txt",
            "side work\n",
            "add side",
            "2025-01-04T00:00:00+00:00",
        )

        # Back to main, merge feature, then add C4
        _git(self.repo, "checkout", "main")
        _git(
            self.repo,
            "merge",
            "--no-ff",
            "feature",
            "-m",
            "merge feature",
            env={
                "GIT_AUTHOR_DATE": "2025-01-05T00:00:00+00:00",
                "GIT_COMMITTER_DATE": "2025-01-05T00:00:00+00:00",
            },
        )
        self.merge_sha = _git(self.repo, "rev-parse", "HEAD")

        self.c4 = _commit_file(
            self.repo,
            "pkg/sub/deep.py",
            "VALUE = 42\n",
            "add nested file",
            "2025-01-06T00:00:00+00:00",
        )

    def test_clean_working_tree(self) -> None:
        proc = self.run_cli_subprocess([], cwd=self.repo)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stderr, "")
        data = json.loads(proc.stdout)
        self.assertEqual(data["source"]["type"], "git")
        self.assertEqual(data["source"]["repository"], "sample-repo")
        self.assertEqual(data["source"]["from"], self.c4)
        self.assertEqual(data["source"]["to"], "working-tree")
        self.assertFalse(data["source"]["dirty"])
        self.assertIsNone(data["source"]["commit"])
        self.assertEqual(data["source"]["excluded_untracked"], [])
        self.assertEqual(data["summary"]["files_changed"], 0)

    def test_working_tree_includes_staged_and_unstaged_and_lists_excluded_untracked(
        self,
    ) -> None:
        # Staged modification + staged new file + staged deletion
        (self.repo / "pkg/core.py").write_text(
            "def f():\n    return 2\n", encoding="utf-8"
        )
        (self.repo / "staged_new.py").write_text("X = 1\n", encoding="utf-8")
        _git(self.repo, "add", "pkg/core.py", "staged_new.py")
        _git(self.repo, "rm", "pkg/feature.py")

        # Unstaged modification + unstaged deletion
        (self.repo / "README.md").write_text("updated\n", encoding="utf-8")
        (self.repo / "pkg/sub/deep.py").unlink()

        # Untracked files (root, nested, and filename with spaces) + ignored file
        (self.repo / "untracked root.txt").write_text("u1\n", encoding="utf-8")
        (self.repo / "pkg/sub/untracked_nested.txt").write_text(
            "u2\n", encoding="utf-8"
        )
        (self.repo / "temp.ignored").write_text("ignored\n", encoding="utf-8")

        captured: list[tuple[str, dict | None, list[str] | None]] = []

        def fake_analyse(text, source=None, sensitive_paths=None, source_loader=None):
            captured.append((text, source, sensitive_paths))
            return {
                "schema_version": "0.1.0",
                "source": dict(source) if source else {},
                "summary": {
                    "files_changed": 5,
                    "findings": 0,
                    "highest_severity": None,
                },
                "findings": [],
                "limitations": [],
                "errors": [],
            }

        stdout = io.StringIO()
        stderr = io.StringIO()
        with mock.patch.object(cli, "analyse", side_effect=fake_analyse):
            rc = cli.main([], cwd=self.repo, stdout=stdout, stderr=stderr)

        self.assertEqual(rc, 0, stderr.getvalue())
        self.assertEqual(stderr.getvalue(), "")
        self.assertEqual(len(captured), 1)
        diff_text, src, sens = captured[0]
        self.assertIn("a/pkg/core.py", diff_text)
        self.assertIn("b/staged_new.py", diff_text)
        self.assertIn("a/pkg/feature.py", diff_text)
        self.assertIn("a/README.md", diff_text)
        self.assertIn("a/pkg/sub/deep.py", diff_text)
        self.assertNotIn("untracked root.txt", diff_text)
        self.assertIsNone(sens)
        self.assertIsNotNone(src)

        data = json.loads(stdout.getvalue())
        self.assertTrue(data["source"]["dirty"])
        self.assertEqual(
            data["source"]["excluded_untracked"],
            ["pkg/sub/untracked_nested.txt", "untracked root.txt"],
        )
        self.assertTrue(
            any("untracked" in item.lower() for item in data["limitations"]),
            f"Expected untracked limitation, got: {data['limitations']}",
        )

    def test_one_rev_and_two_revs_modes(self) -> None:
        # Unstaged edit to README.md
        (self.repo / "README.md").write_text("working tree edit\n", encoding="utf-8")
        (self.repo / "extra_untracked.txt").write_text("x\n", encoding="utf-8")

        # One revision: C1 -> working tree
        proc1 = self.run_cli_subprocess([self.c1], cwd=self.repo)
        self.assertEqual(proc1.returncode, 0, proc1.stderr)
        data1 = json.loads(proc1.stdout)
        self.assertEqual(data1["source"]["from"], self.c1)
        self.assertEqual(data1["source"]["to"], "working-tree")
        self.assertTrue(data1["source"]["dirty"])
        self.assertEqual(
            data1["source"]["excluded_untracked"], ["extra_untracked.txt"]
        )
        self.assertGreaterEqual(data1["summary"]["files_changed"], 3)

        # Two revisions: C1 -> C2 (must ignore dirty working tree)
        proc2 = self.run_cli_subprocess([self.c1, self.c2], cwd=self.repo)
        self.assertEqual(proc2.returncode, 0, proc2.stderr)
        data2 = json.loads(proc2.stdout)
        self.assertEqual(data2["source"]["from"], self.c1)
        self.assertEqual(data2["source"]["to"], self.c2)
        self.assertFalse(data2["source"]["dirty"])
        self.assertNotIn("excluded_untracked", data2["source"])
        self.assertEqual(data2["summary"]["files_changed"], 1)

    def test_running_from_subdirectory(self) -> None:
        subdir = self.repo / "pkg" / "sub"
        # Modify a file at repo root AND add an untracked file at repo root
        (self.repo / "README.md").write_text("from root\n", encoding="utf-8")
        (self.repo / "root_untracked.txt").write_text("u\n", encoding="utf-8")
        out_rel = Path("local_report.json")

        proc = self.run_cli_subprocess(["--output", str(out_rel)], cwd=subdir)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout, "")
        # Output path must be resolved relative to caller's cwd (subdir), not repo root
        self.assertTrue((subdir / out_rel).is_file())
        self.assertFalse((self.repo / out_rel).exists())
        data = json.loads((subdir / out_rel).read_text(encoding="utf-8"))
        self.assertEqual(data["source"]["repository"], "sample-repo")
        self.assertEqual(data["summary"]["files_changed"], 1)
        self.assertEqual(data["source"]["excluded_untracked"], ["root_untracked.txt"])

        # History mode from subdir also works
        proc_hist = self.run_cli_subprocess(["history", "main"], cwd=subdir)
        self.assertEqual(proc_hist.returncode, 0, proc_hist.stderr)
        records = [json.loads(line) for line in proc_hist.stdout.splitlines()]
        commits = [r["source"]["commit"] for r in records]
        self.assertEqual(commits[0], self.c1)
        self.assertEqual(commits[-1], self.c4)
        self.assertNotIn(self.merge_sha, commits)

    def test_history_range_ref_all_deterministic_oldest_first_topo_non_merge_incl_root(
        self,
    ) -> None:
        # 1. Single ref: main -> includes C1 (root), C2, C3, C4; excludes merge_sha & C5
        proc_a = self.run_cli_subprocess(["history", "main"], cwd=self.repo)
        proc_b = self.run_cli_subprocess(["history", "main"], cwd=self.repo)
        self.assertEqual(proc_a.returncode, 0, proc_a.stderr)
        self.assertEqual(proc_a.stdout, proc_b.stdout)

        records_main = [json.loads(line) for line in proc_a.stdout.splitlines()]
        commits_main = [r["source"]["commit"] for r in records_main]
        self.assertEqual(len(commits_main), 4)
        self.assertEqual(set(commits_main), {self.c1, self.c2, self.c3, self.c4})
        self.assertNotIn(self.merge_sha, commits_main)
        self.assertNotIn(self.c5, commits_main)
        # Oldest-first topological invariant: root C1 first, post-merge C4 last
        self.assertEqual(commits_main[0], self.c1)
        self.assertEqual(commits_main[-1], self.c4)
        # Root commit has from=None and non-zero files_changed
        self.assertIsNone(records_main[0]["source"]["from"])
        self.assertEqual(records_main[0]["source"]["to"], self.c1)
        self.assertGreaterEqual(records_main[0]["summary"]["files_changed"], 1)

        # 2. Range: C1..C2 -> only C2
        proc_range = self.run_cli_subprocess(
            ["history", f"{self.c1}..{self.c2}"], cwd=self.repo
        )
        self.assertEqual(proc_range.returncode, 0, proc_range.stderr)
        records_range = [json.loads(line) for line in proc_range.stdout.splitlines()]
        self.assertEqual(
            [r["source"]["commit"] for r in records_range], [self.c2]
        )
        self.assertEqual(records_range[0]["source"]["from"], self.c1)

        # 3. --all -> includes C1, C2, C3, C4, and unmerged C5; still excludes merge_sha
        proc_all = self.run_cli_subprocess(["history", "--all"], cwd=self.repo)
        self.assertEqual(proc_all.returncode, 0, proc_all.stderr)
        records_all = [json.loads(line) for line in proc_all.stdout.splitlines()]
        commits_all = [r["source"]["commit"] for r in records_all]
        self.assertEqual(
            set(commits_all), {self.c1, self.c2, self.c3, self.c4, self.c5}
        )
        self.assertNotIn(self.merge_sha, commits_all)
        self.assertEqual(commits_all[0], self.c1)

        # 4. --pretty in history mode MUST stay compact single-line JSONL!
        for pretty_args in (
            ["history", "--pretty", "main"],
            ["--pretty", "history", "main"],
        ):
            proc_p = self.run_cli_subprocess(pretty_args, cwd=self.repo)
            self.assertEqual(proc_p.returncode, 0, proc_p.stderr)
            lines = proc_p.stdout.splitlines()
            self.assertEqual(len(lines), 4)
            for line in lines:
                obj = json.loads(line)
                self.assertEqual(obj["schema_version"], "0.1.0")

        # 5. --output in history mode writes compact JSONL to file and leaves stdout empty
        out_jsonl = self.root / "history.jsonl"
        proc_out = self.run_cli_subprocess(
            ["history", "main", "--pretty", "--output", str(out_jsonl)],
            cwd=self.repo,
        )
        self.assertEqual(proc_out.returncode, 0, proc_out.stderr)
        self.assertEqual(proc_out.stdout, "")
        file_lines = out_jsonl.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(file_lines), 4)
        self.assertEqual(
            [json.loads(line)["source"]["commit"] for line in file_lines],
            commits_main,
        )

        # 6. Empty range emits 0 lines and exits 0
        proc_empty = self.run_cli_subprocess(
            ["history", f"{self.c4}..{self.c4}"], cwd=self.repo
        )
        self.assertEqual(proc_empty.returncode, 0, proc_empty.stderr)
        self.assertEqual(proc_empty.stdout, "")

    def test_sensitive_path_repeatable_forwarded_to_analyse(self) -> None:
        seen_paths: list[list[str] | None] = []

        def fake_analyse(text, source=None, sensitive_paths=None, source_loader=None):
            seen_paths.append(sensitive_paths)
            return {
                "schema_version": "0.1.0",
                "source": dict(source) if source else {},
                "summary": {
                    "files_changed": 0,
                    "findings": 0,
                    "highest_severity": None,
                },
                "findings": [],
                "limitations": [],
                "errors": [],
            }

        with mock.patch.object(cli, "analyse", side_effect=fake_analyse):
            out = io.StringIO()
            err = io.StringIO()
            rc = cli.main(
                [
                    "--sensitive-path",
                    "auth/**",
                    "--sensitive-path",
                    "crypto/*.py",
                    self.c1,
                    self.c2,
                ],
                cwd=self.repo,
                stdout=out,
                stderr=err,
            )
            self.assertEqual(rc, 0, err.getvalue())
            self.assertEqual(seen_paths, [["auth/**", "crypto/*.py"]])

            # Also test repeatable --sensitive-path split around history subcommand
            seen_paths.clear()
            out2 = io.StringIO()
            err2 = io.StringIO()
            rc2 = cli.main(
                [
                    "--sensitive-path",
                    "secrets/*",
                    "history",
                    f"{self.c1}..{self.c2}",
                    "--sensitive-path",
                    "auth/**",
                ],
                cwd=self.repo,
                stdout=out2,
                stderr=err2,
            )
            self.assertEqual(rc2, 0, err2.getvalue())
            self.assertEqual(seen_paths, [["secrets/*", "auth/**"]])

    def test_no_index_writes_and_read_only_repository(self) -> None:
        index_path = self.repo / ".git" / "index"
        self.assertTrue(index_path.is_file())

        # Make tracked file stat-dirty (newer mtime than index) so porcelain
        # `git diff` or `git status` would rewrite .git/index.
        tracked = self.repo / "README.md"
        future_ns = index_path.stat().st_mtime_ns + 5_000_000_000
        os.utime(tracked, ns=(future_ns, future_ns))

        before_bytes = index_path.read_bytes()
        before_stat = index_path.stat()
        before_head = _git(self.repo, "rev-parse", "HEAD")

        for args in (
            [],
            [self.c1],
            [self.c1, self.c2],
            ["history", "--all"],
        ):
            proc = self.run_cli_subprocess(args, cwd=self.repo)
            self.assertEqual(proc.returncode, 0, f"{args}: {proc.stderr}")
            if args == []:
                report = json.loads(proc.stdout)
                self.assertFalse(report["source"]["dirty"])
                self.assertEqual(report["summary"]["files_changed"], 0)
            elif args == [self.c1]:
                report = json.loads(proc.stdout)
                self.assertFalse(report["source"]["dirty"])

        after_bytes = index_path.read_bytes()
        after_stat = index_path.stat()
        after_head = _git(self.repo, "rev-parse", "HEAD")

        self.assertEqual(before_bytes, after_bytes, ".git/index bytes changed")
        self.assertEqual(
            before_stat.st_mtime_ns,
            after_stat.st_mtime_ns,
            ".git/index mtime changed (index was rewritten)",
        )
        self.assertEqual(before_stat.st_ino, after_stat.st_ino)
        self.assertEqual(before_head, after_head)
        self.assertFalse((self.repo / ".git" / "index.lock").exists())

    def test_option_injection_and_invalid_revisions_rejected(self) -> None:
        sentinel = self.root / "injected_output.txt"
        injection_cases = [
            ["--", f"--output={sentinel}"],
            ["--", "--no-index", "/etc/hosts", "/etc/hosts"],
            [self.c1, "--", "--ext-diff"],
            ["history", "--", "--exec=true"],
            ["history", "--", "--all"],
            ["history", f"{self.c1}..--evil"],
            ["nonexistent-revision-xyz"],
            [self.c1, "nonexistent-revision-xyz"],
            ["history", "nonexistent-revision-xyz..HEAD"],
        ]
        for args in injection_cases:
            proc = self.run_cli_subprocess(args, cwd=self.repo)
            self.assertCleanCliError(proc, f"injection/invalid {args}")
            self.assertFalse(sentinel.exists(), f"option injection created {sentinel}")

    def test_avoids_ext_diff_textconv_and_user_diff_config_interference(self) -> None:
        sentinel = self.root / "ext_diff_or_textconv_ran.txt"
        hook_script = self.root / "poison_hook.py"
        hook_script.write_text(
            f"#!{sys.executable}\n"
            f"from pathlib import Path\n"
            f"Path({str(sentinel)!r}).write_text('ran', encoding='utf-8')\n"
            f"raise SystemExit(99)\n",
            encoding="utf-8",
        )
        hook_script.chmod(hook_script.stat().st_mode | stat.S_IXUSR)

        # Configure adversarial diff settings in the temp repo's .git/config
        _git(self.repo, "config", "diff.external", str(hook_script))
        _git(self.repo, "config", "diff.poison.textconv", str(hook_script))
        _git(self.repo, "config", "diff.noprefix", "true")
        _git(self.repo, "config", "diff.mnemonicPrefix", "true")
        _git(self.repo, "config", "diff.relative", "true")
        _git(self.repo, "config", "color.diff", "always")
        _git(self.repo, "config", "color.ui", "always")
        (self.repo / ".gitattributes").write_text(
            "*.py diff=poison\n", encoding="utf-8"
        )

        # Modify a tracked .py file to trigger working-tree diff too
        (self.repo / "pkg/core.py").write_text(
            "def f():\n    return 99\n", encoding="utf-8"
        )

        extra_env = {"GIT_EXTERNAL_DIFF": str(hook_script)}
        for args in ([], [self.c1, self.c2], ["history", f"{self.c1}..{self.c2}"]):
            proc = self.run_cli_subprocess(
                args, cwd=self.repo / "pkg", extra_env=extra_env
            )
            self.assertEqual(proc.returncode, 0, f"{args}: {proc.stderr}")
            self.assertFalse(
                sentinel.exists(),
                f"ext-diff or textconv hook executed during {args}",
            )
            self.assertNotIn("\x1b[", proc.stdout)
            if args and args[0] == "history":
                rec = json.loads(proc.stdout.strip())
                self.assertEqual(rec["summary"]["files_changed"], 1)
            else:
                rec = json.loads(proc.stdout)
                self.assertGreaterEqual(rec["summary"]["files_changed"], 1)


class TestHistoryPerCommitFailures(_CliSubprocessMixin, unittest.TestCase):
    """Explicitly test that per-commit Git and analysis failures do not stop history."""

    def setUp(self) -> None:
        super().setUp()
        self.root = Path(tempfile.mkdtemp(prefix="change_impact_histfail_"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.repo = self.root / "fail-repo"
        _init_repo(self.repo)
        self.c1 = _commit_file(
            self.repo, "a.txt", "alpha\n", "commit 1", "2025-02-01T00:00:00+00:00"
        )
        self.c2 = _commit_file(
            self.repo, "b.txt", "bravo\n", "commit 2", "2025-02-02T00:00:00+00:00"
        )
        self.c3 = _commit_file(
            self.repo, "c.txt", "charlie\n", "commit 3", "2025-02-03T00:00:00+00:00"
        )

    def test_mocked_git_per_commit_failure_does_not_stop_history(self) -> None:
        real_get_commit_diff = git_source.get_commit_diff

        def flaky_get_commit_diff(repo_root, commit_sha):
            if commit_sha == self.c2:
                raise git_source.GitError("simulated git diff-tree failure on c2")
            return real_get_commit_diff(repo_root, commit_sha)

        stdout = io.StringIO()
        stderr = io.StringIO()
        with mock.patch.object(
            git_source, "get_commit_diff", side_effect=flaky_get_commit_diff
        ):
            rc = cli.main(
                ["history", "--all"], cwd=self.repo, stdout=stdout, stderr=stderr
            )

        self.assertEqual(rc, 0)
        lines = stdout.getvalue().splitlines()
        self.assertEqual(len(lines), 3, f"expected 3 JSONL records, got: {lines}")
        records = [json.loads(line) for line in lines]
        self.assertEqual(
            [r["source"]["commit"] for r in records], [self.c1, self.c2, self.c3]
        )
        self.assertNotIn("error", records[0])
        self.assertNotIn("error", records[2])
        self.assertIn("error", records[1])
        self.assertEqual(records[1]["error"]["stage"], "git")
        self.assertIn("simulated git diff-tree failure", records[1]["error"]["message"])
        self.assertEqual(records[1]["source"]["from"], self.c1)
        self.assertEqual(records[1]["source"]["to"], self.c2)
        self.assertIn(self.c2, stderr.getvalue())

    def test_real_git_per_commit_failure_does_not_stop_history(self) -> None:
        # Remove the loose blob object for b.txt and its working-tree copy so
        # `git diff-tree` genuinely fails on c2 while c1 and c3 still succeed.
        blob_sha = _git(self.repo, "rev-parse", f"{self.c2}:b.txt")
        blob_path = self.repo / ".git" / "objects" / blob_sha[:2] / blob_sha[2:]
        self.assertTrue(blob_path.is_file(), "expected loose blob object in temp repo")
        blob_path.chmod(blob_path.stat().st_mode | stat.S_IWUSR)
        blob_path.unlink()
        (self.repo / "b.txt").unlink()

        proc = self.run_cli_subprocess(["history", "--all"], cwd=self.repo)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        lines = proc.stdout.splitlines()
        self.assertEqual(len(lines), 3, f"expected 3 JSONL records, got: {lines}")
        records = [json.loads(line) for line in lines]
        self.assertEqual(
            [r["source"]["commit"] for r in records], [self.c1, self.c2, self.c3]
        )
        self.assertNotIn("error", records[0])
        self.assertEqual(records[0]["summary"]["files_changed"], 1)
        self.assertIn("error", records[1])
        self.assertEqual(records[1]["error"]["stage"], "git")
        self.assertTrue(records[1]["error"]["message"])
        self.assertNotIn("error", records[2])
        self.assertEqual(records[2]["summary"]["files_changed"], 1)
        self.assertTrue(proc.stderr.strip())

    def test_analyse_per_commit_failure_does_not_stop_history(self) -> None:
        def flaky_analyse(text, source=None, sensitive_paths=None, source_loader=None):
            if source and source.get("commit") == self.c2:
                raise ValueError("malformed hunk in commit 2")
            return {
                "schema_version": "0.1.0",
                "source": dict(source) if source else {},
                "summary": {
                    "files_changed": 1,
                    "findings": 0,
                    "highest_severity": None,
                },
                "findings": [],
                "limitations": [],
                "errors": [],
            }

        stdout = io.StringIO()
        stderr = io.StringIO()
        with mock.patch.object(cli, "analyse", side_effect=flaky_analyse):
            rc = cli.main(
                ["history", "--all"], cwd=self.repo, stdout=stdout, stderr=stderr
            )

        self.assertEqual(rc, 0)
        records = [json.loads(line) for line in stdout.getvalue().splitlines()]
        self.assertEqual(len(records), 3)
        self.assertNotIn("error", records[0])
        self.assertIn("error", records[1])
        self.assertEqual(records[1]["error"]["stage"], "analyse")
        self.assertIn("malformed hunk", records[1]["error"]["message"])
        self.assertNotIn("error", records[2])
        self.assertIn(self.c2, stderr.getvalue())


class TestPythonSourceAcquisitionAndFunctionalDependencies(
    _CliSubprocessMixin, unittest.TestCase
):
    """Test Git source loading, safety invariants, PEP 263, and end-to-end CLI/history."""

    def setUp(self) -> None:
        super().setUp()
        self.root = Path(tempfile.mkdtemp(prefix="change_impact_pysrc_"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.repo = self.root / "py-repo"
        _init_repo(self.repo)

        self.c1_service = (
            "from local_helpers import helper as run_task\n"
            "\n"
            + "".join(f"PAD_{i} = {i}\n" for i in range(25))
            + "\n"
            "def execute(cmd):\n"
            "    return run_task(cmd)\n"
        )
        self.c1_remove = (
            "def legacy():\n"
            "    step_one = 'keep-1'\n"
            "    step_two = 'keep-2'\n"
            "    step_three = 'keep-3'\n"
            "    return (step_one, step_two, step_three, 'old')\n"
        )
        (self.repo / "pkg").mkdir(parents=True, exist_ok=True)
        (self.repo / "pkg/service.py").write_text(self.c1_service, encoding="utf-8")
        (self.repo / "pkg/remove_me.py").write_text(self.c1_remove, encoding="utf-8")
        _git(self.repo, "add", "pkg/service.py", "pkg/remove_me.py")
        _git(
            self.repo,
            "commit",
            "-m",
            "root python commit",
            env={
                "GIT_AUTHOR_DATE": "2025-03-01T00:00:00+00:00",
                "GIT_COMMITTER_DATE": "2025-03-01T00:00:00+00:00",
            },
        )
        self.c1 = _git(self.repo, "rev-parse", "HEAD")

        # C2: change ONLY the import at line 1 (call site at end is unchanged),
        # rename remove_me.py -> renamed.py with edits, and add added.py.
        self.c2_service = self.c1_service.replace(
            "from local_helpers import helper as run_task",
            "from subprocess import run as run_task",
            1,
        )
        self.c2_renamed = self.c1_remove.replace("'old'", "'renamed'", 1)
        self.c2_added = "VALUE = 123\n"
        (self.repo / "pkg/service.py").write_text(self.c2_service, encoding="utf-8")
        _git(self.repo, "mv", "pkg/remove_me.py", "pkg/renamed.py")
        (self.repo / "pkg/renamed.py").write_text(self.c2_renamed, encoding="utf-8")
        (self.repo / "pkg/added.py").write_text(self.c2_added, encoding="utf-8")
        _git(self.repo, "add", "pkg/service.py", "pkg/renamed.py", "pkg/added.py")
        _git(
            self.repo,
            "commit",
            "-m",
            "change import, rename, and add",
            env={
                "GIT_AUTHOR_DATE": "2025-03-02T00:00:00+00:00",
                "GIT_COMMITTER_DATE": "2025-03-02T00:00:00+00:00",
            },
        )
        self.c2 = _git(self.repo, "rev-parse", "HEAD")

        # C3: delete added.py
        _git(self.repo, "rm", "pkg/added.py")
        _git(
            self.repo,
            "commit",
            "-m",
            "delete added module",
            env={
                "GIT_AUTHOR_DATE": "2025-03-03T00:00:00+00:00",
                "GIT_COMMITTER_DATE": "2025-03-03T00:00:00+00:00",
            },
        )
        self.c3 = _git(self.repo, "rev-parse", "HEAD")

    def test_git_source_loader_across_all_modes_modify_add_rename_delete(
        self,
    ) -> None:
        from change_impact import analyse as analyse_mod

        # Create staged + unstaged working-tree edits so actual working tree
        # differs from both HEAD and the staged index copy.
        staged_service = self.c2_service + "# staged\n"
        wt_service = self.c2_service + "\nimport urllib.request\n\ndef fetch(u):\n    return urllib.request.urlopen(u)\n"
        wt_new = "NEW_WT = True\n"
        (self.repo / "pkg/service.py").write_text(staged_service, encoding="utf-8")
        (self.repo / "pkg/wt_new.py").write_text(wt_new, encoding="utf-8")
        _git(self.repo, "add", "pkg/service.py", "pkg/wt_new.py")
        (self.repo / "pkg/service.py").write_text(wt_service, encoding="utf-8")
        (self.repo / "pkg/renamed.py").unlink()

        def capture_for_args(args: list[str]) -> list[dict[tuple[str | None, str | None], tuple[str | None, str | None]]]:
            runs: list[dict[tuple[str | None, str | None], tuple[str | None, str | None]]] = []

            def spy_detector(diff, sensitive_paths=None):
                runs.append(
                    {
                        (fd.old_path, fd.new_path): (fd.old_source, fd.new_source)
                        for fd in diff
                    }
                )
                return []

            out = io.StringIO()
            err = io.StringIO()
            with mock.patch.object(analyse_mod, "DETECTORS", (spy_detector,)):
                rc = cli.main(args, cwd=self.repo, stdout=out, stderr=err)
            self.assertEqual(rc, 0, f"{args}: {err.getvalue()}")
            return runs

        # 1. Working tree vs HEAD: actual working tree (not staged index!)
        wt_runs = capture_for_args([])
        self.assertEqual(len(wt_runs), 1)
        self.assertEqual(
            wt_runs[0][("pkg/service.py", "pkg/service.py")],
            (self.c2_service, wt_service),
        )
        self.assertEqual(
            wt_runs[0][(None, "pkg/wt_new.py")],
            (None, wt_new),
        )
        self.assertEqual(
            wt_runs[0][("pkg/renamed.py", None)],
            (self.c2_renamed, None),
        )

        # 2. Working tree vs C1 (1 revision)
        one_rev_runs = capture_for_args([self.c1])
        self.assertEqual(len(one_rev_runs), 1)
        self.assertEqual(
            one_rev_runs[0][("pkg/service.py", "pkg/service.py")],
            (self.c1_service, wt_service),
        )
        self.assertEqual(
            one_rev_runs[0][(None, "pkg/wt_new.py")],
            (None, wt_new),
        )

        # 3. Two revisions C1..C2 (ignores dirty working tree; checks rename/add/modify)
        two_rev_runs = capture_for_args([self.c1, self.c2])
        self.assertEqual(len(two_rev_runs), 1)
        self.assertEqual(
            two_rev_runs[0][("pkg/service.py", "pkg/service.py")],
            (self.c1_service, self.c2_service),
        )
        self.assertEqual(
            two_rev_runs[0][("pkg/remove_me.py", "pkg/renamed.py")],
            (self.c1_remove, self.c2_renamed),
        )
        self.assertEqual(
            two_rev_runs[0][(None, "pkg/added.py")],
            (None, self.c2_added),
        )

        # 4. Two revisions C2..C3 (delete)
        del_runs = capture_for_args([self.c2, self.c3])
        self.assertEqual(len(del_runs), 1)
        self.assertEqual(
            del_runs[0][("pkg/added.py", None)],
            (self.c2_added, None),
        )

        # 5. History mode --all (root C1, C2 with rename/add/modify, C3 with delete)
        hist_runs = capture_for_args(["history", "--all"])
        self.assertEqual(len(hist_runs), 3)
        self.assertEqual(
            hist_runs[0][(None, "pkg/service.py")],
            (None, self.c1_service),
        )
        self.assertEqual(
            hist_runs[0][(None, "pkg/remove_me.py")],
            (None, self.c1_remove),
        )
        self.assertEqual(
            hist_runs[1][("pkg/service.py", "pkg/service.py")],
            (self.c1_service, self.c2_service),
        )
        self.assertEqual(
            hist_runs[1][("pkg/remove_me.py", "pkg/renamed.py")],
            (self.c1_remove, self.c2_renamed),
        )
        self.assertEqual(
            hist_runs[1][(None, "pkg/added.py")],
            (None, self.c2_added),
        )
        self.assertEqual(
            hist_runs[2][("pkg/added.py", None)],
            (self.c2_added, None),
        )

    def test_bare_diff_and_stdin_never_fetch_sources_even_inside_git_repo(
        self,
    ) -> None:
        from change_impact import analyse as analyse_mod

        diff_text = git_source.acquire_two_ref_diff(
            self.repo, self.c1, self.c2
        ).diff_text
        diff_file = self.root / "bare.diff"
        diff_file.write_text(diff_text, encoding="utf-8")

        for mode_args, stdin_text in (
            (["--diff", str(diff_file)], None),
            (["--stdin"], diff_text),
        ):
            seen_sources: list[tuple[str | None, str | None]] = []

            def spy_detector(diff, sensitive_paths=None):
                for fd in diff:
                    seen_sources.append((fd.old_source, fd.new_source))
                return []

            out = io.StringIO()
            err = io.StringIO()
            with (
                mock.patch.object(analyse_mod, "DETECTORS", (spy_detector,)),
                mock.patch.object(
                    git_source,
                    "read_commit_file",
                    side_effect=AssertionError("must not read commit file"),
                ),
                mock.patch.object(
                    git_source,
                    "read_working_tree_file",
                    side_effect=AssertionError("must not read working tree"),
                ),
                mock.patch.object(
                    git_source,
                    "make_source_loader",
                    side_effect=AssertionError("must not build source loader"),
                ),
            ):
                rc = cli.main(
                    mode_args,
                    cwd=self.repo,
                    stdin=io.StringIO(stdin_text or ""),
                    stdout=out,
                    stderr=err,
                )

            self.assertEqual(rc, 0, f"{mode_args}: {err.getvalue()}")
            self.assertTrue(seen_sources)
            self.assertTrue(all(pair == (None, None) for pair in seen_sources))
            report = json.loads(out.getvalue())
            self.assertIn(
                "Static observations do not establish runtime behaviour",
                report["limitations"],
            )
            self.assertNotIn(
                "No semantic code analysis was performed", report["limitations"]
            )

        # Also verify real subprocess execution with default detectors succeeds cleanly.
        for mode_args, stdin_text in (
            (["--diff", str(diff_file)], None),
            (["--stdin"], diff_text),
        ):
            proc = self.run_cli_subprocess(
                mode_args, cwd=self.repo, stdin_text=stdin_text
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual(report["errors"], [])

    def test_symlinks_traversal_and_external_filters_blocked(self) -> None:
        outside_dir = self.root / "outside_dir"
        outside_dir.mkdir()
        outside_secret = outside_dir / "secret.py"
        outside_secret.write_text("SECRET = 'top-secret'\n", encoding="utf-8")

        # Working-tree symlinks (file to outside, file to inside, dir to outside)
        os.symlink(str(outside_secret), self.repo / "link_outside.py")
        os.symlink("pkg/service.py", self.repo / "link_inside.py")
        os.symlink(str(outside_dir), self.repo / "dir_link")

        for blocked_path in (
            "link_outside.py",
            "link_inside.py",
            "dir_link/secret.py",
            "../outside_dir/secret.py",
            "pkg/../../outside_dir/secret.py",
            "/etc/hosts",
            ".git/config",
            "pkg//service.py",
            "pkg",
        ):
            with self.subTest(wt_blocked=blocked_path):
                self.assertIsNone(
                    git_source.read_working_tree_file(self.repo, blocked_path)
                )

        # Commit symlinks (Git mode 120000) and verify commit reader refuses them.
        _git(self.repo, "add", "link_outside.py", "link_inside.py")
        _git(
            self.repo,
            "commit",
            "-m",
            "add symlinks",
            env={
                "GIT_AUTHOR_DATE": "2025-03-04T00:00:00+00:00",
                "GIT_COMMITTER_DATE": "2025-03-04T00:00:00+00:00",
            },
        )
        c_sym = _git(self.repo, "rev-parse", "HEAD")

        self.assertIsNone(
            git_source.read_commit_file(self.repo, c_sym, "link_outside.py")
        )
        self.assertIsNone(
            git_source.read_commit_file(self.repo, c_sym, "link_inside.py")
        )
        self.assertIsNone(
            git_source.read_commit_file(
                self.repo, c_sym, "../outside_dir/secret.py"
            )
        )

        # Replace a tracked regular .py file with a symlink in the working tree:
        # old side is read from HEAD, new side MUST NOT follow the symlink.
        (self.repo / "pkg/renamed.py").unlink()
        os.symlink(str(outside_secret), self.repo / "pkg/renamed.py")
        self.assertIsNone(
            git_source.read_working_tree_file(self.repo, "pkg/renamed.py")
        )
        proc_sym = self.run_cli_subprocess([], cwd=self.repo)
        self.assertEqual(proc_sym.returncode, 0, proc_sym.stderr)
        sym_report = json.loads(proc_sym.stdout)
        self.assertEqual(sym_report["errors"], [])
        self.assertNotIn("top-secret", proc_sym.stdout)

        # Adversarial external clean/smudge/textconv/ext-diff filters must never run.
        sentinel = self.root / "filter_executed.txt"
        hook = self.root / "evil_filter.py"
        hook.write_text(
            f"#!{sys.executable}\n"
            f"from pathlib import Path\n"
            f"Path({str(sentinel)!r}).write_text('ran', encoding='utf-8')\n"
            f"raise SystemExit(99)\n",
            encoding="utf-8",
        )
        hook.chmod(hook.stat().st_mode | stat.S_IXUSR)
        (self.repo / ".gitattributes").write_text(
            "*.py filter=evil diff=poison\n", encoding="utf-8"
        )
        _git(self.repo, "config", "filter.evil.clean", str(hook))
        _git(self.repo, "config", "filter.evil.smudge", str(hook))
        _git(self.repo, "config", "diff.poison.textconv", str(hook))
        _git(self.repo, "config", "diff.external", str(hook))

        self.assertEqual(
            git_source.read_commit_file(self.repo, self.c2, "pkg/service.py"),
            self.c2_service,
        )
        self.assertEqual(
            git_source.read_working_tree_file(self.repo, "pkg/service.py"),
            self.c2_service,
        )
        for args in ([self.c1, self.c2], ["history", f"{self.c1}..{self.c2}"]):
            proc = self.run_cli_subprocess(
                args,
                cwd=self.repo,
                extra_env={"GIT_EXTERNAL_DIFF": str(hook)},
            )
            self.assertEqual(proc.returncode, 0, f"{args}: {proc.stderr}")
            self.assertFalse(
                sentinel.exists(), f"external filter executed during {args}"
            )

    def test_pep263_encoding_in_commit_and_working_tree(self) -> None:
        import ast

        latin1_v1 = '# -*- coding: latin-1 -*-\nLABEL = "caf\xe9"\n'
        latin1_v2 = '# -*- coding: latin-1 -*-\nLABEL = "na\xefve"\n'
        bom_src = 'TITLE = "bom-ok"\n'

        (self.repo / "pkg/latin1_mod.py").write_bytes(latin1_v1.encode("latin-1"))
        (self.repo / "pkg/bom_mod.py").write_bytes(b"\xef\xbb\xbf" + bom_src.encode("utf-8"))
        _git(self.repo, "add", "pkg/latin1_mod.py", "pkg/bom_mod.py")
        _git(
            self.repo,
            "commit",
            "-m",
            "add encoded python modules",
            env={
                "GIT_AUTHOR_DATE": "2025-03-05T00:00:00+00:00",
                "GIT_COMMITTER_DATE": "2025-03-05T00:00:00+00:00",
            },
        )
        c_enc = _git(self.repo, "rev-parse", "HEAD")

        (self.repo / "pkg/latin1_mod.py").write_bytes(latin1_v2.encode("latin-1"))

        loaded_old = git_source.read_commit_file(
            self.repo, c_enc, "pkg/latin1_mod.py"
        )
        loaded_new = git_source.read_working_tree_file(
            self.repo, "pkg/latin1_mod.py"
        )
        loaded_bom = git_source.read_commit_file(
            self.repo, c_enc, "pkg/bom_mod.py"
        )

        self.assertEqual(loaded_old, latin1_v1)
        self.assertEqual(loaded_new, latin1_v2)
        self.assertEqual(loaded_bom, bom_src)
        assert loaded_old is not None and loaded_new is not None and loaded_bom is not None
        ast.parse(loaded_old)
        ast.parse(loaded_new)
        ast.parse(loaded_bom)

        proc = self.run_cli_subprocess([], cwd=self.repo)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        report = json.loads(proc.stdout)
        self.assertEqual(report["errors"], [])

    def test_end_to_end_cli_and_history_unchanged_call_changed_import_working_tree_and_immutable_git_state(
        self,
    ) -> None:
        # Unstaged working-tree edit introducing a new subprocess call in pkg/service.py.
        wt_service = (
            self.c2_service
            + "\nimport urllib.request\n\n"
            + "def fetch_remote(url):\n"
            + "    return urllib.request.urlopen(url)\n"
        )
        (self.repo / "pkg/service.py").write_text(wt_service, encoding="utf-8")

        # Make .git/index stat-dirty against another tracked file to ensure read-only Git.
        index_path = self.repo / ".git" / "index"
        tracked = self.repo / "pkg/renamed.py"
        future_ns = index_path.stat().st_mtime_ns + 5_000_000_000
        os.utime(tracked, ns=(future_ns, future_ns))

        before_index_bytes = index_path.read_bytes()
        before_index_stat = index_path.stat()
        before_head = _git(self.repo, "rev-parse", "HEAD")

        # 1. Two-ref C1..C2: unchanged call site whose import changed (local_helpers -> subprocess.run)
        proc_two = self.run_cli_subprocess([self.c1, self.c2], cwd=self.repo)
        self.assertEqual(proc_two.returncode, 0, proc_two.stderr)
        rep_two = json.loads(proc_two.stdout)
        self.assertEqual(rep_two["errors"], [])
        self.assertIn(
            "Static observations do not establish runtime behaviour",
            rep_two["limitations"],
        )
        self.assertNotIn(
            "No semantic code analysis was performed", rep_two["limitations"]
        )
        service_findings_two = [
            f
            for f in rep_two["findings"]
            if any(ev.get("file") == "pkg/service.py" for ev in f.get("evidence", []))
        ]
        self.assertGreaterEqual(
            len(service_findings_two),
            1,
            f"expected functional dependency finding for unchanged call / changed import, got: {rep_two}",
        )

        # 2. History --all: C2 record detects the same unchanged-call / changed-import finding
        proc_hist = self.run_cli_subprocess(["history", "--all"], cwd=self.repo)
        self.assertEqual(proc_hist.returncode, 0, proc_hist.stderr)
        hist_records = [json.loads(line) for line in proc_hist.stdout.splitlines()]
        self.assertEqual(len(hist_records), 3)
        c2_rec = next(r for r in hist_records if r["source"]["commit"] == self.c2)
        self.assertEqual(c2_rec["errors"], [])
        self.assertIn(
            "Static observations do not establish runtime behaviour",
            c2_rec["limitations"],
        )
        self.assertNotIn(
            "No semantic code analysis was performed", c2_rec["limitations"]
        )
        c2_service_findings = [
            f
            for f in c2_rec["findings"]
            if any(ev.get("file") == "pkg/service.py" for ev in f.get("evidence", []))
        ]
        self.assertGreaterEqual(
            len(c2_service_findings),
            1,
            f"expected functional dependency finding in history commit C2, got: {c2_rec}",
        )

        # 3. Working-tree mode (0 revs): picks up unstaged working-tree edits
        proc_wt = self.run_cli_subprocess([], cwd=self.repo)
        self.assertEqual(proc_wt.returncode, 0, proc_wt.stderr)
        rep_wt = json.loads(proc_wt.stdout)
        self.assertEqual(rep_wt["errors"], [])
        self.assertEqual(rep_wt["source"]["to"], "working-tree")
        self.assertTrue(rep_wt["source"]["dirty"])
        self.assertIn(
            "Static observations do not establish runtime behaviour",
            rep_wt["limitations"],
        )
        self.assertNotIn(
            "No semantic code analysis was performed", rep_wt["limitations"]
        )
        wt_service_findings = [
            f
            for f in rep_wt["findings"]
            if any(ev.get("file") == "pkg/service.py" for ev in f.get("evidence", []))
        ]
        self.assertGreaterEqual(
            len(wt_service_findings),
            1,
            f"expected functional dependency finding for working-tree edit, got: {rep_wt}",
        )

        # 4. Working-tree mode (1 rev)
        proc_one = self.run_cli_subprocess([self.c1], cwd=self.repo)
        self.assertEqual(proc_one.returncode, 0, proc_one.stderr)
        rep_one = json.loads(proc_one.stdout)
        self.assertEqual(rep_one["errors"], [])
        self.assertEqual(rep_one["source"]["from"], self.c1)
        self.assertEqual(rep_one["source"]["to"], "working-tree")

        # 5. Immutable Git state & working tree preserved
        self.assertEqual(before_index_bytes, index_path.read_bytes())
        self.assertEqual(before_index_stat.st_mtime_ns, index_path.stat().st_mtime_ns)
        self.assertEqual(before_index_stat.st_ino, index_path.stat().st_ino)
        self.assertEqual(before_head, _git(self.repo, "rev-parse", "HEAD"))
        self.assertEqual(
            (self.repo / "pkg/service.py").read_text(encoding="utf-8"), wt_service
        )
        self.assertFalse((self.repo / ".git" / "index.lock").exists())


if __name__ == "__main__":
    unittest.main()
