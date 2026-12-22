"""CLN-03. The control is Create Pack.

CLN3-R01. An open product repository shows the pack list. The control that
creates a pack says Create Pack. The dialog title says Create Pack. That
control does not say Add Pack Source. Edit Pack Source stays on a resolved
pack row.
"""

from __future__ import annotations

import tempfile
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from app.server import Workspace, make_handler
from common.jsonio import write_json
from discovery.door import created_curbpack, set_open_repo
from discovery.repos import add_repo, load_repos, save_repos
from requirements.extract.pipeline import draft_pack

_CRA_URL = "https://publications.europa.eu/resource/celex/32024R2847"


def _get(url: str) -> str:
    with urllib.request.urlopen(url, timeout=30) as response:
        return response.read().decode("utf-8")


class Cln03CreatePackLabelTest(unittest.TestCase):
    def test_pack_list_create_control_and_dialog_say_create_pack(self):
        """Given an open product repository, when the pack list is shown,
        the create control and the dialog title say Create Pack, that
        control does not say Add Pack Source, and a resolved row still
        says Edit Pack Source.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "product"
            version = draft_pack()["version"]
            pack_dir = repo / "curbpack" / "packs" / "house-policy" / version
            pack_dir.mkdir(parents=True)
            write_json(repo / "curbpack.json", created_curbpack(packs=["house-policy"]))
            write_json(
                pack_dir / "pack.json",
                {
                    "id": "house-policy",
                    "name": "House Policy",
                    "version": version,
                    "namespace": "RISE/House Policy",
                    "status": "draft",
                    "source": {
                        "instrument": "House Policy",
                        "url": _CRA_URL,
                    },
                    "sections": [],
                    "format_version": 2,
                },
            )
            save_repos(root, add_repo(root, load_repos(root), name="Product", path=str(repo)))
            set_open_repo(root, "product")
            httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Workspace(root)))
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            self.addCleanup(httpd.server_close)
            self.addCleanup(httpd.shutdown)
            page = _get(f"http://127.0.0.1:{httpd.server_address[1]}/requirements?repo=product")
            self.assertIn(">Create Pack</button>", page)
            self.assertIn("<h2>Create Pack</h2>", page)
            self.assertNotIn("Add Pack Source", page)
            self.assertIn(">Edit Pack Source</button>", page)
