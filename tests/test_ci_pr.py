"""make pr pushes with git and prints a GitHub compare URL. It does not call gh."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "ci"))

import pr  # noqa: E402


class PullRequestUrlTest(unittest.TestCase):
    def test_ssh_and_https_remotes_become_a_compare_url(self):
        body = "## Summary\n- One commit\n"
        for remote in (
            "git@github.com:RI-SE/curbpack.git",
            "https://github.com/RI-SE/curbpack",
            "ssh://git@github.com/RI-SE/curbpack.git",
        ):
            url = pr.pull_request_url(remote, "main", "DanielFl/bf-01", "Pilot fixes", body)
            self.assertTrue(
                url.startswith(
                    "https://github.com/RI-SE/curbpack/compare/main...DanielFl%2Fbf-01?"
                ),
                url,
            )
            self.assertIn("expand=1", url)
            self.assertIn("title=Pilot+fixes", url)
            self.assertIn("body=", url)

    def test_a_non_github_remote_has_no_pull_request_url(self):
        self.assertEqual(pr.pull_request_url("git@gitlab.com:acme/app.git", "main", "topic", "T", "B"), "")

    def test_make_pr_does_not_invoke_gh(self):
        text = (ROOT / "scripts" / "ci" / "pr.py").read_text(encoding="utf-8")
        self.assertNotIn('"gh"', text)
        self.assertNotIn("'gh'", text)

    def test_make_pr_prints_the_compare_url_last(self):
        text = (ROOT / "scripts" / "ci" / "pr.py").read_text(encoding="utf-8")
        switch_at = text.rfind('print(f"+ git switch {base_name}"')
        url_at = text.rfind("print(url, flush=True)")
        self.assertNotEqual(switch_at, -1)
        self.assertNotEqual(url_at, -1)
        self.assertGreater(url_at, switch_at)
