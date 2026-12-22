"""CLN-01. A pack ignores registered_sources.json.

CLN1-R01, CLN1-R03, REQ-PE-004. A matching workspace catalog row is not a
section of the pack. Opening the pack's sections page does not show section
VII, and it does not show a row whose adapter is cra-xml and whose format is
formex. The workspace file's bytes stay unchanged. formex remains the
source_format of the shipped cra-xml adapter.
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
_ADAPTER = Path("requirements/extract/adapters/cra-xml/adapter.json")


def _get(url: str) -> str:
    with urllib.request.urlopen(url, timeout=30) as response:
        return response.read().decode("utf-8")


class Cln01PackIgnoresRegisteredSourcesTest(unittest.TestCase):
    def test_matching_catalog_row_is_not_a_pack_section(self):
        """Given a catalog row for pack cra section VII, opening that pack
        does not show VII or a cra-xml / formex row, and the catalog bytes stay.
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
                    "source": {
                        "framework": "EU",
                        "instrument": "CRA",
                        "url": _CRA_URL,
                    },
                },
            )
            save_repos(
                root,
                add_repo(root, load_repos(root), name="Product", path=str(repo)),
            )
            set_open_repo(root, "product")
            httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Workspace(root)))
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            base = f"http://127.0.0.1:{httpd.server_address[1]}"
            try:
                page = _get(base + "/requirements?document=cra&repo=product")
                self.assertIn("<h1>Pack Editor</h1>", page)
                self.assertIn("Sections of <strong>CRA</strong>", page)
                self.assertIn('id="add-open"', page)
                self.assertNotIn("<code>VII</code>", page)
                self.assertNotIn('data-adapter="cra-xml"', page)
                self.assertNotIn("<code>cra-xml</code>", page)
                self.assertNotIn("formex", page)
                self.assertEqual(catalog_path.read_bytes(), before)
                self.assertEqual(list(pack_dir.glob("*.json")), [pack_dir / "pack.json"])
            finally:
                httpd.shutdown()
                httpd.server_close()

    def test_formex_stays_the_cra_xml_adapter_source_format(self):
        """formex remains the source_format of the shipped cra-xml adapter."""
        adapter = json.loads(_ADAPTER.read_text(encoding="utf-8"))
        self.assertEqual(adapter["id"], "cra-xml")
        self.assertEqual(adapter["source_format"], "formex")
