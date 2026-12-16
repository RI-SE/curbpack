"""The packaged curbcheck program re-enters its own tools."""

from __future__ import annotations

import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "build"))

from checks.dispatch import run_check_tool
from checks.__main__ import main
from claims.bind import build_claim, write_claim
from common.store import save_pack, save_requirement
from requirements.editing import apply_edits
from requirements.extract.pipeline import draft_pack, extract_annex_vii_risk


def _running_claim(claim_id: str = "claim-risk") -> dict:
    return build_claim(
        claim_id=claim_id,
        requirement={"id": "CRA-ANNEX-VII-RISK", "namespace": "RISE/Example", "pack_id": "example"},
        source="documents",
        args={"path": "docs/a.md"},
        checks=[{"check": "exist", "args": {"paths": ["docs/a.md"]}}],
        severity="high",
        description="The file is the reviewed evidence.",
    )


def _requirement():
    source = dict(extract_annex_vii_risk()["source"])
    source["edition"] = "2024-11-20"
    return apply_edits(extract_annex_vii_risk(), {"source": source})


def _invoke(argv: list[str]) -> tuple[int, dict]:
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = main(argv)
    return code, json.loads(buf.getvalue())


def _git(repo: Path, *args: str, when: str | None = None) -> None:
    env = os.environ.copy()
    if when is not None:
        env["GIT_AUTHOR_DATE"] = when
        env["GIT_COMMITTER_DATE"] = when
    subprocess.run(["git", "-C", str(repo), *args], check=True, env=env, capture_output=True, text=True)


def _repo_with_file() -> tuple[tempfile.TemporaryDirectory, Path]:
    tmp = tempfile.TemporaryDirectory()
    repo = Path(tmp.name)
    docs = repo / "docs"
    docs.mkdir()
    (docs / "a.md").write_text("hello\n", encoding="utf-8")
    return tmp, repo


def _write_curbpack(repo: Path, **overrides) -> None:
    document = {
        "packs": ["cra-baseline"],
        "search_hints": {},
        "packs_dir": "curbpack/packs",
        "claims_dir": "curbpack/claims",
        "results_dir": ".curbpack",
        "reports_dir": "curbpack/reports",
        "namespace_base": "RISE",
    }
    document.update(overrides)
    (repo / "curbpack.json").write_text(json.dumps(document) + "\n", encoding="utf-8")


class ToolReentryTest(unittest.TestCase):
    def test_a_frozen_parent_keeps_the_registered_argv_and_reenters_itself(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            with patch.object(sys, "frozen", True, create=True), patch("checks.dispatch.subprocess.run") as run:
                run.return_value = subprocess.CompletedProcess(
                    args=[], returncode=0, stdout='{"status":"pass"}\n', stderr=""
                )
                result = run_check_tool(repo, "curbcheck-exist", "exist", {"paths": ["docs/a.md"]})
            self.assertEqual(result, {"status": "pass"})
            argv = run.call_args.args[0]
            self.assertEqual(
                argv[:4],
                ["curbcheck-exist", "exist", "--repo", str(repo)],
            )
            self.assertEqual(argv[4], "--args")
            self.assertEqual(json.loads(argv[5]), {"paths": ["docs/a.md"]})
            self.assertEqual(run.call_args.kwargs["executable"], sys.executable)

    def test_the_studio_program_runs_a_tool_when_started_as_that_tool(self):
        import app.__main__ as studio

        tmp, repo = _repo_with_file()
        self.addCleanup(tmp.cleanup)
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = studio.main(
                [
                    "curbcheck-exist",
                    "exist",
                    "--repo",
                    str(repo),
                    "--args",
                    json.dumps({"paths": ["docs/a.md"]}),
                ]
            )
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(buf.getvalue()), {"status": "pass"})

    def test_exist_and_contents_pass_through_the_tool_entry(self):
        tmp, repo = _repo_with_file()
        self.addCleanup(tmp.cleanup)
        code, exist = _invoke(
            ["curbcheck-exist", "exist", "--repo", str(repo), "--args", json.dumps({"paths": ["docs/a.md"]})]
        )
        self.assertEqual(code, 0)
        self.assertEqual(exist, {"status": "pass"})
        code, contents = _invoke(
            [
                "curbcheck-contents",
                "contents",
                "--repo",
                str(repo),
                "--args",
                json.dumps({"path": "docs/a.md", "probes": [{"kind": "pattern", "pattern": "SECRET"}]}),
            ]
        )
        self.assertEqual(code, 0)
        self.assertEqual(contents, {"status": "pass"})

    def test_git_fresh_and_git_author_pass_and_signed_checks_fail_with_a_missing_signature(self):
        tmp, repo = _repo_with_file()
        self.addCleanup(tmp.cleanup)
        when = "2026-10-23T12:00:00Z"
        _git(repo, "init", "-b", "main")
        _git(repo, "config", "user.email", "poc2@example.com")
        _git(repo, "config", "user.name", "PoC2")
        _git(repo, "config", "commit.gpgsign", "false")
        _git(repo, "add", "-A")
        _git(repo, "commit", "-m", "add doc", when=when)
        fresh_args = {"path": "docs/a.md", "max_age_days": 0, "as_of": when}
        code, fresh = _invoke(
            ["curbcheck-git", "git_fresh", "--repo", str(repo), "--args", json.dumps(fresh_args)]
        )
        self.assertEqual((code, fresh), (0, {"status": "pass"}))
        author_args = {"path": "docs/a.md", "name": "PoC2", "email": "poc2@example.com"}
        code, author = _invoke(
            ["curbcheck-git", "git_author", "--repo", str(repo), "--args", json.dumps(author_args)]
        )
        self.assertEqual((code, author), (0, {"status": "pass"}))
        # The trust file exists and the commit that last changed docs/a.md is unsigned, so the
        # one cause is a missing signature.
        (repo / ".git-allowed-signers").write_text("anna@example.com ssh-ed25519 AAAA\n", encoding="utf-8")
        _git(repo, "add", "-A")
        _git(repo, "commit", "-m", "trust file", when=when)
        for check, signed_args in (
            ("git_signed", {"path": "docs/a.md", "allowed_signers": ".git-allowed-signers"}),
            (
                "git_signer",
                {"path": "docs/a.md", "signer": "anna@example.com", "allowed_signers": ".git-allowed-signers"},
            ),
        ):
            code, result = _invoke(
                ["curbcheck-git", check, "--repo", str(repo), "--args", json.dumps(signed_args)]
            )
            self.assertEqual(code, 0)
            self.assertEqual(result["status"], "fail")
            self.assertIn("missing signature", result["detail"].lower())
            self.assertNotIn("not implemented", result["detail"])

    def test_dep_ban_fails_on_banned_pin(self):
        tmp, repo = _repo_with_file()
        self.addCleanup(tmp.cleanup)
        (repo / "package.json").write_text(
            '{"dependencies":{"axios":"1.0.0"}}\n',
            encoding="utf-8",
        )
        code, result = _invoke(
            [
                "curbcheck-node",
                "dep_ban",
                "--repo",
                str(repo),
                "--args",
                json.dumps({"package": "axios", "banned_versions": ["1.0.0"]}),
            ]
        )
        self.assertEqual(code, 0)
        self.assertEqual(result["status"], "fail")
        self.assertIn("banned pin", result["detail"])
        self.assertIn("axios=1.0.0", result["detail"])

    def test_dep_ban_passes_when_pin_absent(self):
        tmp, repo = _repo_with_file()
        self.addCleanup(tmp.cleanup)
        (repo / "package.json").write_text('{"dependencies":{}}\n', encoding="utf-8")
        code, result = _invoke(
            [
                "curbcheck-node",
                "dep_ban",
                "--repo",
                str(repo),
                "--args",
                json.dumps({"package": "axios", "banned_versions": ["1.0.0"]}),
            ]
        )
        self.assertEqual((code, result), (0, {"status": "pass"}))

    def test_skip_stores_the_reason(self):
        tmp, repo = _repo_with_file()
        self.addCleanup(tmp.cleanup)
        pack_dir = repo / "curbpack" / "packs" / "cra-baseline" / "0.1.0"
        save_pack(pack_dir, draft_pack())
        save_requirement(pack_dir, _requirement())
        _write_curbpack(repo)
        write_claim(
            repo / "curbpack" / "claims",
            build_claim(
                claim_id="claim-risk",
                requirement={"id": "CRA-ANNEX-VII-RISK", "namespace": "RISE/Example", "pack_id": "example"},
                source="documents",
                args={"path": "docs/a.md"},
                checks=[{"check": "exist", "args": {"paths": ["docs/a.md"]}}],
                severity="high",
                description="The file is the reviewed evidence.",
            ),
        )
        out = repo / "run-result.json"
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(
                ["--repo", str(repo), "--out", str(out), "--skip", "claim-risk=not this build"]
            )
        self.assertEqual(code, 1)
        loaded = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(loaded["claims"][0]["status"], "skipped")
        self.assertEqual(loaded["claims"][0]["checks"][0]["detail"], "not this build")
        self.assertIn("skipped", buf.getvalue())
        self.assertFalse((repo / "curbpack" / "run-result.json").exists())
        self.assertIn(str(out), buf.getvalue())

    def test_omitting_packs_and_out_uses_the_directory_in_the_file(self):
        tmp, repo = _repo_with_file()
        self.addCleanup(tmp.cleanup)
        directory = repo / "external_test" / "curbpack"
        pack_dir = directory / "packs" / "cra-baseline" / "0.1.0"
        save_pack(pack_dir, draft_pack())
        save_requirement(pack_dir, _requirement())
        _write_curbpack(
            repo,
            packs_dir="external_test/curbpack/packs",
            claims_dir="external_test/curbpack/claims",
            results_dir="external_test/curbpack",
        )
        write_claim(directory / "claims", _running_claim())
        write_claim(repo / "claims", _running_claim("claim-old-root"))
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["--repo", str(repo)])
        text = buf.getvalue()
        self.assertEqual(code, 0)
        self.assertIn("pass    claim-risk", text)
        self.assertNotIn("claim-old-root", text)
        self.assertNotIn("wrote ", text)
        self.assertFalse((directory / "run-result.json").exists())
        self.assertFalse((repo / ".curbpack" / "run-result.json").exists())

    def test_no_arguments_use_the_current_directory(self):
        tmp, repo = _repo_with_file()
        self.addCleanup(tmp.cleanup)
        pack_dir = repo / "curbpack" / "packs" / "cra-baseline" / "0.1.0"
        save_pack(pack_dir, draft_pack())
        save_requirement(pack_dir, _requirement())
        _write_curbpack(repo)
        write_claim(repo / "curbpack" / "claims", _running_claim())
        previous = Path.cwd()
        os.chdir(repo)
        try:
            buf = io.StringIO()
            with redirect_stdout(buf), patch.object(sys, "argv", ["curbcheck"]):
                code = main(None)
        finally:
            os.chdir(previous)
        self.assertEqual(code, 0)
        self.assertIn("pass    claim-risk", buf.getvalue())
        self.assertNotIn("wrote ", buf.getvalue())
        self.assertFalse((repo / ".curbpack" / "run-result.json").exists())

    def test_repo_is_required_away_from_a_product_directory(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        previous = Path.cwd()
        os.chdir(tmp.name)
        try:
            with self.assertRaises(SystemExit) as caught, patch.object(sys, "argv", ["curbcheck"]):
                main(None)
        finally:
            os.chdir(previous)
        self.assertEqual(caught.exception.code, 2)

    def test_packs_and_out_still_override(self):
        tmp, repo = _repo_with_file()
        self.addCleanup(tmp.cleanup)
        override = Path(tmp.name) / "elsewhere"
        save_pack(override / "cra-baseline" / "0.1.0", draft_pack())
        save_requirement(override / "cra-baseline" / "0.1.0", _requirement())
        _write_curbpack(
            repo,
            packs_dir="external_test/curbpack/packs",
            claims_dir="external_test/curbpack/claims",
            results_dir="external_test/curbpack",
        )
        write_claim(repo / "external_test" / "curbpack" / "claims", _running_claim())
        out = Path(tmp.name) / "chosen-result.json"
        with redirect_stderr(io.StringIO()):
            code = main(["--repo", str(repo), "--packs", str(override), "--out", str(out)])
        self.assertEqual(code, 2)
        self.assertFalse(out.exists())
        self.assertFalse((repo / "external_test" / "curbpack" / "run-result.json").exists())


class PackageSmokeFixtureTest(unittest.TestCase):
    def test_smoke_script_does_not_pass_packs_as_a_path(self):
        text = (ROOT / "scripts" / "release" / "smoke.py").read_text(encoding="utf-8")
        self.assertNotIn('"--packs"', text)

    def test_smoke_fixture_writes_a_run_result_from_curbpack_json(self):
        sys.path.insert(0, str(ROOT / "scripts" / "release"))
        from smoke import _fill_curbcheck_repo

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        repo = Path(tmp.name) / "product"
        repo.mkdir()
        _fill_curbcheck_repo(repo)
        out = repo / "run-result.json"
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["--repo", str(repo), "--out", str(out)])
        self.assertTrue(out.is_file(), buf.getvalue())
        self.assertEqual(code, 1)
        result = json.loads(out.read_text(encoding="utf-8"))
        by_id = {row["id"]: row["status"] for row in result["claims"]}
        self.assertEqual(by_id["claim-exist"], "pass")
        self.assertEqual(by_id["claim-contents"], "pass")
        self.assertEqual(by_id["claim-fresh"], "pass")
        self.assertEqual(by_id["claim-author"], "pass")
        self.assertEqual(by_id["claim-signed"], "fail")
        self.assertEqual(by_id["claim-signer"], "fail")
        self.assertEqual(by_id["claim-dep"], "fail")


class PackageArgsTest(unittest.TestCase):
    def test_names_and_argv_keep_studio_and_curbcheck_apart(self):
        from package_curbcheck import curbcheck_args, curbcheck_name
        from package_studio import studio_args, studio_name
        self.assertEqual(studio_name("macos-arm64"), "curbpack-studio-macos-arm64")
        self.assertEqual(curbcheck_name("macos-arm64"), "curbcheck-macos-arm64")
        self.assertEqual(studio_name("windows-x64"), "curbpack-studio-windows-x64.exe")
        self.assertEqual(curbcheck_name("windows-x64"), "curbcheck-windows-x64.exe")
        self.assertEqual(studio_name("linux-x64"), "curbpack-studio-linux-x64")
        self.assertEqual(curbcheck_name("linux-x64"), "curbcheck-linux-x64")
        studio = studio_args("curbpack-studio-macos-arm64")
        checker = curbcheck_args("curbcheck-macos-arm64")
        studio_text = " ".join(part.replace("\\", "/") for part in studio)
        checker_text = " ".join(part.replace("\\", "/") for part in checker)
        self.assertTrue(studio[-1].replace("\\", "/").endswith("app/__main__.py"))
        self.assertNotIn("checks/bin", studio_text)
        self.assertTrue(checker[-1].replace("\\", "/").endswith("checks/__main__.py"))
        self.assertTrue(any("available_checks.json" in part.replace("\\", "/") for part in checker))
        self.assertFalse(any("requirements/ui" in part.replace("\\", "/") for part in checker))
        self.assertNotIn("checks/bin", checker_text)

    def test_sums_name_every_packaged_file(self):
        from package_common import write_sums

        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            studio = directory / "curbpack-studio-macos-arm64"
            checker = directory / "curbcheck-macos-arm64"
            studio.write_bytes(b"studio")
            checker.write_bytes(b"curbcheck")
            with patch("package_common.DIST", directory):
                sums = write_sums([studio, checker])
            text = sums.read_text(encoding="utf-8")
            expected = []
            for path in (studio, checker):
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                expected.append(f"{digest}  {path.name}")
            self.assertEqual(text.splitlines(), expected)

    def test_importing_the_checker_does_not_import_the_application(self):
        completed = subprocess.run(
            [
                sys.executable,
                "-c",
                "import checks.__main__\n"
                "import sys\n"
                "banned = ('app', 'requirements.ui', 'claims.ui', 'review', 'scaffold')\n"
                "loaded = [name for name in banned if name in sys.modules or any(key == name or key.startswith(name + '.') for key in sys.modules)]\n"
                "raise SystemExit(0 if not loaded else 'loaded ' + ','.join(loaded))\n",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr + completed.stdout)


class IndependentPackageTest(unittest.TestCase):
    def test_each_package_builds_and_smokes_only_its_own_binary(self):
        import package_curbcheck
        import package_studio

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def build(args, filename, dist):
                binary = dist / filename
                binary.write_bytes(filename.encode())
                return binary

            sys.path.insert(0, str(ROOT / "scripts" / "release"))
            with patch.dict(sys.modules, {"PyInstaller": object()}), patch(
                "package_common._build", side_effect=build
            ) as builder, patch("smoke.smoke", return_value=0) as studio_smoke, patch(
                "smoke.smoke_curbcheck", return_value=0
            ) as checker_smoke, patch.object(package_studio, "DIST", root / "studio"), patch.object(
                package_curbcheck, "DIST", root / "curbcheck"
            ):
                self.assertEqual(package_curbcheck.main(), 0)
                studio_smoke.assert_not_called()
                checker_smoke.assert_called_once()
                self.assertEqual(package_studio.main(), 0)
                studio_smoke.assert_called_once()
                self.assertEqual(builder.call_count, 2)

            studio_sums = (root / "studio" / "SHA256SUMS").read_text()
            checker_sums = (root / "curbcheck" / "SHA256SUMS").read_text()
            self.assertIn("curbpack-studio-", studio_sums)
            self.assertNotIn("curbcheck-", studio_sums)
            self.assertIn("curbcheck-", checker_sums)
            self.assertNotIn("curbpack-studio-", checker_sums)

    def test_failed_smoke_does_not_write_checksums(self):
        import package_common

        with tempfile.TemporaryDirectory() as tmp:
            dist = Path(tmp)
            binary = dist / "curbcheck-linux-x64"
            binary.write_bytes(b"broken")
            with patch.dict(sys.modules, {"PyInstaller": object()}), patch(
                "package_common._build", return_value=binary
            ):
                code = package_common.package_binary(binary.name, [], dist, lambda _binary: 1)
            self.assertEqual(code, 1)
            self.assertFalse((dist / "SHA256SUMS").exists())
