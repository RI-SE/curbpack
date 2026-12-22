"""CFG-03. A Studio save asks before it upgrades an older user studio file.

CFG3-R01, CFG3-R02, CFG3-R03. The dialog recommends the upgrade. Decline leaves
the file unwritten and drops that save. Accept writes the current format through
the loaded object. The product studio file has no format_version and does not ask.
"""

from __future__ import annotations

import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from app.server import Workspace, make_handler
from checks.defaults import created_curbpack
from common.jsonio import read_json, write_json
from discovery.repos import add_repo, load_repos, save_repos
from common.errors import ModelError
from discovery.studio import created_studio_config, user_studio_file
from models.pydantic.studio import UserStudioFile
from studio.upgrade import reset_upgrade_session


def _get(url: str) -> str:
    with urllib.request.urlopen(url, timeout=30) as response:
        return response.read().decode("utf-8")


def _post(url: str, fields: dict) -> str:
    data = urllib.parse.urlencode(fields).encode("utf-8")
    request = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        return exc.read().decode("utf-8")


def _truncated_prefix_user() -> str:
    document = created_studio_config()
    rest = json.dumps(document, separators=(", ", ": "))[1:]
    return '{"format_version":' + (" " * 24) + "1, " + rest + "\n"


def _user_form(**overrides) -> dict:
    fields = {
        "repo_id": "widget",
        "action": "save_user",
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


class Cfg03UpgradeOnSaveTest(unittest.TestCase):
    def setUp(self):
        reset_upgrade_session()
        self.addCleanup(reset_upgrade_session)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.workspace = Path(self.tmp.name) / "workspace"
        self.repo = self.workspace / "widget"
        self.repo.mkdir(parents=True)
        write_json(self.repo / "curbpack.json", created_curbpack())
        save_repos(
            self.workspace,
            add_repo(self.workspace, load_repos(self.workspace), name="Widget", path=str(self.repo)),
        )
        self.home = self.workspace / "home"
        self.user_path = user_studio_file(self.home)
        document = created_studio_config()
        write_json(self.user_path, document)
        self.before = self.user_path.read_bytes()
        self.ws = Workspace(self.workspace)
        self.ws.studio_home = self.home
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(self.ws))
        thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(self.httpd.server_close)
        self.addCleanup(self.httpd.shutdown)
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"

    def test_studio_save_of_an_older_user_file_asks_and_does_not_write(self):
        """CFG3-R01: a save of an upgraded user studio object asks and leaves the older file."""
        self.assertNotIn("format_version", json.loads(self.before))
        page = _post(self.base + "/studio", _user_form())
        self.assertIn("Save in the current format", page)
        self.assertEqual(self.user_path.read_bytes(), self.before)
        self.assertNotIn("format_version", read_json(self.user_path))

    def test_declining_the_upgrade_keeps_the_file_and_drops_the_save(self):
        """CFG3-R02: declining does not write the file and does not keep that save."""
        asked = _post(self.base + "/studio", _user_form())
        self.assertIn("Save in the current format", asked)
        declined = _post(self.base + "/studio", _user_form(upgrade="0"))
        self.assertEqual(self.user_path.read_bytes(), self.before)
        self.assertNotIn("10.0.0.8", declined)
        page = _get(self.base + "/studio?repo=widget")
        self.assertNotIn("10.0.0.8", page)
        self.assertNotIn("kept-model", page)

    def test_accepting_the_upgrade_writes_the_current_format(self):
        """CFG3-R03: accepting writes the current format through the loaded object."""
        asked = _post(self.base + "/studio", _user_form())
        self.assertIn("Save in the current format", asked)
        self.assertEqual(self.user_path.read_bytes(), self.before)
        _post(self.base + "/studio", _user_form(upgrade="1"))
        written = read_json(self.user_path)
        self.assertEqual(written["format_version"], 1)
        self.assertEqual(list(written)[:1], ["format_version"])
        self.assertEqual(written["bind"], {"host": "10.0.0.8", "port": 9001})
        self.assertEqual(written["model"]["name"], "kept-model")
        self.assertNotIn("dirty", written)
        self.assertNotIn("upgraded", written)
        self.assertNotIn("load_path", written)
        text = self.user_path.read_text(encoding="utf-8").lstrip()
        self.assertTrue(text.startswith('{"format_version"') or text.startswith('{\n  "format_version"'))
        loaded = UserStudioFile.from_file(self.user_path)
        self.assertFalse(loaded.upgraded)
        self.assertFalse(loaded.dirty)

    def test_studio_accept_does_not_write_a_user_file_the_class_rejects(self):
        """CFG3-R03: no other module writes a user studio file that the loaded object rejects."""
        self.user_path.write_text(_truncated_prefix_user(), encoding="utf-8")
        before = self.user_path.read_bytes()
        with self.assertRaises(ModelError):
            UserStudioFile.from_file(self.user_path)
        _post(self.base + "/studio", _user_form(upgrade="1"))
        self.assertEqual(self.user_path.read_bytes(), before)

    def test_product_save_does_not_ask_to_upgrade(self):
        """CFG3-R01: the product studio file has no format_version, so that save does not ask."""
        page = _post(
            self.base + "/studio",
            {
                "repo_id": "widget",
                "action": "save_project",
                "use_model_name": "true",
                "project_model_name": "project-model",
            },
        )
        self.assertNotIn("Save in the current format", page)
        product = read_json(self.repo / "curbpack-studio.json")
        self.assertEqual(product["model"]["name"], "project-model")
        self.assertNotIn("format_version", product)
        self.assertEqual(self.user_path.read_bytes(), self.before)

    def test_release_settings_save_of_an_older_user_file_asks(self):
        """CFG3-R01: a release-settings save of an upgraded user file asks and does not write."""
        home_patch = patch.dict(os.environ, {"HOME": str(self.home)})
        home_patch.start()
        self.addCleanup(home_patch.stop)
        page = _post(
            self.base + "/project",
            {"action": "release-dialog", "include_prerelease": "on"},
        )
        self.assertIn("Save in the current format", page)
        self.assertEqual(self.user_path.read_bytes(), self.before)
