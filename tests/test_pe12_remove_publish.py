"""The legacy Publish page and its writer are gone."""

from __future__ import annotations

import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from app.server import Workspace, make_handler
from studio.pack.impl.editing import seal_pack_directory


def _open(url: str, data: dict | None = None) -> tuple[int, str, str]:
    encoded = None if data is None else urllib.parse.urlencode(data).encode("utf-8")
    method = "GET" if encoded is None else "POST"
    request = urllib.request.Request(url, data=encoded, method=method)
    try:
        with urllib.request.urlopen(request) as response:
            return response.status, response.geturl(), response.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        return error.code, error.geturl(), error.read().decode("utf-8")


class RemoveLegacyPublishTest(unittest.TestCase):
    def test_publish_routes_and_writer_are_gone(self):
        import requirements.workspace as requirements_workspace
        import studio.pack.impl.workspace as pack_workspace

        self.assertFalse(hasattr(pack_workspace, "publish_pack"))
        self.assertFalse(hasattr(pack_workspace, "list_publication_blockers"))
        self.assertFalse(hasattr(requirements_workspace, "publish_pack"))
        self.assertFalse(hasattr(requirements_workspace, "list_publication_blockers"))
        self.assertTrue(callable(seal_pack_directory))
        import importlib

        for module_name in ("app.publication_model", "requirements.ui.publication_page"):
            with self.assertRaises(ModuleNotFoundError):
                importlib.import_module(module_name)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            copy = root / "cra-xml-baseline" / "2026-10-13T090000Z"
            copy.mkdir(parents=True)
            (copy / "pack.json").write_text(
                json.dumps(
                    {
                        "id": "cra-xml-baseline",
                        "name": "CRA XML",
                        "version": "0.1.0",
                        "namespace": "RISE/cra-xml extract",
                    }
                ),
                encoding="utf-8",
            )
            httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Workspace(root)))
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            base = f"http://{httpd.server_address[0]}:{httpd.server_address[1]}"
            try:
                _status, _url, page = _open(base + "/requirements/publish")
                self.assertIn("Unknown page.", page)
                self.assertNotIn("Publish release", page)
                self.assertNotIn("Publication blockers", page)

                for path in ("/requirements/publish", "/requirements/seal"):
                    status, _posted, body = _open(base + path, {"version": "0.1.0"})
                    self.assertEqual(status, 400, body)
                    self.assertIn("a known action", body)
                    self.assertNotIn("Publish release", body)

                status, landed, selected = _open(
                    base + "/requirements/select",
                    {
                        "adapter_id": "cra-xml",
                        "timestamp": "2026-10-13T090000Z",
                        "next": "publish",
                    },
                )
                self.assertNotIn("/requirements/publish", landed)
                self.assertNotIn("Publish release", selected)
                self.assertEqual(status, 200, selected)
            finally:
                httpd.shutdown()
                httpd.server_close()


if __name__ == "__main__":
    unittest.main()
