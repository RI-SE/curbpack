"""CLN-04. An old catalog file is not read as pack sections and is not written.

CLN4-R02. A workspace still has registered_sources.json with a document_id
that matches a pack id. Opening that pack's sections page does not show those
rows as sections of the pack. Studio does not write the file.
"""

from __future__ import annotations

import json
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


class Cln04OldCatalogNotWrittenTest(unittest.TestCase):
    def test_matching_catalog_row_is_not_a_section_and_the_file_is_not_written(self):
        """Given an old catalog whose document_id matches pack cra, when that
        pack's sections page is opened, the matching row is not a section and
        Studio does not write the file.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            catalog_path = root / "registered_sources.json"
            catalog_path.write_text(
                json.dumps(
                    {
                        "documents": [
                            {
                                "id": "cra",
                                "name": "CRA",
                                "official_name": "Cyber Resilience Act",
                                "url": _CRA_URL,
                                "adapter_id": "cra-xml",
                            }
                        ],
                        "sources": [
                            {
                                "id": "cra-xml-vii",
                                "name": "CRA Annex VII",
                                "official_name": "Content of the technical documentation",
                                "url": _CRA_URL,
                                "adapter_id": "cra-xml",
                                "section_id": "VII",
                                "document_id": "cra",
                            }
                        ],
                    },
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
            before = catalog_path.read_bytes()
            repo = root / "product"
            version = draft_pack()["version"]
            pack_dir = repo / "curbpack" / "packs" / "cra" / version
            pack_dir.mkdir(parents=True)
            write_json(repo / "curbpack.json", created_curbpack(packs=["cra"]))
            write_json(
                pack_dir / "pack.json",
                {
                    "id": "cra",
                    "name": "CRA",
                    "version": version,
                    "namespace": "RISE/CRA",
                    "status": "draft",
                    "source": {
                        "instrument": "CRA",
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
            page = _get(
                f"http://127.0.0.1:{httpd.server_address[1]}/requirements?document=cra&repo=product"
            )
            self.assertNotIn("<code>VII</code>", page)
            self.assertNotIn("CRA Annex VII", page)
            self.assertEqual(catalog_path.read_bytes(), before)
