"""CLN-02. An empty pack has no section.

CLN2-R01, CLN2-R03. A pack directory that contains only pack.json loads with
an empty sections list. Pack convert to version 2 fills sections from the
current locator derivation: VII.3 yields VII, and Art.1 stays Art.1. Convert
writes nothing. After load, dirty is false. A Pack stored at format version 2
loads.
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from common.errors import ModelError
from common.jsonio import write_json
from models.pydantic.pack import Pack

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
