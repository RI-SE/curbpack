"""CC-03 regression: a refs/replace entry must not change what the Git Checks read.

Written after the code review of CC-03, by the test writer, with the fix already in
place. It is not part of the red lock (plan/CC-03.md records that). The planted fault for
it is removing GIT_NO_REPLACE_OBJECTS from the child environment.

An unsigned last-change commit is replaced, with `git replace`, by a signed commit that has
the same tree and a different author. Plain `git log` then shows the signed commit.
"""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.test_cc03_git_checker import ALLOWED, _git, _one, _ssh_signing_supported


@unittest.skipUnless(_ssh_signing_supported(), "needs git 2.34+ and ssh-keygen for SSH commit signatures")
class ReplacedCommitTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        root = Path(self._tmp.name)
        key = root / "anna"
        subprocess.run(
            ["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key), "-C", "anna"],
            check=True,
            capture_output=True,
        )
        self.repo = root / "repo"
        self.repo.mkdir()
        _git(self.repo, "init", "-q", "-b", "main")
        _git(self.repo, "config", "commit.gpgsign", "false")
        who = {
            "GIT_AUTHOR_NAME": "Original",
            "GIT_AUTHOR_EMAIL": "original@example.org",
            "GIT_COMMITTER_NAME": "Original",
            "GIT_COMMITTER_EMAIL": "original@example.org",
            "GIT_AUTHOR_DATE": "2026-10-23T12:00:00Z",
            "GIT_COMMITTER_DATE": "2026-10-23T12:00:00Z",
        }
        (self.repo / "f.md").write_text("evidence\n", encoding="utf-8")
        _git(self.repo, "add", "f.md")
        _git(self.repo, "commit", "-q", "-m", "unsigned evidence", extra=who)
        self.unsigned = _git(self.repo, "rev-parse", "HEAD")
        public = key.with_name("anna.pub").read_text(encoding="utf-8").split()
        (self.repo / ALLOWED).write_text(f"anna@example.com {public[0]} {public[1]}\n", encoding="utf-8")
        _git(self.repo, "add", ALLOWED)
        _git(self.repo, "commit", "-q", "-m", "trust file", extra=who)
        tree = _git(self.repo, "rev-parse", f"{self.unsigned}^{{tree}}")
        signed = _git(
            self.repo,
            "-c",
            "gpg.format=ssh",
            "-c",
            f"user.signingkey={key}.pub",
            "commit-tree",
            "-S",
            tree,
            "-m",
            "signed twin",
            extra={**who, "GIT_AUTHOR_NAME": "Replacement", "GIT_AUTHOR_EMAIL": "replacement@example.org"},
        )
        _git(self.repo, "replace", self.unsigned, signed)
        # The replacement is what plain Git now reads: this is the exposure.
        seen = _git(
            self.repo,
            "-c",
            "gpg.format=ssh",
            "-c",
            f"gpg.ssh.allowedSignersFile={self.repo / ALLOWED}",
            "log",
            "-1",
            "--format=%G?",
            "HEAD",
            "--",
            "f.md",
        )
        self.assertEqual(seen, "G")

    def test_a_replaced_unsigned_commit_is_still_unsigned(self):
        for check, extra in (("git_signed", {}), ("git_signer", {"signer": "anna@example.com"})):
            with self.subTest(check=check):
                row = _one(self.repo, check, {"path": "f.md", "allowed_signers": ALLOWED, **extra})
                self.assertEqual(row["status"], "fail")
                self.assertIn("missing signature", row["detail"].lower())
                self.assertIn(self.unsigned, row["detail"])

    def test_the_author_is_the_one_in_the_real_commit(self):
        real = _one(self.repo, "git_author", {"path": "f.md", "name": "Original"})
        twin = _one(self.repo, "git_author", {"path": "f.md", "name": "Replacement"})
        self.assertEqual(real["status"], "pass")
        self.assertEqual(twin["status"], "fail")


if __name__ == "__main__":
    unittest.main()
