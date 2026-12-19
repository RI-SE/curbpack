"""REL-01: a source start, a checker command, and standalone curbcheck."""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
import threading
import time
import unittest
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from app.__main__ import main as studio_entry
from app.server import serve
from checks.__main__ import main as curbcheck_entry
from checks.defaults import created_curbpack
from common.jsonio import write_json
from discovery.studio import user_studio_file

_ROOT = Path(__file__).resolve().parents[1]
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
_NOTICE = (
    f"[notice] A new release of curbcheck is available: {_TAG} -> {_NEWER_TAG}",
    "[notice] Update as soon as possible at https://github.com/RI-SE/curbpack/releases/latest",
    "[notice] This notice will not be repeated until tomorrow.",
)


class _ReleaseFixture(BaseHTTPRequestHandler):
    releases: list[dict] = []
    requests: list[str] = []
    refuse = False

    def log_message(self, format, *args):
        return

    def do_GET(self):
        type(self).requests.append(self.path)
        if type(self).refuse:
            self.send_response(503)
            self.end_headers()
            return
        if self.path == "/repos/RI-SE/curbpack/releases":
            body = json.dumps(type(self).releases).encode("utf-8")
        elif self.path == "/repos/RI-SE/curbpack/releases/latest":
            latest = type(self).releases[0] if type(self).releases else {}
            body = json.dumps(latest).encode("utf-8")
        else:
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class Rel01SourceAndCurbcheckTest(unittest.TestCase):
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
        (self.product / "docs").mkdir()
        (self.product / "docs" / "a.md").write_text("ok\n", encoding="utf-8")
        self.install_dir = Path(self.tmp.name) / "bin"
        self.install_dir.mkdir()
        self.studio = self.install_dir / "curbpack-studio"
        self.studio.write_text("", encoding="utf-8")
        self.curbcheck = self.install_dir / "curbcheck"
        self.curbcheck.write_text("", encoding="utf-8")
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
        _ReleaseFixture.refuse = False
        self.fixture = ThreadingHTTPServer(("127.0.0.1", 0), _ReleaseFixture)
        self.fixture_thread = threading.Thread(target=self.fixture.serve_forever, daemon=True)
        self.fixture_thread.start()
        self.addCleanup(self.fixture.shutdown)
        self.addCleanup(self.fixture.server_close)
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

    def _packaged(self, executable: Path):
        return patch("common.paths.running_program", return_value=(True, executable.resolve()))

    def _api(self):
        return patch("common.releases.API_BASE", self.api_base)

    def _commit(self) -> str:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=_ROOT, text=True
        ).strip()

    def _stamp_names(self) -> set[str]:
        folder = self.home / ".curbpack"
        if not folder.is_dir():
            return set()
        return {path.name for path in folder.iterdir() if path.name != "curbpack-studio.json"}

    def _install_snapshot(self) -> dict[str, str]:
        files = {}
        for path in sorted(self.install_dir.rglob("*")):
            if path.is_file():
                files[str(path.relative_to(self.install_dir))] = path.read_text(encoding="utf-8")
        return files

    def _start_studio(self) -> str:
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
        for _ in range(100):
            for line in printed:
                if "Curbpack Studio at http://" in line:
                    return line.split("Curbpack Studio at ", 1)[1].strip()
            time.sleep(0.01)
        self.fail("Studio did not print the local URL")

    def _get_project(self, url: str) -> str:
        with urllib.request.urlopen(url.rstrip("/") + "/project") as response:
            return response.read().decode("utf-8")

    def _run_curbcheck(self) -> str:
        captured = StringIO()
        with patch("sys.stdout", captured):
            curbcheck_entry(["--repo", str(self.product)])
        return captured.getvalue()

    def test_rel01_r3_source_start_names_the_checkout_commit(self):
        """REL-01 R3: a source start says it is a source checkout and names commit C."""
        self._write_user(
            format_version=1,
            installation=self._installation(),
            releases={"check_for_updates": True, "include_prerelease": True},
        )
        commit = self._commit()
        with self._api():
            page = self._get_project(self._start_studio())
        self.assertIn("source checkout", page.lower())
        self.assertIn(commit, page)
        self.assertNotIn("[UPDATE]", page)
        self.assertNotIn(str(self.install_dir), page)
        self.assertEqual(_ReleaseFixture.requests, [])

    def test_rel01_r6_studio_file_started_as_checker_makes_no_request(self):
        """REL-01 R6: the packaged Studio file started as curbcheck-exist makes no request."""
        self._write_user(
            format_version=1,
            installation=self._installation(),
            releases={"check_for_updates": True, "include_prerelease": True},
        )
        captured = StringIO()
        with self._packaged(self.studio), self._api(), patch("sys.stdout", captured):
            studio_entry(
                [
                    "curbcheck-exist",
                    "exist",
                    "--repo",
                    str(self.product),
                    "--args",
                    json.dumps({"paths": ["docs/a.md"]}),
                ]
            )
        self.assertIn('"status"', captured.getvalue())
        self.assertEqual(_ReleaseFixture.requests, [])

    def test_rel01_r8_installed_standalone_curbcheck_warns_and_stamps_the_day(self):
        """REL-01 R8: installed standalone curbcheck prints the epic notice and stamps the day."""
        self._write_user(
            format_version=1,
            installation=self._installation(),
            releases={"check_for_updates": True, "include_prerelease": True},
        )
        before = self._stamp_names()
        installed = self._install_snapshot()
        with self._packaged(self.curbcheck), self._api():
            first = self._run_curbcheck()
            stamped = self._stamp_names()
            requests_after_first = list(_ReleaseFixture.requests)
            second = self._run_curbcheck()
        for line in _NOTICE:
            self.assertIn(line, first)
        self.assertNotIn("[UPDATE]", first)
        self.assertTrue(stamped - before)
        self.assertEqual(self._stamp_names(), stamped)
        for line in _NOTICE:
            self.assertNotIn(line, second)
        self.assertEqual(requests_after_first, ["/repos/RI-SE/curbpack/releases"])
        self.assertEqual(_ReleaseFixture.requests, requests_after_first)
        self.assertEqual(self._install_snapshot(), installed)
        folder = self.home / ".curbpack"
        for name in stamped - before:
            (folder / name).unlink()
        _ReleaseFixture.requests = []
        with self._packaged(self.curbcheck), self._api():
            third = self._run_curbcheck()
        for line in _NOTICE:
            self.assertIn(line, third)
        self.assertEqual(_ReleaseFixture.requests, ["/repos/RI-SE/curbpack/releases"])

    def test_rel01_r8_failed_read_writes_nothing(self):
        """REL-01 R8: a failed standalone read writes nothing."""
        self._write_user(
            format_version=1,
            installation=self._installation(),
            releases={"check_for_updates": True, "include_prerelease": True},
        )
        _ReleaseFixture.refuse = True
        before = self._stamp_names()
        installed = self._install_snapshot()
        with self._packaged(self.curbcheck), self._api():
            output = self._run_curbcheck()
        self.assertEqual(_ReleaseFixture.requests, ["/repos/RI-SE/curbpack/releases"])
        self.assertEqual(self._stamp_names(), before)
        self.assertEqual(self._install_snapshot(), installed)
        for line in _NOTICE:
            self.assertNotIn(line, output)

    def test_rel01_r8_uninstalled_standalone_curbcheck_makes_no_request(self):
        """REL-01 R8: an uninstalled standalone curbcheck makes no request."""
        self._write_user(
            format_version=1,
            installation=self._installation(),
            releases={"check_for_updates": True, "include_prerelease": True},
        )
        with self._api():
            output = self._run_curbcheck()
        self.assertEqual(_ReleaseFixture.requests, [])
        for line in _NOTICE:
            self.assertNotIn(line, output)

        other = Path(self.tmp.name) / "other"
        other.mkdir()
        stray = other / "curbcheck"
        stray.write_text("", encoding="utf-8")
        _ReleaseFixture.requests = []
        with self._packaged(stray), self._api():
            output = self._run_curbcheck()
        self.assertEqual(_ReleaseFixture.requests, [])
        for line in _NOTICE:
            self.assertNotIn(line, output)

    def test_rel01_r7_standalone_check_for_updates_false_makes_no_request(self):
        """REL-01 R7: installed standalone curbcheck with check_for_updates false makes no request."""
        self._write_user(
            format_version=1,
            installation=self._installation(),
            releases={"check_for_updates": False, "include_prerelease": True},
        )
        with self._packaged(self.curbcheck), self._api():
            output = self._run_curbcheck()
        self.assertEqual(_ReleaseFixture.requests, [])
        for line in _NOTICE:
            self.assertNotIn(line, output)


if __name__ == "__main__":
    unittest.main()
