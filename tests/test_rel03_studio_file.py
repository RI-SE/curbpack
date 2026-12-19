"""REL-03: the user studio file holds format_version, installation, and release settings."""
from __future__ import annotations

import copy
import tempfile
import unittest
from pathlib import Path

from common.errors import ModelError
from common.jsonio import read_json, write_json
from discovery.studio import (
    load_project_studio,
    load_user_studio,
    save_project_studio,
    save_user_studio,
    user_from_form,
    user_studio_file,
)

# On-disk user file with the current required blocks and no format_version or releases.
_ON_DISK_USER = {
    "bind": {"host": "127.0.0.1", "port": 8770},
    "model": {
        "endpoint": "http://127.0.0.1:11434",
        "api_key": "",
        "name": "qwen3-coder:30b",
        "temperature": 0.2,
    },
    "prompts": {"interpret": None, "discovery_hints": None},
    "paths": {
        "temp_dir": ".curbpack/tmp",
        "extract_work_dir": ".curbpack/extract",
        "keys_file": None,
    },
    "researcher_mode": False,
}

_INSTALLATION = {
    "tag": "2026-12-18",
    "published_at": "2026-12-18T12:00:00Z",
    "directory": "/home/user/.local/bin",
    "programs": ["curbpack-studio", "curbcheck"],
}


def _on_disk_user() -> dict:
    return copy.deepcopy(_ON_DISK_USER)


def _user_form(**overrides) -> dict:
    fields = {
        "bind_host": "10.0.0.8",
        "bind_port": "9001",
        "model_endpoint": "http://127.0.0.1:11434",
        "model_api_key": "",
        "model_name": "kept-model",
        "model_temperature": "0.2",
        "prompt_interpret": "",
        "prompt_discovery_hints": "",
        "path_temp_dir": ".curbpack/tmp",
        "path_extract_work_dir": "user-extract",
        "path_keys_file": "",
        "researcher_mode": "true",
    }
    fields.update(overrides)
    return fields


class Rel03StudioFileTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name) / "home"
        self.repo = Path(self.tmp.name) / "repo"
        self.repo.mkdir()

    def _write_user(self, document: dict) -> Path:
        path = user_studio_file(self.home)
        write_json(path, document)
        return path

    def test_rel3_r01_missing_release_keys_mean_true_and_bytes_stay(self):
        """REL3-R01: a user file that omits either release key loads that key as true."""
        cases = (
            {},
            {"releases": {}},
            {"releases": {"include_prerelease": False}},
            {"releases": {"check_for_updates": False}},
        )
        for extra in cases:
            with self.subTest(extra=extra):
                document = _on_disk_user()
                document.update(extra)
                path = self._write_user(document)
                before = path.read_bytes()
                loaded = load_user_studio(self.home)
                self.assertIsNotNone(loaded)
                expected_check = extra.get("releases", {}).get("check_for_updates", True)
                expected_pre = extra.get("releases", {}).get("include_prerelease", True)
                self.assertIs(loaded["releases"]["check_for_updates"], expected_check)
                self.assertIs(loaded["releases"]["include_prerelease"], expected_pre)
                self.assertEqual(path.read_bytes(), before)

    def test_rel3_r02_created_user_file_writes_format_version_and_both_keys(self):
        """REL3-R02: Studio creates the user file with format_version 1 and both keys true."""
        self.assertFalse(user_studio_file(self.home).exists())
        save_project_studio(self.repo, {"model": {"name": "project-model"}})
        save_user_studio(user_from_form(_user_form()), self.home)
        written = read_json(user_studio_file(self.home))
        self.assertEqual(written["format_version"], 1)
        self.assertIs(type(written["format_version"]), int)
        self.assertIs(written["releases"]["check_for_updates"], True)
        self.assertIs(written["releases"]["include_prerelease"], True)
        for key in ("bind", "model", "prompts", "paths", "researcher_mode"):
            self.assertIn(key, written)
        product = read_json(self.repo / "curbpack-studio.json")
        self.assertNotIn("installation", product)
        self.assertNotIn("releases", product)
        self.assertNotIn("format_version", product)
        self.assertEqual(product["model"]["name"], "project-model")

    def test_rel3_r03_product_file_cannot_set_installation_or_release_keys(self):
        """REL3-R03: a product file that names those keys is rejected. The user file stays."""
        user = self._write_user(_on_disk_user())
        user_before = user.read_bytes()
        for extra in (
            {"model": {"name": "project-model"}, "installation": {"tag": "2026-12-18"}},
            {"model": {"name": "project-model"}, "releases": {"check_for_updates": False}},
            {"model": {"name": "project-model"}, "releases": {"include_prerelease": False}},
            {"model": {"name": "project-model"}, "format_version": 1},
        ):
            with self.subTest(extra=extra):
                write_json(self.repo / "curbpack-studio.json", extra)
                with self.assertRaises(ModelError):
                    load_project_studio(self.repo)
                self.assertEqual(user.read_bytes(), user_before)

    def test_rel3_r04_check_for_updates_false_loads_and_bytes_stay(self):
        """REL3-R04: check_for_updates false loads as false. Start-time silence is REL-01."""
        document = _on_disk_user()
        document["releases"] = {"check_for_updates": False, "include_prerelease": True}
        path = self._write_user(document)
        before = path.read_bytes()
        loaded = load_user_studio(self.home)
        self.assertIsNotNone(loaded)
        self.assertIs(loaded["releases"]["check_for_updates"], False)
        self.assertIs(loaded["releases"]["include_prerelease"], True)
        self.assertEqual(path.read_bytes(), before)

    def test_load_accepts_format_version_1_and_installation(self):
        """Task 1: the user-file loader accepts format_version 1 and installation."""
        document = _on_disk_user()
        document["format_version"] = 1
        document["installation"] = copy.deepcopy(_INSTALLATION)
        document["releases"] = {"check_for_updates": True, "include_prerelease": False}
        path = self._write_user(document)
        before = path.read_bytes()
        loaded = load_user_studio(self.home)
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded["format_version"], 1)
        self.assertIs(type(loaded["format_version"]), int)
        self.assertEqual(loaded["installation"], _INSTALLATION)
        self.assertIs(loaded["releases"]["check_for_updates"], True)
        self.assertIs(loaded["releases"]["include_prerelease"], False)
        self.assertEqual(path.read_bytes(), before)

    def test_rel3_r07_missing_installation_invents_no_tag(self):
        """REL3-R07: a user file with no installation block invents no tag."""
        path = self._write_user(_on_disk_user())
        before = path.read_bytes()
        loaded = load_user_studio(self.home)
        self.assertIsNotNone(loaded)
        self.assertNotIn("installation", loaded)
        self.assertNotIn("tag", loaded)
        self.assertIsNone(read_json(path).get("installation"))
        self.assertEqual(path.read_bytes(), before)

    def test_rel3_r08_missing_format_version_is_version_0_and_bytes_stay(self):
        """REL3-R08: a user file with no format_version is version 0."""
        path = self._write_user(_on_disk_user())
        before = path.read_bytes()
        self.assertNotIn("format_version", read_json(path))
        loaded = load_user_studio(self.home)
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded["format_version"], 0)
        self.assertIs(type(loaded["format_version"]), int)
        self.assertEqual(path.read_bytes(), before)

    def test_studio_settings_save_keeps_installation_and_releases(self):
        """Task 1: a Studio settings save keeps installation, releases, and writes format_version 1."""
        document = _on_disk_user()
        document["bind"] = {"host": "10.0.0.8", "port": 9001}
        document["paths"]["extract_work_dir"] = "user-extract"
        document["researcher_mode"] = True
        document["model"]["name"] = "kept-model"
        document["installation"] = copy.deepcopy(_INSTALLATION)
        document["releases"] = {"check_for_updates": False, "include_prerelease": False}
        self._write_user(document)
        save_user_studio(user_from_form(_user_form()), self.home)
        written = read_json(user_studio_file(self.home))
        self.assertEqual(written["format_version"], 1)
        self.assertIs(type(written["format_version"]), int)
        self.assertEqual(written["installation"], _INSTALLATION)
        self.assertIs(written["releases"]["check_for_updates"], False)
        self.assertIs(written["releases"]["include_prerelease"], False)
        self.assertEqual(written["bind"], {"host": "10.0.0.8", "port": 9001})
        self.assertEqual(written["paths"]["extract_work_dir"], "user-extract")
        self.assertIs(written["researcher_mode"], True)
        self.assertEqual(written["model"]["name"], "kept-model")
