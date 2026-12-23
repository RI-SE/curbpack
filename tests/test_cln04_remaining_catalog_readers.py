"""CLN-04. Remaining production paths stop using registered_sources.json.

EP-25 decision 4. Discover, pack claims, pack export, working-copy copy,
leftover catalog identifiers, and _claims_lookup do not create, read, or
write that file. Pack and working-copy paths still work. An old catalog
file is not used to resolve CRA Annex VII or cra-xml-vii.
"""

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

from app.server import Workspace, _claims_lookup, make_handler
from common.errors import ModelError
from common.jsonio import write_json
from common.store import save_pack, save_requirement
from discovery.door import created_curbpack, set_open_repo
from discovery.repos import add_repo, load_repos, save_repos
from requirements.extract.pipeline import draft_pack
from requirements.workspace import create_extraction_copy, mark_selected

_CRA_URL = "https://publications.europa.eu/resource/celex/32024R2847"
_STAMP = "2026-10-14T080000Z"
_OLD_CATALOG = {
    "documents": [
        {
            "id": "cra-annex-vii",
            "name": "CRA Annex VII",
            "official_name": "Content of the technical documentation",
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
            "document_id": "cra-annex-vii",
        }
    ],
}


def _requirement(requirement_id: str, locator: str) -> dict:
    return {
        "id": requirement_id,
        "pack_id": "cra-xml-baseline",
        "namespace": "RISE/CRA XML",
        "status": "draft",
        "source": {
            "framework": "EU",
            "instrument": "CRA",
            "identifier": requirement_id,
            "language": "en",
            "url": _CRA_URL,
        },
        "references": [{"nr": 1, "locator": locator, "law_text": f"law for {requirement_id}"}],
    }


def _http(url: str, form: dict | None = None) -> tuple[int, str]:
    data = None if form is None else urllib.parse.urlencode(form).encode("utf-8")
    request = urllib.request.Request(url, data=data, method="GET" if form is None else "POST")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8")


class Cln04RemainingCatalogReadersTest(unittest.TestCase):
    def _fixture(self, *, packs: list[str]) -> tuple[Path, Path, Workspace, str]:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        repo = root / "product"
        pack = {
            "id": "cra-xml-baseline",
            "name": "CRA XML",
            "version": draft_pack()["version"],
            "namespace": "RISE/CRA XML",
            "status": "draft",
            "source": {"instrument": "CRA", "url": _CRA_URL},
            "sections": [{"id": "VII"}],
            "format_version": 2,
        }
        copy = create_extraction_copy(root, pack["id"], pack, at=_STAMP)
        save_requirement(copy, _requirement("REQ-COPY", "VII.9"), published=False)
        mark_selected(root, pack["id"], _STAMP)
        pack_dir = repo / "curbpack" / "packs" / pack["id"] / pack["version"]
        save_pack(pack_dir, pack)
        save_requirement(pack_dir, _requirement("REQ-A", "VII.3"), published=False)
        save_requirement(pack_dir, _requirement("REQ-REPO", "VII.1"), published=False)
        write_json(repo / "curbpack.json", created_curbpack(packs=packs))
        save_repos(root, add_repo(root, load_repos(root), name="Product", path=str(repo)))
        set_open_repo(root, "product")
        ws = Workspace(root)
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(ws))
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        return root, repo, ws, f"http://127.0.0.1:{httpd.server_address[1]}"

    def test_remaining_paths_do_not_create_or_read_the_catalog(self):
        """Given a workspace with pack and working-copy fixtures, leftover
        catalog identifiers do not create or read registered_sources.json.
        Pack Discover, pack claims, Pack Sources export, pack copy, and
        selected-copy export by pack id still work.
        """
        root, repo, ws, base = self._fixture(packs=["cra-xml-baseline"])
        catalog = root / "registered_sources.json"
        self.assertFalse(catalog.exists())

        discover = _http(base + "/discover?repo=product")[1]
        self.assertIn("cra-xml-baseline", discover)
        self.assertNotIn("CRA Annex VII", discover)
        claims = _http(base + "/discover/claims?repo=product&pack=cra-xml-baseline")[1]
        self.assertIn("REQ-A", claims)
        export = _http(base + "/requirements/export?document=cra-xml-baseline&repo=product")[1]
        self.assertIn("REQ-REPO", export)
        pack_copy = _http(base + "/requirements/copy?repo=product&pack=cra-xml-baseline")[1]
        self.assertIn("REQ-A", pack_copy)
        working = _http(base + "/requirements/copy")[1]
        self.assertIn("REQ-COPY", working)
        leftover_discover = _http(
            base + "/discover/run",
            {
                "repo_id": "product",
                "source_id": "cra-xml-vii",
                "timestamp": _STAMP,
            },
        )[1]
        leftover_claims = _http(
            base + f"/discover/claims?repo=product&source=cra-xml-vii&timestamp={_STAMP}"
        )[1]
        leftover_document = _http(base + "/requirements?document=cra-annex-vii&repo=product")[1]
        leftover_export = _http(base + "/requirements/export?document=cra-annex-vii")[1]
        with self.assertRaises(ModelError):
            _claims_lookup(
                ws,
                {
                    "repo": ["product"],
                    "source_id": ["cra-xml-vii"],
                    "timestamp": [_STAMP],
                },
            )
        self.assertNotIn("CRA Annex VII", leftover_discover)
        self.assertNotIn("CRA Annex VII", leftover_claims)
        self.assertNotIn("CRA Annex VII", leftover_document)
        self.assertNotIn("REQ-COPY", leftover_export)
        self.assertFalse(catalog.exists())

        catalog.write_text(json.dumps(_OLD_CATALOG, indent=2) + "\n", encoding="utf-8")
        before = catalog.read_bytes()
        working_old = _http(base + "/requirements/copy")[1]
        self.assertIn("REQ-COPY", working_old)
        self.assertNotIn("CRA Annex VII", working_old)
        self.assertNotIn("document=cra-annex-vii", working_old)
        leftover_document_old = _http(base + "/requirements?document=cra-annex-vii&repo=product")[1]
        leftover_export_old = _http(base + "/requirements/export?document=cra-annex-vii")[1]
        leftover_discover_old = _http(
            base + "/discover/run",
            {
                "repo_id": "product",
                "source_id": "cra-xml-vii",
                "timestamp": _STAMP,
            },
        )[1]
        leftover_claims_old = _http(
            base + f"/discover/claims?repo=product&source=cra-xml-vii&timestamp={_STAMP}"
        )[1]
        with self.assertRaises(ModelError):
            _claims_lookup(
                ws,
                {
                    "repo": ["product"],
                    "source_id": ["cra-xml-vii"],
                    "timestamp": [_STAMP],
                },
            )
        self.assertNotIn("CRA Annex VII", leftover_document_old)
        self.assertNotIn("REQ-COPY", leftover_export_old)
        self.assertNotIn("CRA Annex VII", leftover_discover_old)
        self.assertNotIn("CRA Annex VII", leftover_claims_old)
        self.assertEqual(catalog.read_bytes(), before)

        write_json(repo / "curbpack.json", created_curbpack(packs=[]))
        selected = _http(base + "/requirements/export?document=cra-xml-baseline")[1]
        self.assertIn("REQ-COPY", selected)
        self.assertIn(_STAMP, selected)
        self.assertEqual(catalog.read_bytes(), before)
