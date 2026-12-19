"""REL-01: an installed Studio names the release it came from, and the latest notes."""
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
from discovery.studio import user_studio_file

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
_OLDER_TAG = "older-S"
_OLDER_PUBLISHED = "2026-12-17T12:00:00Z"


class _ReleaseFixture(BaseHTTPRequestHandler):
    releases: list[dict] = []
    latest: dict | None = None
    requests: list[str] = []
    request_started = threading.Event()
    release_check = threading.Event()
    answered = threading.Event()
    refuse = False
    hold = False

    def log_message(self, format, *args):
        return

    def do_GET(self):
        type(self).requests.append(self.path)
        type(self).request_started.set()
        if type(self).hold:
            type(self).release_check.wait()
        if type(self).refuse:
            self.send_response(503)
            self.end_headers()
            type(self).answered.set()
            return
        if self.path == "/repos/RI-SE/curbpack/releases":
            body = json.dumps(type(self).releases).encode("utf-8")
        elif self.path == "/repos/RI-SE/curbpack/releases/latest":
            body = json.dumps(type(self).latest or {}).encode("utf-8")
        else:
            self.send_response(404)
            self.end_headers()
            type(self).answered.set()
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        type(self).answered.set()


class Rel01ReleaseNoticeTest(unittest.TestCase):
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
        _ReleaseFixture.releases = []
        _ReleaseFixture.latest = None
        _ReleaseFixture.requests = []
        _ReleaseFixture.request_started = threading.Event()
        _ReleaseFixture.release_check = threading.Event()
        _ReleaseFixture.release_check.set()
        _ReleaseFixture.answered = threading.Event()
        _ReleaseFixture.refuse = False
        _ReleaseFixture.hold = False
        self.fixture = ThreadingHTTPServer(("127.0.0.1", 0), _ReleaseFixture)
        self.fixture_thread = threading.Thread(target=self.fixture.serve_forever, daemon=True)
        self.fixture_thread.start()
        self.addCleanup(self.fixture.shutdown)
        self.addCleanup(self.fixture.server_close)
        self.addCleanup(_ReleaseFixture.release_check.set)
        self.api_base = f"http://127.0.0.1:{self.fixture.server_address[1]}"

    def _write_user(self, **overrides) -> Path:
        document = json.loads(json.dumps(_USER))
        document.update(overrides)
        path = user_studio_file(self.home)
        write_json(path, document)
        return path

    def _installation(self, **overrides) -> dict:
        block = {
            "tag": _TAG,
            "published_at": _PUBLISHED,
            "directory": str(self.install_dir),
            "programs": ["curbpack-studio", "curbcheck"],
        }
        block.update(overrides)
        return block

    def _release(self, tag: str, published_at: str, body: str = "notes", prerelease: bool = False) -> dict:
        return {
            "tag_name": tag,
            "published_at": published_at,
            "body": body,
            "prerelease": prerelease,
            "draft": False,
        }

    def _packaged(self, executable: Path | None = None):
        path = self.executable if executable is None else executable
        return patch("common.paths.running_program", return_value=(True, path.resolve()))

    def _api(self):
        return patch("common.releases.API_BASE", self.api_base)

    def _printed_url(self, printed: list[str]) -> str:
        for _ in range(100):
            for line in printed:
                if "Curbpack Studio at http://" in line:
                    return line.split("Curbpack Studio at ", 1)[1].strip()
            time.sleep(0.01)
        self.fail("Studio did not print the local URL")

    def _start_studio(self, printed: list[str]) -> str:
        def capture(text="", **_kwargs):
            printed.append(str(text))

        patcher = patch("builtins.print", side_effect=capture)
        patcher.start()
        self.addCleanup(patcher.stop)
        thread = threading.Thread(
            target=serve, args=(self.workspace, "127.0.0.1", 0), daemon=True
        )
        thread.start()
        return self._printed_url(printed)

    def _get_project(self, url: str) -> str:
        with urllib.request.urlopen(url.rstrip("/") + "/project") as response:
            return response.read().decode("utf-8")

    def _started_page(self, *, expect_request: bool = True) -> str:
        printed: list[str] = []
        url = self._start_studio(printed)
        page = self._get_project(url)
        if expect_request:
            self.assertTrue(_ReleaseFixture.answered.wait(2))
            page = self._get_project(url)
        return page

    def _product_snapshot(self) -> dict[str, str]:
        files = {}
        for path in sorted(self.product.rglob("*")):
            if path.is_file():
                files[str(path.relative_to(self.product))] = path.read_text(encoding="utf-8")
        return files

    def test_rel01_r1_installed_start_names_the_installed_tag(self):
        """REL-01 R1: an installed start names installation.tag, not 0.0.1a."""
        self._write_user(
            format_version=1,
            installation=self._installation(),
            releases={"check_for_updates": True, "include_prerelease": True},
        )
        _ReleaseFixture.releases = [self._release(_TAG, _PUBLISHED)]
        with self._packaged(), self._api():
            page = self._started_page()
        self.assertIn(_TAG, page)
        self.assertNotIn("0.0.1a", page)
        self.assertNotIn(_NEWER_TAG, page)
        self.assertNotIn("[UPDATE]", page)
        self.assertEqual(_ReleaseFixture.requests, ["/repos/RI-SE/curbpack/releases"])

    def test_rel01_r2_newer_release_shows_tag_and_escaped_body(self):
        """REL-01 R2: a newer release names T and U and shows the body as published."""
        body = "Fix A & B <script> and >"
        self._write_user(
            format_version=1,
            installation=self._installation(),
            releases={"check_for_updates": True, "include_prerelease": True},
        )
        _ReleaseFixture.releases = [self._release(_NEWER_TAG, _NEWER_PUBLISHED, body)]
        with self._packaged(), self._api():
            page = self._started_page()
        self.assertIn(_TAG, page)
        self.assertIn(_NEWER_TAG, page)
        self.assertIn("Fix A &amp; B &lt;script&gt; and &gt;", page)
        self.assertNotIn("<script>", page)
        self.assertNotIn("Changelog", page)
        self.assertEqual(_ReleaseFixture.requests, ["/repos/RI-SE/curbpack/releases"])

    def test_rel01_r2_include_prerelease_false_reads_latest(self):
        """REL-01: include_prerelease false reads /releases/latest, not the first list object."""
        self._write_user(
            format_version=1,
            installation=self._installation(),
            releases={"check_for_updates": True, "include_prerelease": False},
        )
        _ReleaseFixture.releases = [
            self._release("pre-V", "2026-12-20T12:00:00Z", "pre", prerelease=True)
        ]
        _ReleaseFixture.latest = self._release(_NEWER_TAG, _NEWER_PUBLISHED, "ordinary")
        with self._packaged(), self._api():
            page = self._started_page()
        self.assertIn(_TAG, page)
        self.assertIn(_NEWER_TAG, page)
        self.assertIn("ordinary", page)
        self.assertNotIn("pre-V", page)
        self.assertEqual(_ReleaseFixture.requests, ["/repos/RI-SE/curbpack/releases/latest"])

    def test_rel01_r4_missing_or_incomplete_installation_is_not_installed(self):
        """REL-01 R4: a missing or incomplete installation is not an installed release."""
        cases = (
            ({}, True),
            ({"installation": self._installation(directory=str(self.home))}, False),
            ({"installation": {k: v for k, v in self._installation().items() if k != "tag"}}, True),
            ({"installation": {k: v for k, v in self._installation().items() if k != "published_at"}}, False),
            ({"installation": {k: v for k, v in self._installation().items() if k != "directory"}}, False),
            ({"installation": {k: v for k, v in self._installation().items() if k != "programs"}}, False),
        )
        for extra, hide_stored_tag in cases:
            with self.subTest(extra=extra):
                _ReleaseFixture.requests = []
                _ReleaseFixture.answered = threading.Event()
                self._write_user(format_version=1, **extra)
                with self._packaged(), self._api():
                    page = self._started_page(expect_request=False)
                self.assertIn("not an installed release", page.lower())
                if hide_stored_tag:
                    self.assertNotIn(_TAG, page)
                self.assertNotIn("0.0.1a", page)
                self.assertNotIn("[UPDATE]", page)
                self.assertEqual(_ReleaseFixture.requests, [])

    def test_rel01_r4_missing_user_file_is_not_installed(self):
        """REL-01 R4: a missing user file is not an installed release."""
        with self._packaged(), self._api():
            page = self._started_page(expect_request=False)
        self.assertIn("not an installed release", page.lower())
        self.assertNotIn(_TAG, page)
        self.assertNotIn("0.0.1a", page)
        self.assertNotIn("[UPDATE]", page)
        self.assertEqual(_ReleaseFixture.requests, [])

    def test_rel01_r5_url_prints_before_blocked_check_finishes(self):
        """REL-01 R5: Studio prints the local URL while the fixture is still blocked."""
        self._write_user(
            format_version=1,
            installation=self._installation(),
            releases={"check_for_updates": True, "include_prerelease": True},
        )
        _ReleaseFixture.releases = [self._release(_TAG, _PUBLISHED)]
        before = self._product_snapshot()
        _ReleaseFixture.hold = True
        _ReleaseFixture.release_check.clear()
        printed: list[str] = []
        with self._packaged(), self._api():
            url = self._start_studio(printed)
            reader = threading.Thread(target=self._get_project, args=(url,), daemon=True)
            reader.start()
            self.assertTrue(_ReleaseFixture.request_started.wait(2))
            self.assertTrue(any("Curbpack Studio at http://" in line for line in printed))
            self.assertFalse(_ReleaseFixture.release_check.is_set())
            self.assertFalse(_ReleaseFixture.answered.is_set())
            _ReleaseFixture.refuse = True
            _ReleaseFixture.release_check.set()
            self.assertTrue(_ReleaseFixture.answered.wait(2))
            reader.join(2)
            page = self._get_project(url)
            self.assertIn("the release check did not complete", page.lower())
            self.assertEqual(self._product_snapshot(), before)

    def test_rel01_r7_check_for_updates_false_makes_no_request(self):
        """REL-01 R7: check_for_updates false makes no request and shows no update dialog."""
        self._write_user(
            format_version=1,
            installation=self._installation(),
            releases={"check_for_updates": False, "include_prerelease": True},
        )
        _ReleaseFixture.releases = [self._release(_NEWER_TAG, _NEWER_PUBLISHED)]
        with self._packaged(), self._api():
            page = self._started_page(expect_request=False)
        self.assertIn(_TAG, page)
        self.assertEqual(_ReleaseFixture.requests, [])
        self.assertNotIn("<dialog", page.lower())
        self.assertNotIn("[UPDATE]", page)
        self.assertNotIn(_NEWER_TAG, page)

    def test_rel01_r9_earlier_release_is_not_offered(self):
        """REL-01 R9: a fixture published_at earlier than installation.published_at is not an update."""
        self._write_user(
            format_version=1,
            installation=self._installation(),
            releases={"check_for_updates": True, "include_prerelease": True},
        )
        _ReleaseFixture.releases = [self._release(_OLDER_TAG, _OLDER_PUBLISHED, "older")]
        with self._packaged(), self._api():
            page = self._started_page()
        self.assertIn(_TAG, page)
        self.assertNotIn(_OLDER_TAG, page)
        self.assertNotIn("[UPDATE]", page)
        self.assertEqual(_ReleaseFixture.requests, ["/repos/RI-SE/curbpack/releases"])

    def test_rel01_r10_invalid_time_offers_no_update(self):
        """REL-01 R10: an invalid installation or fixture published_at offers no update."""
        self._write_user(
            format_version=1,
            installation=self._installation(published_at="not-a-time"),
            releases={"check_for_updates": True, "include_prerelease": True},
        )
        _ReleaseFixture.releases = [self._release(_NEWER_TAG, _NEWER_PUBLISHED)]
        with self._packaged(), self._api():
            page = self._started_page()
        self.assertIn(_TAG, page)
        self.assertNotIn(_NEWER_TAG, page)
        self.assertNotIn("[UPDATE]", page)
        self.assertEqual(_ReleaseFixture.requests, ["/repos/RI-SE/curbpack/releases"])

        self._write_user(
            format_version=1,
            installation=self._installation(),
            releases={"check_for_updates": True, "include_prerelease": True},
        )
        missing = self._release(_NEWER_TAG, _NEWER_PUBLISHED)
        del missing["published_at"]
        _ReleaseFixture.releases = [missing]
        _ReleaseFixture.requests = []
        _ReleaseFixture.answered = threading.Event()
        with self._packaged(), self._api():
            page = self._started_page()
        self.assertIn(_TAG, page)
        self.assertNotIn(_NEWER_TAG, page)
        self.assertNotIn("[UPDATE]", page)
        self.assertEqual(_ReleaseFixture.requests, ["/repos/RI-SE/curbpack/releases"])

        self._write_user(
            format_version=1,
            installation=self._installation(),
            releases={"check_for_updates": True, "include_prerelease": True},
        )
        _ReleaseFixture.releases = [self._release(_NEWER_TAG, "not-a-time")]
        _ReleaseFixture.requests = []
        _ReleaseFixture.answered = threading.Event()
        with self._packaged(), self._api():
            page = self._started_page()
        self.assertIn(_TAG, page)
        self.assertNotIn(_NEWER_TAG, page)
        self.assertNotIn("[UPDATE]", page)
        self.assertEqual(_ReleaseFixture.requests, ["/repos/RI-SE/curbpack/releases"])


if __name__ == "__main__":
    unittest.main()
