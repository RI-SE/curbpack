"""REL-01 R11: a start whose installation.status is not OK asks for a reinstall."""
from __future__ import annotations

import json
import os
import tempfile
import threading
import time
import unittest
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from app.server import serve
from checks.defaults import created_curbpack
from common.jsonio import write_json
from discovery.studio import load_user_studio, user_studio_file

_USER = {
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
_TAG = "installed-T"
_PUBLISHED = "2026-12-18T12:00:00Z"
_NEWER_TAG = "newer-U"
_NEWER_PUBLISHED = "2026-12-19T12:00:00Z"
_REINSTALL = (
    "To restore a working installation, reinstall Curbpack using the installation "
    "instructions at https://github.com/RI-SE/curbpack."
)


class _ReleaseFixture(BaseHTTPRequestHandler):
    releases: list[dict] = []
    requests: list[str] = []
    answered = threading.Event()

    def log_message(self, format, *args):
        return

    def do_GET(self):
        type(self).requests.append(self.path)
        body = json.dumps(type(self).releases).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        type(self).answered.set()


class Rel01InstallationStatusTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name) / "home"
        self.home.mkdir()
        self.workspace = Path(self.tmp.name) / "workspace"
        self.workspace.mkdir()
        self.product = self.workspace / "product"
        self.product.mkdir()
        write_json(self.product / "curbpack.json", created_curbpack())
        pack = self.product / "curbpack" / "packs" / "house-policy" / "1"
        pack.mkdir(parents=True)
        (pack / "pack.json").write_text('{"id":"house-policy","version":"1"}\n', encoding="utf-8")
        self.install_dir = Path(self.tmp.name) / "bin"
        self.install_dir.mkdir()
        self.executable = self.install_dir / "curbpack-studio"
        self.executable.write_text("", encoding="utf-8")
        self._home = patch.dict(os.environ, {"HOME": str(self.home)})
        self._home.start()
        self.addCleanup(self._home.stop)
        _ReleaseFixture.releases = [
            {
                "tag_name": _NEWER_TAG,
                "published_at": _NEWER_PUBLISHED,
                "body": "notes",
                "prerelease": False,
                "draft": False,
            }
        ]
        _ReleaseFixture.requests = []
        _ReleaseFixture.answered = threading.Event()
        self.fixture = ThreadingHTTPServer(("127.0.0.1", 0), _ReleaseFixture)
        self.fixture_thread = threading.Thread(target=self.fixture.serve_forever, daemon=True)
        self.fixture_thread.start()
        self.addCleanup(self.fixture.shutdown)
        self.addCleanup(self.fixture.server_close)
        self.api_base = f"http://127.0.0.1:{self.fixture.server_address[1]}"

    def _installation(self, **overrides) -> dict:
        block = {
            "tag": _TAG,
            "published_at": _PUBLISHED,
            "directory": str(self.install_dir),
            "programs": ["curbpack-studio", "curbcheck"],
        }
        block.update(overrides)
        return block

    def _write_user(self, installation: dict, **overrides) -> Path:
        document = json.loads(json.dumps(_USER))
        document["format_version"] = 1
        document["installation"] = installation
        document["releases"] = {"check_for_updates": True, "include_prerelease": True}
        document.update(overrides)
        path = user_studio_file(self.home)
        write_json(path, document)
        return path

    def _started_page(self, *, expect_request: bool = True) -> str:
        printed: list[str] = []

        def capture(text="", **_kwargs):
            printed.append(str(text))

        patcher = patch("builtins.print", side_effect=capture)
        patcher.start()
        self.addCleanup(patcher.stop)
        thread = threading.Thread(
            target=serve, args=(self.workspace, "127.0.0.1", 0), daemon=True
        )
        thread.start()
        url = None
        for _ in range(100):
            for line in printed:
                if "Curbpack Studio at http://" in line:
                    url = line.split("Curbpack Studio at ", 1)[1].strip()
                    break
            if url:
                break
            time.sleep(0.01)
        self.assertIsNotNone(url, "Studio did not print the local URL")
        with urllib.request.urlopen(url.rstrip("/") + "/project") as response:
            page = response.read().decode("utf-8")
        if expect_request:
            self.assertTrue(_ReleaseFixture.answered.wait(2))
            with urllib.request.urlopen(url.rstrip("/") + "/project") as response:
                return response.read().decode("utf-8")
        return page

    def test_rel01_r11_status_not_ok_asks_for_reinstall(self):
        """REL-01 R11: status updating to newer-U shows the reinstall sentence and no [UPDATE]."""
        installation = self._installation(status=f"updating to {_NEWER_TAG}")
        self._write_user(installation)
        loaded = load_user_studio(self.home)
        self.assertEqual(loaded["installation"]["status"], f"updating to {_NEWER_TAG}")
        with patch("common.paths.running_program", return_value=(True, self.executable.resolve())), patch(
            "common.releases.API_BASE", self.api_base
        ):
            page = self._started_page()
        self.assertIn(_REINSTALL, page)
        self.assertNotIn("[UPDATE]", page)
        self.assertIn(_TAG, page)

    def test_rel01_r11_status_not_ok_without_a_newer_release_asks_for_reinstall(self):
        """REL-01 R11: status not OK shows the reinstall sentence when no newer release is offered."""
        _ReleaseFixture.releases = [
            {
                "tag_name": _TAG,
                "published_at": _PUBLISHED,
                "body": "notes",
                "prerelease": False,
                "draft": False,
            }
        ]
        self._write_user(self._installation(status=f"updating to {_NEWER_TAG}"))
        with patch("common.paths.running_program", return_value=(True, self.executable.resolve())), patch(
            "common.releases.API_BASE", self.api_base
        ):
            page = self._started_page()
        self.assertIn(_REINSTALL, page)
        self.assertNotIn("[UPDATE]", page)
        self.assertIn(_TAG, page)

    def test_rel01_r11_status_not_ok_with_check_for_updates_false_asks_for_reinstall(self):
        """REL-01 R11: status not OK shows the reinstall sentence when check_for_updates is false."""
        self._write_user(
            self._installation(status=f"updating to {_NEWER_TAG}"),
            releases={"check_for_updates": False, "include_prerelease": True},
        )
        with patch("common.paths.running_program", return_value=(True, self.executable.resolve())), patch(
            "common.releases.API_BASE", self.api_base
        ):
            page = self._started_page(expect_request=False)
        self.assertIn(_REINSTALL, page)
        self.assertNotIn("[UPDATE]", page)
        self.assertIn(_TAG, page)
        self.assertEqual(_ReleaseFixture.requests, [])

    def test_rel01_r11_missing_status_and_ok_do_not_ask_for_reinstall(self):
        """REL-01 R11: a missing status and status OK remain an installed start."""
        self._write_user(self._installation())
        with patch("common.paths.running_program", return_value=(True, self.executable.resolve())), patch(
            "common.releases.API_BASE", self.api_base
        ):
            missing = self._started_page()
        self.assertNotIn(_REINSTALL, missing)
        self.assertIn(_TAG, missing)
        self.assertIn("[UPDATE]", missing)
        self.assertNotIn("not an installed release", missing.lower())
        self._write_user(self._installation(status="OK"))
        _ReleaseFixture.answered = threading.Event()
        _ReleaseFixture.requests = []
        with patch("common.paths.running_program", return_value=(True, self.executable.resolve())), patch(
            "common.releases.API_BASE", self.api_base
        ):
            ok = self._started_page()
        self.assertNotIn(_REINSTALL, ok)
        self.assertIn(_TAG, ok)
        self.assertIn("[UPDATE]", ok)
        self.assertNotIn("not an installed release", ok.lower())


if __name__ == "__main__":
    unittest.main()
