"""CHK-01 — See what a Check run will use.

The Current Project dialog is the editor for the four directories.
The project page does not keep a second form for those fields.
"""

from __future__ import annotations

import re
import tempfile
import threading
import unittest
import urllib.parse
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from app.server import Workspace, make_handler
from common.jsonio import read_json, write_json
from discovery.door import created_curbpack
from discovery.repos import add_repo, load_repos, save_repos
from tests.config_dialog import (
    DIRECTORIES,
    config_all_markup,
    config_all_script,
    directory_input,
    form_values,
    project_directory_form,
)


def _get(url: str) -> str:
    with urllib.request.urlopen(url) as response:
        return response.read().decode()


def _post(url: str, form: dict) -> tuple[str, str]:
    data = urllib.parse.urlencode(form).encode()
    request = urllib.request.Request(url, data=data)
    with urllib.request.urlopen(request) as response:
        return response.geturl(), response.read().decode()


def _serve(root: Path):
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Workspace(root)))
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, f"http://127.0.0.1:{httpd.server_address[1]}"


class CurrentProjectDialogTest(unittest.TestCase):
    def test_existing_file_hides_save_until_a_directory_changes(self):
        """CHK1-R02. Given curbpack.json exists, Save is not shown until a directory changes.

        Save writes the four directories. Close does not submit, so opening the page leaves the file.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "ws"
            root.mkdir()
            repo = Path(tmp) / "widget"
            repo.mkdir()
            document = created_curbpack(packs=["cra-baseline"], reports_dir="signed/reports")
            write_json(repo / "curbpack.json", document)
            before = (repo / "curbpack.json").read_bytes()
            save_repos(root, add_repo(root, load_repos(root), name="Widget", path=str(repo)))

            httpd, base = _serve(root)
            try:
                page = _get(base + "/check?repo=widget")
                dialog = config_all_markup(page)
                self.assertIn('<button type="button" id="config-all-close">Close</button>', dialog)
                form = project_directory_form(dialog)
                values = form_values(form)
                self.assertEqual(values["repo_id"], "widget")
                self.assertEqual(values["action"], "save")
                self.assertEqual(values["reports_dir"], "signed/reports")
                for name in DIRECTORIES:
                    self.assertNotRegex(directory_input(dialog, name), r"(?:^|\s)readonly(?:\s|=|>|/)")
                self.assertRegex(
                    dialog[dialog.find("Current Configuration") : dialog.find("Packs directory")],
                    r"readonly",
                )
                self.assertIn("hidden", form["save"]["attrs"])
                script = config_all_script(page)
                self.assertRegex(script, r"addEventListener\(\s*['\"](?:input|change)['\"]")
                self.assertRegex(script, r"removeAttribute\(\s*['\"]hidden['\"]\s*\)|\.hidden\s*=\s*false")
                for name in DIRECTORIES:
                    self.assertIn(name, script)
                self.assertEqual((repo / "curbpack.json").read_bytes(), before)

                values["reports_dir"] = "kept/reports"
                values["upgrade"] = "1"
                saved_url, saved = _post(base + "/project", values)
                written = read_json(repo / "curbpack.json")
                self.assertEqual(written["reports_dir"], "kept/reports")
                self.assertEqual(written["packs_dir"], "curbpack/packs")
                self.assertEqual(written["claims_dir"], "curbpack/claims")
                self.assertEqual(written["results_dir"], ".curbpack")
                self.assertEqual(written["packs"], ["cra-baseline"])
                self.assertIn("saved=1", saved_url)
                self.assertIn("Registered projects", saved)
                self.assertEqual(list(repo.glob("curbpack.json")), [repo / "curbpack.json"])
            finally:
                httpd.shutdown()
                httpd.server_close()

    def test_missing_file_shows_save_and_the_project_page_has_no_second_form(self):
        """CHK1-R02. A missing curbpack.json is a change, so the same dialog shows Save and the created defaults.

        Save writes <repo>/curbpack.json. The project page does not keep a second form for the four directories.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "ws"
            root.mkdir()
            repo = Path(tmp) / "fresh"
            repo.mkdir()
            save_repos(root, add_repo(root, load_repos(root), name="Fresh", path=str(repo)))

            httpd, base = _serve(root)
            try:
                page = _get(base + "/check?repo=fresh")
                dialog = config_all_markup(page)
                form = project_directory_form(dialog)
                values = form_values(form)
                defaults = created_curbpack()
                self.assertEqual(values["action"], "create")
                self.assertEqual(values["repo_id"], "fresh")
                for name in DIRECTORIES:
                    self.assertEqual(values[name], defaults[name])
                self.assertNotIn("hidden", form["save"]["attrs"])
                self.assertFalse((repo / "curbpack.json").exists())

                project = _get(base + "/project?repo=fresh")
                self.assertNotIn("Create curbpack.json", project)
                self.assertNotIn("Edit curbpack.json", project)
                self.assertEqual(project.count('name="packs_dir"'), 1)

                saved_url, _body = _post(base + "/project", values)
                written = read_json(repo / "curbpack.json")
                self.assertEqual(written["packs_dir"], "curbpack/packs")
                self.assertEqual(written["claims_dir"], "curbpack/claims")
                self.assertEqual(written["results_dir"], ".curbpack")
                self.assertEqual(written["reports_dir"], "curbpack/reports")
                self.assertEqual((repo / "curbpack.json").resolve().parent, repo.resolve())
                self.assertIn("saved=1", saved_url)
            finally:
                httpd.shutdown()
                httpd.server_close()


def _pack_version(repo: Path, pack_id: str, version: str) -> None:
    directory = repo / "curbpack" / "packs" / pack_id / version
    directory.mkdir(parents=True)
    write_json(
        directory / "pack.json",
        {"id": pack_id, "name": pack_id, "version": version, "namespace": f"RISE/{pack_id}"},
    )


def _pack_card(page: str) -> str:
    start = page.find('class="card discover-wrap check-run"')
    end = page.find("<h2>Checks performed", start)
    if start < 0 or end < 0:
        raise AssertionError("Check page has no pack card")
    return page[start:end]


def _pack_row(card: str, pack_id: str) -> str:
    rows = re.findall(r"<tr><td>.*?</tr>", card, re.S)
    matches = [row for row in rows if pack_id in row]
    if len(matches) != 1:
        raise AssertionError(f"expected one row for {pack_id}, found {len(matches)}")
    return matches[0]


class CheckPackCardTest(unittest.TestCase):
    """CHK1-R01, CHK1-R03, CHK1-R04. The pack card shows the version, the selection, and the Claim files."""

    def test_pack_row_names_the_resolved_version_and_missing_names_none(self):
        """A row names the version directory _pack_version_dir would use.

        A row that cannot resolve one version keeps missing and names no version.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "ws"
            root.mkdir()
            repo = Path(tmp) / "widget"
            repo.mkdir()
            _pack_version(repo, "house-policy", "1.2.3")
            for version in ("9.9.1", "9.9.2"):
                _pack_version(repo, "split-pack", version)
            flat = repo / "curbpack" / "packs" / "flat-pack"
            flat.mkdir(parents=True)
            write_json(
                flat / "pack.json",
                {"id": "flat-pack", "name": "flat-pack", "version": "4.5.6", "namespace": "RISE/flat-pack"},
            )
            write_json(
                repo / "curbpack.json",
                created_curbpack(packs=["house-policy", "split-pack", "ghost-pack", "flat-pack"]),
            )
            save_repos(root, add_repo(root, load_repos(root), name="Widget", path=str(repo)))
            httpd, base = _serve(root)
            try:
                card = _pack_card(_get(base + "/check?repo=widget"))
                house = _pack_row(card, "house-policy")
                split = _pack_row(card, "split-pack")
                ghost = _pack_row(card, "ghost-pack")
                flat_row = _pack_row(card, "flat-pack")
                self.assertIn("1.2.3", house)
                self.assertNotIn("missing", house)
                self.assertIn("missing", split)
                self.assertNotIn("9.9.1", split)
                self.assertNotIn("9.9.2", split)
                self.assertIn("missing", ghost)
                self.assertNotIn("1.2.3", ghost)
                self.assertIn("4.5.6", flat_row)
                self.assertNotIn("missing", flat_row)
            finally:
                httpd.shutdown()
                httpd.server_close()

    def test_pack_card_shows_the_requirement_selection_and_does_not_edit_it(self):
        """The card shows requirements, or exclude_requirements, or that neither key is set.

        Check does not edit those lists.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "ws"
            root.mkdir()
            repo = Path(tmp) / "widget"
            repo.mkdir()
            write_json(repo / "curbpack.json", created_curbpack(packs=["house-policy"]))
            save_repos(root, add_repo(root, load_repos(root), name="Widget", path=str(repo)))
            httpd, base = _serve(root)
            try:
                neither = _pack_card(_get(base + "/check?repo=widget"))
                self.assertIn("neither key is set", neither)
                self.assertNotIn('name="requirements"', neither)
                self.assertNotIn('name="exclude_requirements"', neither)
                write_json(
                    repo / "curbpack.json",
                    created_curbpack(packs=["house-policy"], requirements=["REQ-A", "REQ-B"]),
                )
                chosen_page = _get(base + "/check?repo=widget")
                chosen = _pack_card(chosen_page)
                self.assertIn("requirements", chosen)
                self.assertIn("REQ-A", chosen)
                self.assertIn("REQ-B", chosen)
                self.assertNotIn("exclude_requirements", chosen)
                self.assertNotIn("neither key is set", chosen)
                self.assertNotIn('name="requirements"', chosen_page)
                write_json(
                    repo / "curbpack.json",
                    created_curbpack(packs=["house-policy"], exclude_requirements=["REQ-X"]),
                )
                excluded_page = _get(base + "/check?repo=widget")
                excluded = _pack_card(excluded_page)
                self.assertIn("exclude_requirements", excluded)
                self.assertIn("REQ-X", excluded)
                self.assertNotIn("neither key is set", excluded)
                self.assertNotIn('name="exclude_requirements"', excluded_page)
            finally:
                httpd.shutdown()
                httpd.server_close()

    def test_pack_card_lists_claim_files_in_claims_dir(self):
        """The same card lists each Claim file in claims_dir, not a workspace product/claims path."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "ws"
            root.mkdir()
            repo = Path(tmp) / "widget"
            repo.mkdir()
            _pack_version(repo, "house-policy", "1.2.3")
            write_json(
                repo / "curbpack" / "packs" / "house-policy" / "1.2.3" / "requirement-beside-pack.json",
                {"id": "REQ-BESIDE"},
            )
            claims = repo / "curbpack" / "claims"
            claims.mkdir(parents=True)
            write_json(claims / "alpha-claim.json", {"id": "alpha-claim"})
            write_json(claims / "beta-claim.json", {"id": "beta-claim"})
            decoy = root / "product" / "claims"
            decoy.mkdir(parents=True)
            write_json(decoy / "decoy-claim.json", {"id": "decoy-claim"})
            write_json(repo / "curbpack.json", created_curbpack(packs=["house-policy"]))
            save_repos(root, add_repo(root, load_repos(root), name="Widget", path=str(repo)))
            httpd, base = _serve(root)
            try:
                page = _get(base + "/check?repo=widget")
                card = _pack_card(page)
                self.assertIn("alpha-claim.json", card)
                self.assertIn("beta-claim.json", card)
                self.assertNotIn("decoy-claim.json", page)
                self.assertNotIn("requirement-beside-pack.json", card)
            finally:
                httpd.shutdown()
                httpd.server_close()


DIRTY_COMMIT = "d1" * 20
CLEAN_COMMIT = "c1" * 20


def _run_result(status: str, *, commit: str | None = None, worktree: str | None = None) -> dict:
    check = {"index": 0, "check": "present", "args": {}, "status": status}
    if status != "pass":
        check["detail"] = "noted"
    document = {
        "format_version": 1,
        "tool": "curbpack",
        "tool_version": "0",
        "packs": [],
        "claims": [
            {
                "id": "claim-1",
                "digest": "abc",
                "status": status,
                "checks": [check],
            }
        ],
    }
    if commit is not None:
        document["commit"] = commit
        document["worktree"] = worktree
    return document


def _result_cell(page: str, when: str) -> str:
    start = page.find("<h2>Checks performed")
    if start < 0:
        raise AssertionError("Check page has no Checks performed table")
    rows = re.findall(r"<tr>.*?</tr>", page[start:], re.S)
    matches = [row for row in rows if when in row]
    if len(matches) != 1:
        raise AssertionError(f"expected one Checks performed row for {when}, found {len(matches)}")
    cells = re.findall(r"<td\b[^>]*>.*?</td>", matches[0], re.S)
    if len(cells) < 2:
        raise AssertionError(f"Checks performed row for {when} has no result cell")
    return re.sub(r"<[^>]+>", "", cells[1])


class ChecksPerformedCommitTest(unittest.TestCase):
    """CHK1-R06. The Checks performed row shows the commit beside the outcome.

    A dirty tree is not labeled clean. A result with no commit does not gain one.
    """

    def test_the_row_shows_the_commit_and_a_dirty_tree_is_not_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "ws"
            root.mkdir()
            repo = Path(tmp) / "widget"
            repo.mkdir()
            results = repo / ".curbpack"
            results.mkdir()
            write_json(
                results / "run-result_20260102T000000Z.json",
                _run_result("fail", commit=DIRTY_COMMIT, worktree="dirty"),
            )
            write_json(
                results / "run-result_20260103T000000Z.json",
                _run_result("pass", commit=CLEAN_COMMIT, worktree="clean"),
            )
            write_json(results / "run-result_20260104T000000Z.json", _run_result("skipped"))
            write_json(repo / "curbpack.json", created_curbpack())
            save_repos(root, add_repo(root, load_repos(root), name="Widget", path=str(repo)))
            httpd, base = _serve(root)
            try:
                page = _get(base + "/check?repo=widget")
                dirty = _result_cell(page, "2026-01-02 00:00:00 UTC")
                clean = _result_cell(page, "2026-01-03 00:00:00 UTC")
                plain = _result_cell(page, "2026-01-04 00:00:00 UTC")
                self.assertIn(DIRTY_COMMIT, dirty)
                self.assertIn("dirty", dirty)
                self.assertIn("1 fail", dirty)
                self.assertNotIn("clean", dirty)
                self.assertIn(CLEAN_COMMIT, clean)
                self.assertIn("1 pass", clean)
                self.assertIn("1 skipped", plain)
                self.assertNotIn("dirty", plain)
                self.assertNotIn("clean", plain)
                self.assertIsNone(re.search(r"[0-9a-f]{40}", plain))
            finally:
                httpd.shutdown()
                httpd.server_close()
