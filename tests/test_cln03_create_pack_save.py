"""CLN-03. Saving Create Pack writes an empty pack.

CLN3-R02. The person saves a name and an adapter in the Create Pack dialog.
The product repository gains pack.json for that pack under packs_dir. That
Pack's sections lists no section. The pack id is listed in that repository's
curbpack.json. The directory contains no Requirement. The sections page for
that pack lists no section.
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


class Cln03CreatePackSaveTest(unittest.TestCase):
    def test_saving_create_pack_writes_an_empty_pack(self):
        """Given the Create Pack dialog, when the person saves a name and an
        adapter, the repository gains pack.json under packs_dir with no
        section, lists the pack id in curbpack.json, writes no Requirement,
        and the sections page lists no section.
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
            httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Workspace(root)))
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            self.addCleanup(httpd.server_close)
            self.addCleanup(httpd.shutdown)
            base = f"http://127.0.0.1:{httpd.server_address[1]}"
            dialog = _get(base + "/requirements?repo=product")
            self.assertIn("<h2>Create Pack</h2>", dialog)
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
            pack_dir = packs_dir / "house-pack" / draft_pack()["version"]
            pack_path = pack_dir / "pack.json"
            self.assertTrue(pack_path.is_file())
            stored = json.loads(pack_path.read_text(encoding="utf-8"))
            self.assertEqual(stored.get("sections"), [])
            self.assertIn("house-pack", config.get("packs") or [])
            names = sorted(path.name for path in pack_dir.iterdir())
            self.assertEqual(names, ["pack.json"])
            page = _get(base + "/requirements?document=house-pack&repo=product")
            self.assertIn("No sections yet", page)
            self.assertNotIn("<code>VII</code>", page)
            self.assertNotIn("<code>Art.1</code>", page)
