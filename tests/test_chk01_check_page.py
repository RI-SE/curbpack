"""CHK-01 — See what a Check run will use.

The Current Project dialog is the editor for the four directories.
The project page does not keep a second form for those fields.
"""

from __future__ import annotations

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
