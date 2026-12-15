"""ARCH-02 Task 2 step 2. read_claim returns a Claim. Bytes stay."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from common.errors import ModelError
from common.jsonio import dump_text
from common.store import load_claim, read_claim
from models.pydantic import Claim

CLAIM = {
    "id": "claim-a",
    "requirement_id": "REQ-A",
    "namespace": "RISE/pack",
    "pack_id": "pack",
    "requirement_digest": "recorded",
    "source": "documents",
    "description": "The file is the evidence.",
    "args": {"path": "docs/a.md"},
    "checks": [{"check": "exist", "args": {"paths": ["docs/a.md"]}}],
}

SIGNED = {
    "at": "2026-12-14T12:00:00Z",
    "name": "maintainer",
    "signature": "sig",
}


def _write(directory: Path, document: dict) -> Path:
    path = directory / "claim-a.json"
    path.write_text(dump_text(document), encoding="utf-8")
    return path


class ReadClaimModelTest(unittest.TestCase):
    def _directory(self) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return Path(tmp.name)

    def test_missing_format_version_returns_claim(self):
        path = _write(self._directory(), dict(CLAIM))
        before = path.read_bytes()
        model, read_version, current_version = read_claim(path)
        self.assertEqual(path.read_bytes(), before)
        self.assertIs(type(model), Claim)
        self.assertEqual(read_version, 0)
        self.assertEqual(current_version, 1)
        self.assertFalse(model.is_signed())

    def test_signed_claim_is_signed(self):
        document = dict(CLAIM)
        document["signed"] = dict(SIGNED)
        path = _write(self._directory(), document)
        model, _r, _c = read_claim(path)
        self.assertTrue(model.is_signed())

    def test_load_claim_is_a_dict(self):
        path = _write(self._directory(), dict(CLAIM))
        loaded = load_claim(path)
        self.assertIsInstance(loaded, dict)
        self.assertEqual(loaded.get("format_version"), 1)
        self.assertEqual(loaded["id"], "claim-a")

    def test_rejections_leave_the_bytes(self):
        for document in (
            {**CLAIM, "format_version": 2},
            {**CLAIM, "format_version": "1"},
            {**CLAIM, "extra": 1},
        ):
            path = _write(self._directory(), document)
            before = path.read_bytes()
            with self.assertRaises((ModelError, ValueError)):
                read_claim(path)
            self.assertEqual(path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
