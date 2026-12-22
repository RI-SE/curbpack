"""ARCH-02 Task 2 step 2. read_pack returns a Pack. The saved bytes stay.

ARCH2-R01, ARCH2-R02. validate_pack and Pack both run on the raw dict. load_pack
returns a plain dict via model_dump(). Callers that need a dict use load_pack or
model_dump(). No upgraded mark.
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from common.errors import ModelError
from common.jsonio import dump_text
from common.store import load_pack, read_pack
from models.pydantic import Pack

PACK = {
    "id": "pack",
    "name": "pack",
    "version": "1",
    "namespace": "RISE/pack",
    "status": "draft",
}

SIGNED = {
    "at": "2026-12-14T12:00:00Z",
    "name": "maintainer",
    "signature": "sig",
}


def _write(directory: Path, document: dict) -> Path:
    path = directory / "pack.json"
    path.write_text(dump_text(document), encoding="utf-8")
    return path


class ReadPackModelTest(unittest.TestCase):
    def _directory(self) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return Path(tmp.name)

    def test_missing_format_version_returns_pack_unsigned(self):
        path = _write(self._directory(), dict(PACK))
        before = path.read_bytes()
        model, read_version, current_version = read_pack(path)
        self.assertEqual(path.read_bytes(), before)
        self.assertIs(type(model), Pack)
        self.assertEqual(read_version, 0)
        self.assertEqual(current_version, 2)
        self.assertEqual(model.model_dump().get("format_version"), 2)
        self.assertFalse(model.is_signed())

    def test_missing_format_version_with_signed_block_is_signed(self):
        document = dict(PACK)
        document["signed"] = dict(SIGNED)
        path = _write(self._directory(), document)
        before = path.read_bytes()
        model, _read_version, _current_version = read_pack(path)
        self.assertEqual(path.read_bytes(), before)
        self.assertIs(type(model), Pack)
        self.assertTrue(model.is_signed())

    def test_format_version_1_returns_pack_without_rewriting(self):
        document = dict(PACK)
        document["format_version"] = 1
        path = _write(self._directory(), document)
        before = path.read_bytes()
        model, read_version, current_version = read_pack(path)
        self.assertEqual(path.read_bytes(), before)
        self.assertIs(type(model), Pack)
        self.assertEqual(read_version, 1)
        self.assertEqual(current_version, 2)
        self.assertFalse(model.is_signed())

    def test_load_pack_matches_the_stored_keys_as_a_dict(self):
        path = _write(self._directory(), dict(PACK))
        loaded = load_pack(path)
        self.assertIsInstance(loaded, dict)
        self.assertEqual(loaded, {**PACK, "format_version": 2, "sections": []})
        self.assertNotIn("upgraded", loaded)

    def test_rejections_leave_the_bytes(self):
        cases = [
            {**PACK, "format_version": 3},
            {**PACK, "format_version": "1"},
            {**PACK, "extra": 1},
        ]
        for document in cases:
            path = _write(self._directory(), document)
            before = path.read_bytes()
            with self.assertRaises((ModelError, ValueError)):
                read_pack(path)
            self.assertEqual(path.read_bytes(), before)
        path = _write(self._directory(), dict(PACK))
        before = path.read_bytes()
        with self.assertRaises((ModelError, ValueError)):
            read_pack(path, sealed=True)
        self.assertEqual(path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
