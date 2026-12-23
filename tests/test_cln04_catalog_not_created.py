"""CLN-04. The workspace catalog file is not created.

CLN4-R01. A Studio workspace with no registered_sources.json opens the pack
list, creates a pack, and adds a section. The file is not created. The seeded
rows CRA Annex VII and NIS2 Article 21 are not written.
"""

from __future__ import annotations

import json
import tempfile
import threading
import unittest
import urllib.parse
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


def _post(url: str, form: dict) -> str:
    data = urllib.parse.urlencode(form).encode("utf-8")
    request = urllib.request.Request(url, data=data, method="POST")
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8")


class Cln04CatalogNotCreatedTest(unittest.TestCase):
    def test_pack_list_create_pack_and_add_section_do_not_create_the_file(self):
        """Given a workspace with no registered_sources.json, when the pack
        list is opened, a pack is created, and a section is added, the file
        is not created and CRA Annex VII and NIS2 Article 21 are not written.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "product"
            repo.mkdir()
            document = created_curbpack(packs=[])
            document["format_version"] = 1
            write_json(repo / "curbpack.json", document)
            save_repos(root, add_repo(root, load_repos(root), name="Product", path=str(repo)))
            set_open_repo(root, "product")
            catalog = root / "registered_sources.json"
            self.assertFalse(catalog.exists())
            httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Workspace(root)))
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            self.addCleanup(httpd.server_close)
            self.addCleanup(httpd.shutdown)
            base = f"http://127.0.0.1:{httpd.server_address[1]}"
            pack_list = _get(base + "/requirements?repo=product")
            self.assertIn(">Create Pack</button>", pack_list)
            _post(
                base + "/requirements/documents",
                {
                    "repo": "product",
                    "adapter_id": "cra-xml",
                    "name": "House Pack",
                    "official_name": "House Pack",
                    "url": _CRA_URL,
                },
            )
            config = json.loads((repo / "curbpack.json").read_text(encoding="utf-8"))
            packs_dir = repo / str(config.get("packs_dir") or "curbpack/packs")
            pack_path = packs_dir / "house-pack" / draft_pack()["version"] / "pack.json"
            self.assertTrue(pack_path.is_file())
            added = _post(
                base + "/requirements/catalog",
                {
                    "document_id": "house-pack",
                    "repo": "product",
                    "adapter_id": "cra-xml",
                    "section_id": "VII",
                },
            )
            self.assertIn("<code>VII</code>", added)
            self.assertFalse(catalog.exists())
            if catalog.is_file():
                written = catalog.read_text(encoding="utf-8")
                self.assertNotIn("CRA Annex VII", written)
                self.assertNotIn("NIS2 Article 21", written)
