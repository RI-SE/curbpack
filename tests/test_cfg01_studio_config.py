"""CFG-01. CurbpackStudioConfig is the only reader and the only writer of the two studio files.

CFG1-R01, CFG1-R02, CFG1-R03. The user file and the product file stay separate.
A missing user format_version is version 0. Load does not write. A save writes
the current format version. The product file cannot set format_version.
"""

from __future__ import annotations

import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from app.server import Workspace, make_handler
from checks.defaults import created_curbpack
from common.errors import ModelError
from common.jsonio import read_json, write_json
from common.releases import release_settings
from discovery.repos import add_repo, load_repos, save_repos
from discovery.studio import (
    created_studio_config,
    effective_studio,
    load_project_studio,
    load_user_studio,
    save_project_studio,
    save_user_studio,
    user_studio_file,
)
try:
    from models.pydantic.studio import CurbpackStudioConfig
except ImportError:
    CurbpackStudioConfig = None

_REPO = Path(__file__).resolve().parents[1]


def _user_document(**overrides) -> dict:
    document = created_studio_config()
    document.update(overrides)
    return document


def _truncated_prefix_user() -> str:
    document = created_studio_config()
    rest = json.dumps(document, separators=(", ", ": "))[1:]
    return '{"format_version":' + (" " * 24) + "1, " + rest + "\n"


def _starts_with_format_version(path: Path) -> bool:
    stored = read_json(path)
    text = path.read_text(encoding="utf-8")
    stripped = text.lstrip()
    return list(stored)[:1] == ["format_version"] and (
        stripped.startswith('{"format_version"') or stripped.startswith('{\n  "format_version"')
    )


class Cfg01StudioConfigTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name) / "home"
        self.repo = Path(self.tmp.name) / "repo"
        self.repo.mkdir()

    def _config(self):
        self.assertIsNotNone(CurbpackStudioConfig, "CurbpackStudioConfig")
        return CurbpackStudioConfig

    def _write_user(self, document: dict) -> Path:
        path = user_studio_file(self.home)
        write_json(path, document)
        return path

    def test_class_loads_user_then_project_and_keeps_them_separate(self):
        """CFG1-R01: CurbpackStudioConfig loads the user file and then the project file."""
        user = _user_document()
        user["model"]["name"] = "user-model"
        self._write_user(user)
        write_json(self.repo / "curbpack-studio.json", {"model": {"name": "project-model"}})
        loaded = self._config().load(self.repo, self.home)
        self.assertEqual(loaded.user.model["name"], "user-model")
        self.assertEqual(loaded.project["model"]["name"], "project-model")
        self.assertNotEqual(loaded.user.model["name"], loaded.project["model"]["name"])

    def test_reader_returns_project_then_user_then_default(self):
        """CFG1-R01: a reader returns the project value, otherwise the user value, otherwise the default."""
        bare = self._config().load(self.repo, self.home)
        self.assertEqual(bare.value("model", "name"), created_studio_config()["model"]["name"])
        user = _user_document()
        user["model"]["name"] = "user-model"
        self._write_user(user)
        after_user = self._config().load(self.repo, self.home)
        self.assertEqual(after_user.value("model", "name"), "user-model")
        write_json(self.repo / "curbpack-studio.json", {"model": {"name": "project-model"}})
        after_project = self._config().load(self.repo, self.home)
        self.assertEqual(after_project.value("model", "name"), "project-model")
        self.assertEqual(effective_studio(self.repo, self.home)["model"]["name"]["value"], "project-model")

    def test_remaining_studio_readers_do_not_load_a_user_file_the_class_rejects(self):
        """CFG1-R01: no other module reads a user studio file that CurbpackStudioConfig rejects."""
        path = user_studio_file(self.home)
        path.parent.mkdir(parents=True)
        path.write_text(_truncated_prefix_user(), encoding="utf-8")
        before = path.read_bytes()
        with self.assertRaises(ModelError):
            self._config().load(None, self.home)
        with self.assertRaises(ModelError):
            load_user_studio(self.home)
        with self.assertRaises(ModelError):
            effective_studio(self.repo, self.home)
        with self.assertRaises(ModelError):
            release_settings(self.home)
        self.assertEqual(path.read_bytes(), before)

    def test_studio_page_does_not_read_a_user_file_the_class_rejects(self):
        """CFG1-R01: the Studio settings page reads the user file only through CurbpackStudioConfig."""
        workspace = Path(self.tmp.name) / "workspace"
        repo = workspace / "widget"
        repo.mkdir(parents=True)
        write_json(repo / "curbpack.json", created_curbpack())
        save_repos(workspace, add_repo(workspace, load_repos(workspace), name="Widget", path=str(repo)))
        home = workspace / "home"
        path = user_studio_file(home)
        path.parent.mkdir(parents=True)
        path.write_text(_truncated_prefix_user(), encoding="utf-8")
        before = path.read_bytes()
        with self.assertRaises(ModelError):
            self._config().load(None, home)
        from app.studio_model import _studio_model

        ws = Workspace(workspace)
        ws.studio_home = home
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(ws))
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{httpd.server_address[1]}/studio?repo=widget") as response:
                page = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            page = exc.read().decode("utf-8")
        self.assertIn("format_version", page)
        self.assertNotIn("Save user settings", page)
        self.assertEqual(path.read_bytes(), before)
        with self.assertRaises(ModelError):
            _studio_model(ws, {"repo": ["widget"]})

    def test_studio_page_does_not_read_a_product_file_the_class_rejects(self):
        """CFG1-R01: the Studio settings page reads the product file only through CurbpackStudioConfig."""
        workspace = Path(self.tmp.name) / "workspace"
        repo = workspace / "widget"
        repo.mkdir(parents=True)
        write_json(repo / "curbpack.json", created_curbpack())
        save_repos(workspace, add_repo(workspace, load_repos(workspace), name="Widget", path=str(repo)))
        path = repo / "curbpack-studio.json"
        write_json(path, {"model": {"name": "project-model"}, "format_version": 1})
        before = path.read_bytes()
        with self.assertRaises(ModelError):
            self._config().load(repo, workspace / "home")
        with self.assertRaises(ModelError):
            load_project_studio(repo)
        from app.studio_model import _studio_model

        ws = Workspace(workspace)
        ws.studio_home = workspace / "home"
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(ws))
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{httpd.server_address[1]}/studio?repo=widget") as response:
                page = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            page = exc.read().decode("utf-8")
        self.assertNotIn("project-model", page)
        self.assertEqual(path.read_bytes(), before)
        with self.assertRaises(ModelError):
            _studio_model(ws, {"repo": ["widget"]})

    def test_remaining_product_readers_go_through_the_class(self):
        """CFG1-R01: load_project_studio and the Studio settings view read the product file through CurbpackStudioConfig."""
        write_json(self.repo / "curbpack-studio.json", {"model": {"name": "project-model"}})
        loaded = self._config().load(self.repo, self.home)
        self.assertEqual(loaded.project["model"]["name"], "project-model")
        self.assertEqual(load_project_studio(self.repo)["model"]["name"], "project-model")
        with patch.object(self._config(), "load", side_effect=ModelError("curbpack-studio.json", "format_version", "1, or absent")):
            with self.assertRaises(ModelError):
                load_project_studio(self.repo)

    def test_user_write_does_not_write_the_project_file(self):
        """CFG1-R02: a user write names that target and writes only the user file."""
        write_json(self.repo / "curbpack-studio.json", {"model": {"name": "kept-project"}})
        before = (self.repo / "curbpack-studio.json").read_bytes()
        loaded = self._config().load(self.repo, self.home)
        loaded.save_user(_user_document())
        self.assertTrue(user_studio_file(self.home).is_file())
        self.assertEqual((self.repo / "curbpack-studio.json").read_bytes(), before)

    def test_project_write_does_not_write_the_user_file(self):
        """CFG1-R02: a project write names that target and writes only the project file."""
        self._write_user(_user_document())
        before = user_studio_file(self.home).read_bytes()
        loaded = self._config().load(self.repo, self.home)
        loaded.save_project({"model": {"name": "project-model"}})
        self.assertEqual(user_studio_file(self.home).read_bytes(), before)
        self.assertEqual(read_json(self.repo / "curbpack-studio.json")["model"]["name"], "project-model")

    def test_project_write_rejects_a_key_the_project_file_cannot_hold(self):
        """CFG1-R02: a project write rejects a key the project file is not allowed to hold."""
        loaded = self._config().load(self.repo, self.home)
        with self.assertRaises(ModelError):
            loaded.save_project({"bind": {"host": "127.0.0.1", "port": 8770}})
        self.assertFalse((self.repo / "curbpack-studio.json").exists())
        with self.assertRaises(ModelError):
            save_project_studio(self.repo, {"format_version": 1, "model": {"name": "x"}})

    def test_user_save_does_not_write_a_file_the_class_rejects(self):
        """CFG1-R02: no other module writes a user studio file that CurbpackStudioConfig rejects."""
        path = user_studio_file(self.home)
        path.parent.mkdir(parents=True)
        path.write_text(_truncated_prefix_user(), encoding="utf-8")
        before = path.read_bytes()
        with self.assertRaises(ModelError):
            save_user_studio(created_studio_config(), self.home)
        self.assertEqual(path.read_bytes(), before)
        from app.server import _write_release_settings

        with patch.dict(os.environ, {"HOME": str(self.home)}):
            with self.assertRaises(ModelError):
                _write_release_settings(check_for_updates=False, include_prerelease=True)
        self.assertEqual(path.read_bytes(), before)

    def test_missing_format_version_is_version_0_and_load_does_not_write(self):
        """CFG1-R03: a user file without format_version is version 0. Load does not write."""
        document = created_studio_config()
        path = self._write_user(document)
        before = path.read_bytes()
        loaded = self._config().load(None, self.home)
        self.assertEqual(loaded.user_read_version, 0)
        self.assertTrue(loaded.user.upgraded)
        self.assertFalse(loaded.user.dirty)
        self.assertEqual(path.read_bytes(), before)
        kept = load_user_studio(self.home)
        self.assertEqual(kept["format_version"], 0)
        self.assertEqual(path.read_bytes(), before)

    def test_user_save_writes_the_current_format_version(self):
        """CFG1-R03: a save writes the current format version."""
        loaded = self._config().load(None, self.home)
        loaded.save_user(_user_document())
        path = user_studio_file(self.home)
        written = read_json(path)
        self.assertEqual(written["format_version"], 1)
        self.assertTrue(_starts_with_format_version(path))
        save_user_studio(created_studio_config(), self.home)
        self.assertEqual(read_json(path)["format_version"], 1)

    def test_product_file_still_cannot_set_format_version(self):
        """CFG1-R03: the product file cannot set format_version."""
        write_json(self.repo / "curbpack-studio.json", {"model": {"name": "project-model"}, "format_version": 1})
        with self.assertRaises(ModelError):
            self._config().load(self.repo, self.home)
        with self.assertRaises(ModelError):
            load_project_studio(self.repo)

    def test_living_pages_name_the_class(self):
        """CFG1-R03: the living pages still name CurbpackStudioConfig as the owner."""
        pages = (
            _REPO / "docs/reference/workspace.md",
            _REPO / "docs/reference/configuration.md",
            _REPO / "docs/agile/epics/02-modularize-studio/CURBPACK_ARCHITECTURE.md",
        )
        for path in pages:
            text = path.read_text(encoding="utf-8")
            self.assertIn("CurbpackStudioConfig", text)
