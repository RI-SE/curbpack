"""CC-03: the Git checker answers git_fresh, git_signed, git_author and git_signer.

Behavior is CHK-R06 to CHK-R13 in docs/req/checks.md and Packs v2 §4.1. The plan is
plan/CC-03.md. Four cases hold by reading Git itself:

* the clone of this repository gives the expected commit, author and committer time;
* a temporary repository signed with an SSH key made by ssh-keygen gives the signature cases
  (this repository holds no allowed-signers file, and gpg is not installed on every machine);
* no frozen commit id is written here;
* Git's own configuration is switched off, so a developer's gpg.* settings change nothing.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from checks.run import run_claim
from checks.schema import load_registry
from claims.bind import build_claim
from common.errors import ModelError

ROOT = Path(__file__).resolve().parents[1]
PROGRAM = ROOT / "checks" / "bin" / "curbcheck-git"
FOUR = ("git_fresh", "git_signed", "git_author", "git_signer")
WHEN = "2026-10-23T12:00:00Z"
ALLOWED = ".git-allowed-signers"
# The causes CHK-R09 and CHK-R12 name. Each is a phrase from those requirements.
TOKENS = ("missing signature", "rejected signature", "missing trust input", "git is unavailable")
NEUTRAL = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}


def _git_env(extra: dict | None = None) -> dict:
    # Nothing from the caller's GIT_* variables reaches a fixture: GIT_DIR or GIT_INDEX_FILE
    # would send a commit to another repository, and GIT_AUTHOR_* would change an identity.
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(NEUTRAL)
    env.update(extra or {})
    return env


def _git(repo: Path, *args: str, extra: dict | None = None) -> str:
    done = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
        env=_git_env(extra),
    )
    return done.stdout.strip()


def _ssh_signing_supported() -> bool:
    if shutil.which("ssh-keygen") is None or shutil.which("git") is None:
        return False
    version = subprocess.run(["git", "--version"], capture_output=True, text=True).stdout
    found = re.search(r"(\d+)\.(\d+)", version)
    return bool(found) and (int(found.group(1)), int(found.group(2))) >= (2, 34)


def _claim(checks: list[dict]) -> dict:
    return build_claim(
        claim_id="claim-git",
        requirement={"id": "CRA-ANNEX-VII-RISK", "namespace": "RISE/Example", "pack_id": "example"},
        source="documents",
        args={"path": "docs/signed.md"},
        checks=checks,
        description="The evidence file has a traceable Git history.",
        severity="high",
    )


def _run(repo: Path, checks: list[dict]) -> list[dict]:
    with patch.dict(os.environ, NEUTRAL):
        return run_claim(repo, _claim(checks))["checks"]


def _one(repo: Path, check: str, args: dict) -> dict:
    return _run(repo, [{"check": check, "args": args}])[0]


def _program(repo: Path, check: str, args: dict, *, path: str | None = None) -> dict:
    """Start curbcheck-git as the runner does: <command> <check-id> --repo <path> --args <json>."""
    env = _git_env({"PYTHONPATH": str(ROOT)})
    if path is not None:
        env["PATH"] = path
    done = subprocess.run(
        [sys.executable, str(PROGRAM), check, "--repo", str(repo), "--args", json.dumps(args)],
        capture_output=True,
        text=True,
        env=env,
    )
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def _no_other_cause(test: unittest.TestCase, detail: str, own: str) -> None:
    test.assertIn(own, detail.lower())
    for other in TOKENS:
        if other != own:
            test.assertNotIn(other, detail.lower())
    test.assertNotIn("not implemented", detail)
    test.assertNotIn("check tool failed", detail)


class ThisRepositoryTest(unittest.TestCase):
    """A clone of this repository. Expected facts come from Git, never from a frozen id."""

    FILE = "docs/reference/packs2.md"

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo = Path(self._tmp.name) / "clone"
        subprocess.run(
            ["git", "clone", "-q", "--local", str(ROOT), str(self.repo)],
            check=True,
            capture_output=True,
            env=_git_env(),
        )
        _git(self.repo, "config", "user.name", "Clone User")
        _git(self.repo, "config", "user.email", "clone@example.com")
        _git(self.repo, "config", "commit.gpgsign", "false")
        # A trust file for the signature ids, so a path failure is the only thing in play.
        (self.repo / ALLOWED).write_text("nobody@example.com ssh-ed25519 AAAA\n", encoding="utf-8")
        _git(self.repo, "add", ALLOWED)
        _git(self.repo, "commit", "-q", "-m", "trust file")
        self.commit = _git(self.repo, "log", "-1", "--format=%H", "HEAD", "--", self.FILE)

    def _args(self, check: str, path: str) -> dict:
        if check == "git_fresh":
            return {"path": path, "max_age_days": 0, "as_of": _git(self.repo, "log", "-1", "--format=%cI", self.commit)}
        if check == "git_author":
            return {"path": path, "name": "Someone"}
        if check == "git_signed":
            return {"path": path, "allowed_signers": ALLOWED}
        return {"path": path, "signer": "nobody@example.com", "allowed_signers": ALLOWED}

    def test_a_tracked_file_passes_fresh_and_author_with_facts_read_from_git(self):
        stamp = _git(self.repo, "log", "-1", "--format=%cI", self.commit)
        name = _git(self.repo, "log", "-1", "--format=%an", self.commit)
        email = _git(self.repo, "log", "-1", "--format=%ae", self.commit)
        rows = _run(
            self.repo,
            [
                {"check": "git_fresh", "args": {"path": self.FILE, "max_age_days": 0, "as_of": stamp}},
                {"check": "git_author", "args": {"path": self.FILE, "name": name, "email": email}},
            ],
        )
        self.assertEqual([row["status"] for row in rows], ["pass", "pass"])
        self.assertNotIn("detail", rows[0])
        self.assertNotIn("detail", rows[1])

    def test_the_four_ids_each_fail_for_a_missing_untracked_or_changed_path(self):
        (self.repo / "docs" / "new-untracked.md").write_text("new\n", encoding="utf-8")
        with (self.repo / self.FILE).open("a", encoding="utf-8") as handle:
            handle.write("\nan uncommitted line\n")
        cases = (
            ("docs/reference/no-such-file.md", "absent"),
            ("docs/new-untracked.md", "untracked"),
            (self.FILE, "differs"),
        )
        for check in FOUR:
            for path, word in cases:
                with self.subTest(check=check, path=path):
                    row = _one(self.repo, check, self._args(check, path))
                    self.assertEqual(row["status"], "fail")
                    self.assertIn(word, row["detail"])
                    self.assertNotIn("not implemented", row["detail"])
                    self.assertNotIn("check tool failed", row["detail"])


@unittest.skipUnless(_ssh_signing_supported(), "needs git 2.34+ and ssh-keygen for SSH commit signatures")
class _SignedRepository(unittest.TestCase):
    """A temporary repository with SSH-signed commits. The relevant commit of each file differs."""

    def _key(self, name: str) -> Path:
        path = Path(self._tmp.name) / name
        subprocess.run(
            ["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(path), "-C", name],
            check=True,
            capture_output=True,
        )
        return path

    def _principal_line(self, principal: str, key: Path) -> str:
        public = key.with_name(key.name + ".pub").read_text(encoding="utf-8").split()
        return f"{principal} {public[0]} {public[1]}\n"

    def _commit(self, relative: str, text: str, *, key: Path | None, author: str, committer: str) -> str:
        target = self.repo / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        _git(self.repo, "add", relative)
        env = {
            "GIT_AUTHOR_NAME": author,
            "GIT_AUTHOR_EMAIL": f"{author.lower()}@example.org",
            "GIT_COMMITTER_NAME": committer,
            "GIT_COMMITTER_EMAIL": f"{committer.lower()}@example.org",
            "GIT_AUTHOR_DATE": WHEN,
            "GIT_COMMITTER_DATE": WHEN,
        }
        if key is None:
            _git(self.repo, "commit", "-q", "-m", f"add {relative}", extra=env)
        else:
            _git(
                self.repo,
                "-c",
                "gpg.format=ssh",
                "-c",
                f"user.signingkey={key}.pub",
                "commit",
                "-q",
                "-S",
                "-m",
                f"add {relative}",
                extra=env,
            )
        return _git(self.repo, "log", "-1", "--format=%H", "HEAD", "--", relative)

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo = Path(self._tmp.name) / "repo"
        self.repo.mkdir()
        _git(self.repo, "init", "-q", "-b", "main")
        _git(self.repo, "config", "commit.gpgsign", "false")
        trusted = self._key("anna")
        untrusted = self._key("mallory-key")
        self.signed = self._commit("docs/signed.md", "signed\n", key=trusted, author="Mallory", committer="Anna")
        self.forged = self._commit("docs/forged.md", "forged\n", key=untrusted, author="Anna", committer="Anna")
        self.unsigned = self._commit("docs/unsigned.md", "unsigned\n", key=None, author="Anna", committer="Anna")
        # The relevant commit is the last one that changes the path (CHK-R07). One file was
        # signed first and changed unsigned later; the other the other way round.
        self._commit("docs/signed-then-unsigned.md", "one\n", key=trusted, author="Anna", committer="Anna")
        self.later_unsigned = self._commit(
            "docs/signed-then-unsigned.md", "two\n", key=None, author="Anna", committer="Anna"
        )
        self._commit("docs/also-signed.md", "also\n", key=trusted, author="Anna", committer="Anna")
        self._commit("docs/unsigned-then-signed.md", "one\n", key=None, author="Anna", committer="Anna")
        self.later_signed = self._commit(
            "docs/unsigned-then-signed.md", "two\n", key=trusted, author="Anna", committer="Anna"
        )
        (self.repo / ALLOWED).write_text(self._principal_line("anna@example.com", trusted), encoding="utf-8")
        _git(self.repo, "add", ALLOWED)
        _git(self.repo, "commit", "-q", "-m", "trust file", extra={"GIT_AUTHOR_DATE": WHEN, "GIT_COMMITTER_DATE": WHEN,
             "GIT_AUTHOR_NAME": "Anna", "GIT_AUTHOR_EMAIL": "anna@example.org",
             "GIT_COMMITTER_NAME": "Anna", "GIT_COMMITTER_EMAIL": "anna@example.org"})
        self.trusted_line = self._principal_line("anna@example.com", trusted)
        self.trusted_key = self.trusted_line.split()[2]


class SignatureTest(_SignedRepository):
    def test_a_signature_from_a_trusted_key_passes_both_signature_ids(self):
        signed = _one(self.repo, "git_signed", {"path": "docs/signed.md", "allowed_signers": ALLOWED})
        signer = _one(
            self.repo,
            "git_signer",
            {"path": "docs/signed.md", "signer": "anna@example.com", "allowed_signers": ALLOWED},
        )
        self.assertEqual((signed["status"], signer["status"]), ("pass", "pass"))
        self.assertNotIn("detail", signed)
        self.assertNotIn("detail", signer)

    def test_the_program_answers_the_runner_command_line_with_one_status(self):
        args = {"path": "docs/signed.md", "allowed_signers": ALLOWED}
        self.assertEqual(_program(self.repo, "git_signed", args), {"status": "pass"})

    def test_author_and_signer_stay_distinct(self):
        author = _one(self.repo, "git_author", {"path": "docs/signed.md", "name": "Mallory"})
        as_author = _one(
            self.repo,
            "git_signer",
            {"path": "docs/signed.md", "signer": "Mallory", "allowed_signers": ALLOWED},
        )
        as_signer = _one(
            self.repo,
            "git_signer",
            {"path": "docs/signed.md", "signer": "anna@example.com", "allowed_signers": ALLOWED},
        )
        signer_as_author = _one(self.repo, "git_author", {"path": "docs/signed.md", "name": "anna@example.com"})
        # The author is read whatever the signature says (CHK-R10): neither Check reads the other.
        unsigned_author = _one(self.repo, "git_author", {"path": "docs/unsigned.md", "name": "Anna"})
        forged_author = _one(self.repo, "git_author", {"path": "docs/forged.md", "name": "Anna"})
        self.assertEqual((unsigned_author["status"], forged_author["status"]), ("pass", "pass"))
        self.assertEqual(author["status"], "pass")
        self.assertEqual(as_author["status"], "fail")
        self.assertNotIn("not implemented", as_author["detail"])
        self.assertIn(self.signed, as_author["detail"])
        self.assertEqual(as_signer["status"], "pass")
        self.assertEqual(signer_as_author["status"], "fail")

    def test_a_signer_name_is_an_exact_case_sensitive_match(self):
        # Only "anna@example.com" is the principal. Case, a prefix, a trailing space, the
        # committer's name and the committer's email are all different strings.
        for wrong in ("Anna@Example.com", "anna@example", "anna@example.com ", "Anna", "anna@example.org"):
            with self.subTest(signer=wrong):
                row = _one(
                    self.repo,
                    "git_signer",
                    {"path": "docs/signed.md", "signer": wrong, "allowed_signers": ALLOWED},
                )
                self.assertEqual(row["status"], "fail")
                self.assertNotIn("not implemented", row["detail"])
                self.assertNotIn("check tool failed", row["detail"])

    def test_the_relevant_commit_is_the_last_one_that_changes_the_path(self):
        unsigned_last = {"path": "docs/signed-then-unsigned.md", "allowed_signers": ALLOWED}
        for check, extra in (("git_signed", {}), ("git_signer", {"signer": "anna@example.com"})):
            with self.subTest(check=check, case="signed then unsigned"):
                row = _one(self.repo, check, {**unsigned_last, **extra})
                self.assertEqual(row["status"], "fail")
                _no_other_cause(self, row["detail"], "missing signature")
                self.assertIn(self.later_unsigned, row["detail"])
            with self.subTest(check=check, case="unsigned then signed"):
                row = _one(self.repo, check, {"path": "docs/unsigned-then-signed.md", "allowed_signers": ALLOWED, **extra})
                self.assertEqual(row["status"], "pass")
                self.assertNotIn("detail", row)

    def test_a_changed_untracked_or_deleted_path_fails_even_with_a_good_signature(self):
        # Each of these three files has a last commit that Git accepts. The worktree then moves
        # away from it, and the good signature must not hide that (CHK-R07, CHK-R12).
        (self.repo / "docs" / "signed.md").write_text("changed after the signed commit\n", encoding="utf-8")
        _git(self.repo, "rm", "-q", "--cached", "docs/unsigned-then-signed.md")
        (self.repo / "docs" / "also-signed.md").unlink()
        cases = (
            ("docs/signed.md", "differs"),
            ("docs/unsigned-then-signed.md", "untracked"),
            ("docs/also-signed.md", "absent"),
        )
        for check, extra in (("git_signed", {}), ("git_signer", {"signer": "anna@example.com"})):
            for path, word in cases:
                with self.subTest(check=check, path=path):
                    row = _one(self.repo, check, {"path": path, "allowed_signers": ALLOWED, **extra})
                    self.assertEqual(row["status"], "fail")
                    self.assertIn(word, row["detail"])

    def test_a_commit_with_no_signature_is_a_missing_signature(self):
        for check, args in (
            ("git_signed", {"path": "docs/unsigned.md", "allowed_signers": ALLOWED}),
            ("git_signer", {"path": "docs/unsigned.md", "signer": "anna@example.com", "allowed_signers": ALLOWED}),
            ("git_signed", {"path": "docs/unsigned.md", "openpgp": "repo"}),
            ("git_signer", {"path": "docs/unsigned.md", "signer": "anna@example.com", "openpgp": "repo"}),
        ):
            with self.subTest(check=check, trust=sorted(set(args) & {"allowed_signers", "openpgp"})):
                row = _one(self.repo, check, args)
                self.assertEqual(row["status"], "fail")
                _no_other_cause(self, row["detail"], "missing signature")
                self.assertIn(self.unsigned, row["detail"])

    def test_a_signature_by_a_key_the_trust_file_does_not_list_is_rejected(self):
        for check, args in (
            ("git_signed", {"path": "docs/forged.md", "allowed_signers": ALLOWED}),
            ("git_signer", {"path": "docs/forged.md", "signer": "anna@example.com", "allowed_signers": ALLOWED}),
        ):
            with self.subTest(check=check):
                row = _one(self.repo, check, args)
                self.assertEqual(row["status"], "fail")
                _no_other_cause(self, row["detail"], "rejected signature")
                self.assertIn(self.forged, row["detail"])

    def test_a_trust_file_that_does_not_exist_is_a_missing_trust_input(self):
        for check, args in (
            ("git_signed", {"path": "docs/signed.md", "allowed_signers": ".no-such-allowed-signers"}),
            (
                "git_signer",
                {"path": "docs/signed.md", "signer": "anna@example.com", "allowed_signers": ".no-such-allowed-signers"},
            ),
        ):
            with self.subTest(check=check):
                row = _one(self.repo, check, args)
                self.assertEqual(row["status"], "fail")
                _no_other_cause(self, row["detail"], "missing trust input")

    def test_a_missing_git_program_is_its_own_failure(self):
        empty = tempfile.mkdtemp()
        self.addCleanup(os.rmdir, empty)
        for check, args in (
            ("git_signed", {"path": "docs/signed.md", "allowed_signers": ALLOWED}),
            ("git_signer", {"path": "docs/signed.md", "signer": "anna@example.com", "allowed_signers": ALLOWED}),
        ):
            with self.subTest(check=check):
                row = _program(self.repo, check, args, path=empty)
                self.assertEqual(row["status"], "fail")
                _no_other_cause(self, row["detail"], "git is unavailable")

    def test_a_ssh_signature_is_not_accepted_under_the_openpgp_trust_input(self):
        # The repository's own config trusts the key for SSH. openpgp: "repo" names a different
        # format, so that signature is not verified by the trust input the args name.
        _git(self.repo, "config", "gpg.ssh.allowedSignersFile", ALLOWED)
        for check, args in (
            ("git_signed", {"path": "docs/signed.md", "openpgp": "repo"}),
            ("git_signer", {"path": "docs/signed.md", "signer": "anna@example.com", "openpgp": "repo"}),
        ):
            with self.subTest(check=check):
                row = _one(self.repo, check, args)
                self.assertEqual(row["status"], "fail")
                self.assertNotIn("not implemented", row["detail"])
                self.assertNotIn("check tool failed", row["detail"])

    def test_a_trust_file_outside_the_repository_is_never_read(self):
        outside = Path(self._tmp.name) / "outside-allowed-signers"
        outside.write_text(self.trusted_line, encoding="utf-8")
        # Tracked and clean, so the only thing wrong with it is where it points.
        (self.repo / ".linked-signers").symlink_to(outside)
        _git(self.repo, "add", ".linked-signers")
        _git(self.repo, "commit", "-q", "-m", "link", extra={"GIT_AUTHOR_NAME": "Anna", "GIT_AUTHOR_EMAIL": "a@example.org",
                                                              "GIT_COMMITTER_NAME": "Anna", "GIT_COMMITTER_EMAIL": "a@example.org"})
        for check, extra in (("git_signed", {}), ("git_signer", {"signer": "anna@example.com"})):
            # A ".." segment and an absolute path never become a Claim (the args schema, already so).
            for label, location in (("dotdot", "../outside-allowed-signers"), ("absolute", str(outside))):
                with self.subTest(case=label, check=check):
                    args = {"path": "docs/signed.md", "allowed_signers": location, **extra}
                    with self.assertRaises(ModelError):
                        _claim([{"check": check, "args": args}])
            # A symlink inside the repository that leaves it is a fail for that Check. The outside
            # bytes are not read, so they cannot appear in the detail.
            with self.subTest(case="symlink", check=check):
                row = _one(self.repo, check, {"path": "docs/signed.md", "allowed_signers": ".linked-signers", **extra})
                self.assertEqual(row["status"], "fail")
                self.assertNotIn("not implemented", row["detail"])
                self.assertNotIn("check tool failed", row["detail"])
                self.assertNotIn(self.trusted_key, row["detail"])

class OneClaimTest(_SignedRepository):
    def test_four_ids_on_one_claim_give_four_rows_and_a_fail_hides_no_pass(self):
        later = "2026-11-23T12:00:00Z"
        rows = _run(
            self.repo,
            [
                {"check": "git_fresh", "args": {"path": "docs/signed.md", "max_age_days": 0, "as_of": later}},
                {"check": "git_signed", "args": {"path": "docs/signed.md", "allowed_signers": ALLOWED}},
                {"check": "git_author", "args": {"path": "docs/signed.md", "name": "Mallory"}},
                {
                    "check": "git_signer",
                    "args": {"path": "docs/signed.md", "signer": "Mallory", "allowed_signers": ALLOWED},
                },
            ],
        )
        self.assertEqual([row["check"] for row in rows], list(FOUR))
        self.assertEqual([row["index"] for row in rows], [0, 1, 2, 3])
        self.assertEqual([row["status"] for row in rows], ["fail", "pass", "pass", "fail"])
        self.assertNotIn("detail", rows[1])
        self.assertNotIn("detail", rows[2])
        self.assertTrue(rows[0]["detail"] and rows[3]["detail"])
        self.assertNotIn("not implemented", rows[3]["detail"])


class RegistryTest(unittest.TestCase):
    def test_the_git_command_serves_exactly_the_four_ids_packs_v2_names(self):
        served = {item["id"] for item in load_registry()["checks"] if item.get("command") == "curbcheck-git"}
        self.assertEqual(served, set(FOUR))

    def test_an_id_packs_v2_does_not_name_is_not_passed_by_the_program(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _git(repo, "init", "-q", "-b", "main")
            (repo / "a.md").write_text("a\n", encoding="utf-8")
            _git(repo, "add", "a.md")
            _git(
                repo,
                "-c",
                "user.name=T",
                "-c",
                "user.email=t@example.org",
                "-c",
                "commit.gpgsign=false",
                "commit",
                "-q",
                "-m",
                "a",
            )
            for check in ("git_owned", "git_status", "fresh", "owned"):
                with self.subTest(check=check):
                    row = _program(repo, check, {"path": "a.md"})
                    self.assertEqual(row["status"], "fail")


if __name__ == "__main__":
    unittest.main()
