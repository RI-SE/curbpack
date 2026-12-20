"""REL-01 R8: a yesterday curbcheck stamp repeats the epic notice."""
from __future__ import annotations

import json
import os
import tempfile
import threading
import unittest
from datetime import date, timedelta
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
_NEWER_TAG = "newer-U"
_NOTICE = (
    f"[notice] A new release of curbcheck is available: {_TAG} -> {_NEWER_TAG}",
    "[notice] Update as soon as possible at https://github.com/RI-SE/curbpack/releases/latest",
    "[notice] This notice will not be repeated until tomorrow.",
)


class _ReleaseFixture(BaseHTTPRequestHandler):
    requests: list[str] = []

    def log_message(self, format, *args):
        return

    def do_GET(self):
        type(self).requests.append(self.path)
        body = json.dumps(
            [
                {
                    "tag_name": _NEWER_TAG,
                    "published_at": "2026-12-19T12:00:00Z",
                    "body": "notes",
                    "prerelease": False,
                    "draft": False,
                }
            ]
        ).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class Rel01NextDayStampTest(unittest.TestCase):
    def test_rel01_r8_yesterday_stamp_repeats_the_notice(self):
        """REL-01 R8: installed standalone curbcheck repeats the notice when the stamp is yesterday."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name) / "home"
        home.mkdir()
        workspace = Path(tmp.name) / "workspace"
        product = workspace / "product"
        product.mkdir(parents=True)
        write_json(product / "curbpack.json", created_curbpack())
        (product / "docs").mkdir()
        (product / "docs" / "a.md").write_text("ok\n", encoding="utf-8")
        install_dir = Path(tmp.name) / "bin"
        install_dir.mkdir()
        curbcheck = install_dir / "curbcheck"
        curbcheck.write_text("", encoding="utf-8")
        (install_dir / "curbpack-studio").write_text("", encoding="utf-8")
        document = json.loads(json.dumps(_USER))
        document["format_version"] = 1
        document["installation"] = {
            "tag": _TAG,
            "published_at": "2026-12-18T12:00:00Z",
            "directory": str(install_dir),
            "programs": ["curbpack-studio", "curbcheck"],
        }
        document["releases"] = {"check_for_updates": True, "include_prerelease": True}
        write_json(user_studio_file(home), document)
        stamp = home / ".curbpack" / "curbcheck-release-day"
        stamp.write_text((date.today() - timedelta(days=1)).isoformat() + "\n", encoding="utf-8")
        _ReleaseFixture.requests = []
        fixture = ThreadingHTTPServer(("127.0.0.1", 0), _ReleaseFixture)
        thread = threading.Thread(target=fixture.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(fixture.shutdown)
        self.addCleanup(fixture.server_close)
        captured = StringIO()
        with patch.dict(os.environ, {"HOME": str(home)}), patch(
            "common.paths.running_program", return_value=(True, curbcheck.resolve())
        ), patch(
            "common.releases.API_BASE", f"http://127.0.0.1:{fixture.server_address[1]}"
        ), patch("sys.stdout", captured):
            curbcheck_entry(["--repo", str(product)])
        output = captured.getvalue()
        for line in _NOTICE:
            self.assertIn(line, output)
        self.assertEqual(_ReleaseFixture.requests, ["/repos/RI-SE/curbpack/releases"])
        self.assertEqual(stamp.read_text(encoding="utf-8").strip(), date.today().isoformat())


if __name__ == "__main__":
    unittest.main()
