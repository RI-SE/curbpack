"""CLN-02. An empty pack has no section.

CLN2-R01, CLN2-R02, CLN2-R03, CLN2-R04. A pack directory that contains only
pack.json loads with an empty sections list. The sections page reads that
loaded Pack. Add Section changes Pack sections and sets dirty. Pack save
writes sections at format version 2. Pack convert to version 2 fills sections
from the current locator derivation: VII.3 yields VII, and Art.1 stays Art.1.
Convert writes nothing. After load, dirty is false. A Pack stored at format
version 2 loads.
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
from common.errors import ModelError
from common.jsonio import write_json
from discovery.door import created_curbpack, set_open_repo
from discovery.repos import add_repo, load_repos, save_repos
from models.pydantic.pack import Pack
from requirements.extract.pipeline import draft_pack

_CRA_URL = "https://publications.europa.eu/resource/celex/32024R2847"
_NIS_URL = "https://publications.europa.eu/resource/celex/32022L2555"


def _pack(*, pack_id: str, name: str, url: str, instrument: str) -> dict:
    return {
        "id": pack_id,
        "name": name,
        "version": "0.1.0",
        "namespace": f"RISE/{name}",
        "status": "draft",
        "source": {"framework": "EU", "instrument": instrument, "url": url},
    }


def _requirement(*, pack_id: str, name: str, locator: str, req_id: str) -> dict:
    return {
        "id": req_id,
        "pack_id": pack_id,
        "namespace": f"RISE/{name}",
        "status": "draft",
        "source": {
            "framework": "EU",
            "instrument": name,
            "identifier": req_id,
            "language": "en",
            "url": "https://example.invalid/source",
        },
        "references": [{"nr": 1, "locator": locator, "law_text": "Assess the risk."}],
    }


class Cln02PackSectionsLoadTest(unittest.TestCase):
    def _directory(self) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return Path(tmp.name)

    def test_only_pack_json_loads_with_no_section(self):
        """Given a pack directory that contains only pack.json, Pack load
        fills sections with no section. dirty is false. The file stays.
        """
        root = self._directory()
        path = root / "pack.json"
        write_json(path, _pack(pack_id="fresh-nis", name="Fresh NIS", url=_NIS_URL, instrument="NIS2"))
        before = path.read_bytes()
        pack = Pack.from_file(path)
        self.assertEqual(pack.sections, [])
        self.assertFalse(pack.dirty)
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(list(root.glob("*.json")), [path])

    def test_older_pack_convert_fills_vii_from_locator_vii_3(self):
        """Given a pack stored without sections and a Requirement whose
        locator is VII.3, Pack load sets sections from the current locator
        derivation. VII.3 yields VII. dirty is false. The files stay.
        """
        root = self._directory()
        pack_path = root / "pack.json"
        req_path = root / "CRA-VII.json"
        document = _pack(pack_id="cra", name="CRA", url=_CRA_URL, instrument="CRA")
        document["format_version"] = 1
        write_json(pack_path, document)
        write_json(
            req_path,
            _requirement(pack_id="cra", name="CRA", locator="VII.3", req_id="CRA-VII"),
        )
        pack_before = pack_path.read_bytes()
        req_before = req_path.read_bytes()
        pack = Pack.from_file(pack_path)
        self.assertEqual(pack.sections, [{"id": "VII"}])
        self.assertEqual(pack.format_version, 2)
        self.assertTrue(pack.upgraded)
        self.assertFalse(pack.dirty)
        self.assertEqual(pack_path.read_bytes(), pack_before)
        self.assertEqual(req_path.read_bytes(), req_before)

    def test_older_pack_convert_keeps_art_1(self):
        """Given a NIS pack whose Requirement locator is Art.1, convert keeps
        section Art.1.
        """
        root = self._directory()
        pack_path = root / "pack.json"
        write_json(
            pack_path,
            _pack(pack_id="kept-nis", name="Kept NIS", url=_NIS_URL, instrument="NIS2"),
        )
        write_json(
            root / "NIS-ART1.json",
            _requirement(pack_id="kept-nis", name="Kept NIS", locator="Art.1", req_id="NIS-ART1"),
        )
        pack = Pack.from_file(pack_path)
        self.assertEqual(pack.sections, [{"id": "Art.1"}])
        self.assertFalse(pack.dirty)

    def test_pack_at_format_version_2_loads(self):
        """Given a Pack stored at format version 2 with sections, Pack load
        accepts that file and keeps the stored sections.
        """
        root = self._directory()
        path = root / "pack.json"
        document = _pack(pack_id="fresh-nis", name="Fresh NIS", url=_NIS_URL, instrument="NIS2")
        document["format_version"] = 2
        document["sections"] = [{"id": "Art.1"}]
        write_json(path, document)
        before = path.read_bytes()
        pack = Pack.from_file(path)
        self.assertEqual(pack.sections, [{"id": "Art.1"}])
        self.assertEqual(pack.format_version, 2)
        self.assertFalse(pack.upgraded)
        self.assertFalse(pack.dirty)
        self.assertEqual(path.read_bytes(), before)

    def test_requirement_at_format_version_2_stays_rejected(self):
        """A Requirement stored at format version 2 is still rejected."""
        from models.pydantic.requirement import Requirement

        root = self._directory()
        path = root / "REQ-A.json"
        document = _requirement(pack_id="cra", name="CRA", locator="VII.3", req_id="REQ-A")
        document["format_version"] = 2
        write_json(path, document)
        before = path.read_bytes()
        with self.assertRaises(ModelError) as raised:
            Requirement.from_file(path)
        self.assertEqual(raised.exception.field, "format_version")
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["format_version"], 2)


def _get(url: str) -> str:
    with urllib.request.urlopen(url, timeout=30) as response:
        return response.read().decode("utf-8")


def _post(url: str, form: dict) -> str:
    data = urllib.parse.urlencode(form).encode("utf-8")
    request = urllib.request.Request(url, data=data)
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8")


class Cln02PackSectionsPageTest(unittest.TestCase):
    def _serve_pack(self, pack_document: dict, *, pack_id: str = "fresh-nis"):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        repo = root / "product"
        version = draft_pack()["version"]
        pack_dir = repo / "curbpack" / "packs" / pack_id / version
        pack_dir.mkdir(parents=True)
        write_json(repo / "curbpack.json", created_curbpack(packs=[pack_id]))
        write_json(pack_dir / "pack.json", pack_document)
        save_repos(root, add_repo(root, load_repos(root), name="Product", path=str(repo)))
        set_open_repo(root, "product")
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Workspace(root)))
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        base = f"http://127.0.0.1:{httpd.server_address[1]}"
        return root, pack_dir, base

    def test_empty_pack_page_lists_no_section(self):
        """Given a pack directory that contains only pack.json, opening the
        sections page lists no section, offers Add Section, and does not
        offer Extract. Pack load has filled sections.
        """
        document = _pack(pack_id="fresh-nis", name="Fresh NIS", url=_NIS_URL, instrument="NIS2")
        document["format_version"] = 1
        _root, pack_dir, base = self._serve_pack(document)
        pack = Pack.from_file(pack_dir / "pack.json")
        self.assertEqual(pack.sections, [])
        page = _get(base + "/requirements?document=fresh-nis&repo=product")
        self.assertIn('id="add-open"', page)
        self.assertIn("No sections yet", page)
        self.assertNotIn(">Extract</button>", page)
        self.assertNotIn("<code>Art.1</code>", page)

    def test_add_section_dirties_pack_and_save_writes_version_2(self):
        """Given that empty pack, Add Section goes through the loaded Pack,
        sets dirty, writes sections at format version 2, and a reload still
        lists the section with Extract offered.
        """
        document = _pack(pack_id="fresh-nis", name="Fresh NIS", url=_NIS_URL, instrument="NIS2")
        document["format_version"] = 1
        root, pack_dir, base = self._serve_pack(document)
        path = pack_dir / "pack.json"
        before = path.read_bytes()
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
        }
        with patch.object(Pack, "save", spy):
            asked = _post(base + "/requirements/catalog", form)
        self.assertIn("Save in the current format", asked)
        self.assertEqual(path.read_bytes(), before)
        self.assertTrue(seen == [] or all(item[0] for item in seen))
        form["upgrade"] = "0"
        declined = _post(base + "/requirements/catalog", form)
        self.assertEqual(path.read_bytes(), before)
        form["upgrade"] = "1"
        with patch.object(Pack, "save", spy):
            added = _post(base + "/requirements/catalog", form)
        self.assertTrue(any(dirty and sections == [{"id": "Art.1"}] for dirty, sections, _upgrade, _upgraded in seen))
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(stored["format_version"], 2)
        self.assertEqual(stored["sections"], [{"id": "Art.1"}])
        self.assertIn("<code>Art.1</code>", added)
        self.assertIn(">Extract</button>", added)
        reloaded = _get(base + "/requirements?document=fresh-nis&repo=product")
        self.assertIn("<code>Art.1</code>", reloaded)
        self.assertIn(">Extract</button>", reloaded)
        catalog = root / "registered_sources.json"
        if catalog.is_file():
            rows = json.loads(catalog.read_text(encoding="utf-8")).get("sources") or []
            self.assertFalse(any(row.get("document_id") == "fresh-nis" for row in rows if isinstance(row, dict)))

    def test_page_lists_loaded_pack_sections_not_locators(self):
        """Given a loaded Pack whose sections list VII, the page lists VII
        even when no Requirement file is present.
        """
        document = _pack(pack_id="cra", name="CRA", url=_CRA_URL, instrument="CRA")
        document["format_version"] = 2
        document["sections"] = [{"id": "VII"}]
        _root, pack_dir, base = self._serve_pack(document, pack_id="cra")
        pack = Pack.from_file(pack_dir / "pack.json")
        self.assertEqual(pack.sections, [{"id": "VII"}])
        page = _get(base + "/requirements?document=cra&repo=product")
        self.assertIn("<code>VII</code>", page)
        self.assertIn(">Extract</button>", page)
