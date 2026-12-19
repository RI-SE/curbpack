"""REL-02: installed standalone curbcheck warns and never installs."""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from checks.__main__ import main as curbcheck_entry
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
_NOTICE = (
    f"[notice] A new release of curbcheck is available: {_TAG} -> {_NEWER_TAG}",
    "[notice] Update as soon as possible at https://github.com/RI-SE/curbpack/releases/latest",
    "[notice] This notice will not be repeated until tomorrow.",
)


class _ReleaseFixture(BaseHTTPRequestHandler):
    releases: list[dict] = []
    requests: list[str] = []

    def log_message(self, format, *args):
        return

    def do_GET(self):
        type(self).requests.append(self.path)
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


class Rel02CurbcheckNoInstallTest(unittest.TestCase):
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
        self.install_dir = Path(self.tmp.name) / "bin"
        self.install_dir.mkdir()
        self.studio = self.install_dir / "curbpack-studio"
        self.studio.write_text("studio-bytes\n", encoding="utf-8")
        self.curbcheck = self.install_dir / "curbcheck"
        self.curbcheck.write_text("curbcheck-bytes\n", encoding="utf-8")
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
        self.fixture = ThreadingHTTPServer(("127.0.0.1", 0), _ReleaseFixture)
        self.fixture_thread = threading.Thread(target=self.fixture.serve_forever, daemon=True)
        self.fixture_thread.start()
        self.addCleanup(self.fixture.shutdown)
        self.addCleanup(self.fixture.server_close)
        self.api_base = f"http://127.0.0.1:{self.fixture.server_address[1]}"
        self.updater_calls: list[str] = []
        self.studio_starts: list[str] = []

    def _write_user(self) -> Path:
        document = json.loads(json.dumps(_USER))
        document.update(
            format_version=1,
            installation={
                "tag": _TAG,
                "published_at": _PUBLISHED,
                "directory": str(self.install_dir),
                "programs": ["curbpack-studio", "curbcheck"],
            },
            releases={"check_for_updates": True, "include_prerelease": True},
        )
        path = user_studio_file(self.home)
        write_json(path, document)
        return path

    def _install_snapshot(self) -> dict[str, str]:
        files = {}
        for path in sorted(self.install_dir.rglob("*")):
            if path.is_file():
                files[str(path.relative_to(self.install_dir))] = path.read_text(encoding="utf-8")
        return files

    def _record_studio_start(self, args) -> None:
        if isinstance(args, (str, bytes, os.PathLike)):
            argv = [os.fspath(args)]
        else:
            argv = [os.fspath(item) for item in args]
        if not argv:
            return
        try:
            started = Path(argv[0]).resolve()
        except OSError:
            return
        if started == self.studio.resolve():
            self.studio_starts.append(str(started))
            return
        if started.is_file():
            try:
                payload = started.read_text(encoding="utf-8")
            except OSError:
                return
            if payload == "studio-bytes\n" and started != self.studio.resolve():
                self.studio_starts.append(str(started))

    def _patch_process_starts(self):
        real_popen = subprocess.Popen
        real_run = subprocess.run

        def popen(args, *pargs, **kwargs):
            self._record_studio_start(args)
            return real_popen(args, *pargs, **kwargs)

        def run(args, *pargs, **kwargs):
            self._record_studio_start(args)
            return real_run(args, *pargs, **kwargs)

        popen_patch = patch("subprocess.Popen", side_effect=popen)
        run_patch = patch("subprocess.run", side_effect=run)
        popen_patch.start()
        run_patch.start()
        self.addCleanup(popen_patch.stop)
        self.addCleanup(run_patch.stop)

    def _patch_updater_if_present(self):
        try:
            from app import updater
        except ImportError:
            return
        for name in (
            "copy_running_studio",
            "start_updater_copy",
            "fetch_sys05_installer",
            "run_sys05_install",
            "restart_studio",
        ):
            if hasattr(updater, name):
                patcher = patch.object(
                    updater,
                    name,
                    side_effect=lambda *args, _name=name, **kwargs: self.updater_calls.append(_name),
                )
                patcher.start()
                self.addCleanup(patcher.stop)

    def test_rel02_r7_standalone_curbcheck_warns_and_does_not_install(self):
        """REL-02 R7: installed standalone curbcheck warns and does not install, restart, or start the updater copy."""
        user = self._write_user()
        before_user = user.read_text(encoding="utf-8")
        before_install = self._install_snapshot()
        captured = StringIO()
        self._patch_process_starts()
        self._patch_updater_if_present()
        with patch("common.paths.running_program", return_value=(True, self.curbcheck.resolve())), patch(
            "common.releases.API_BASE", self.api_base
        ), patch("sys.stdout", captured):
            curbcheck_entry(["--repo", str(self.product)])
        output = captured.getvalue()
        for line in _NOTICE:
            self.assertIn(line, output)
        self.assertNotIn("[UPDATE]", output)
        self.assertEqual(self.studio_starts, [], "standalone curbcheck restarts Studio")
        self.assertEqual(self.updater_calls, [], "standalone curbcheck starts an install, restarts Studio, or starts the updater copy")
        self.assertEqual(user.read_text(encoding="utf-8"), before_user)
        self.assertEqual(self._install_snapshot(), before_install)
        self.assertEqual(self.studio.read_text(encoding="utf-8"), "studio-bytes\n")
        self.assertEqual(self.curbcheck.read_text(encoding="utf-8"), "curbcheck-bytes\n")
