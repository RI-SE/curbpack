"""CLN-04. Add Section still belongs to the pack.

CLN4-R04. After this story, adding a section on CLN-02's empty pack goes
through the loaded Pack. Pack dirty is true. Pack save writes the section in
Pack sections on pack.json. The section is listed after reload.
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
from unittest.mock import patch

from app.server import Workspace, make_handler
from common.jsonio import write_json
from discovery.door import created_curbpack, set_open_repo
from discovery.repos import add_repo, load_repos, save_repos
from models.pydantic.pack import Pack
from requirements.extract.pipeline import draft_pack

_NIS_URL = "https://publications.europa.eu/resource/celex/32022L2555"


def _get(url: str) -> str:
    with urllib.request.urlopen(url, timeout=30) as response:
        return response.read().decode("utf-8")


def _post(url: str, form: dict) -> str:
    data = urllib.parse.urlencode(form).encode("utf-8")
    request = urllib.request.Request(url, data=data, method="POST")
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8")


class Cln04AddSectionStillPackTest(unittest.TestCase):
    def test_add_section_goes_through_the_loaded_pack(self):
        """Given CLN-02's empty pack, when a section is added, the change
        goes through the loaded Pack, dirty is true, save writes sections on
        pack.json, and reload lists the section.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "product"
            version = draft_pack()["version"]
            pack_dir = repo / "curbpack" / "packs" / "fresh-nis" / version
            pack_dir.mkdir(parents=True)
            write_json(repo / "curbpack.json", created_curbpack(packs=["fresh-nis"]))
            write_json(
                pack_dir / "pack.json",
                {
                    "id": "fresh-nis",
                    "name": "Fresh NIS",
                    "version": "0.1.0",
                    "namespace": "RISE/Fresh NIS",
                    "status": "draft",
                    "source": {
                        "framework": "EU",
                        "instrument": "NIS2",
                        "url": _NIS_URL,
                    },
                    "format_version": 1,
                },
            )
            save_repos(root, add_repo(root, load_repos(root), name="Product", path=str(repo)))
            set_open_repo(root, "product")
            httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Workspace(root)))
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            self.addCleanup(httpd.server_close)
            self.addCleanup(httpd.shutdown)
            base = f"http://127.0.0.1:{httpd.server_address[1]}"
            path = pack_dir / "pack.json"
            seen = []
            real_save = Pack.save

            def spy(pack, path=None, do_upgrade=False):
                seen.append((pack.dirty, list(pack.sections), do_upgrade, pack.upgraded))
                return real_save(pack, path, do_upgrade)

            form = {
                "document_id": "fresh-nis",
                "repo": "product",
                "adapter_id": "nis",
                "section_id": "Art.1",
                "upgrade": "1",
            }
            with patch.object(Pack, "save", spy):
                added = _post(base + "/requirements/catalog", form)
            self.assertTrue(
                any(dirty and sections == [{"id": "Art.1"}] for dirty, sections, _upgrade, _upgraded in seen)
            )
            stored = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(stored["sections"], [{"id": "Art.1"}])
            self.assertIn("<code>Art.1</code>", added)
            reloaded = _get(base + "/requirements?document=fresh-nis&repo=product")
            self.assertIn("<code>Art.1</code>", reloaded)
            catalog = root / "registered_sources.json"
            self.assertFalse(catalog.exists())
