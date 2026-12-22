"""ARCH-02 Task 2 step 1. Eight document classes load a stored dict. Callers stay.

ARCH2-R01, ARCH2-R02. One class per saved document, current version only. An absent
format_version and format_version 1 become that class. The file is not written.
A newer version, the string "1", an unknown field (when the validator is strict),
and sealed=True without signed are rejected. No caller moves.
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from common.errors import ModelError
from common.jsonio import dump_text
from models.pydantic import (
    Claim,
    CurbpackConfig,
    Pack,
    RemedyReport,
    Requirement,
    ReviewItems,
    ReviewReport,
    RunResult,
)

SIGNED = {
    "at": "2026-12-14T12:00:00Z",
    "name": "maintainer",
    "signature": "sig",
}

PACK = {
    "id": "pack",
    "name": "pack",
    "version": "1",
    "namespace": "RISE/pack",
    "status": "draft",
}

REQUIREMENT = {
    "id": "REQ-A",
    "pack_id": "pack",
    "namespace": "RISE/pack",
    "status": "draft",
    "source": {
        "framework": "CRA",
        "instrument": "Annex",
        "identifier": "VII.3",
        "language": "en",
        "url": "https://example.invalid/cra",
    },
    "references": [{"nr": 1, "locator": "VII.3", "law_text": "Assess the risk."}],
}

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

RUN_RESULT = {
    "tool": "curbcheck",
    "tool_version": "0.0.1a",
    "packs": [],
    "claims": [],
}

CURBPACK = {
    "packs": ["pack"],
    "search_hints": {},
    "packs_dir": "packs",
    "claims_dir": "claims",
    "results_dir": "results",
    "reports_dir": "reports",
    "namespace_base": "RISE",
}

REVIEW_REPORT = {
    "run_result": dict(RUN_RESULT),
    "requirements": [],
    "claims": [],
    "appendix": [],
}

DOCUMENTS = (
    ("Pack", Pack, PACK, True, True),
    ("RunResult", RunResult, RUN_RESULT, False, True),
    ("Claim", Claim, CLAIM, True, True),
    ("Requirement", Requirement, REQUIREMENT, True, True),
    ("CurbpackConfig", CurbpackConfig, CURBPACK, False, True),
    ("ReviewReport", ReviewReport, REVIEW_REPORT, True, True),
    ("RemedyReport", RemedyReport, {}, True, False),
    ("ReviewItems", ReviewItems, {"items": []}, True, False),
)


def _write(directory: Path, document: dict) -> Path:
    path = directory / "document.json"
    path.write_text(dump_text(document), encoding="utf-8")
    return path


class DocumentModelsTest(unittest.TestCase):
    def _directory(self) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return Path(tmp.name)

    def test_all_eight_classes_are_exported(self):
        names = {row[0] for row in DOCUMENTS}
        self.assertEqual(
            names,
            {
                "Pack",
                "RunResult",
                "Claim",
                "Requirement",
                "CurbpackConfig",
                "ReviewReport",
                "RemedyReport",
                "ReviewItems",
            },
        )

    def test_absent_and_version_1_become_the_same_class_and_leave_bytes(self):
        for name, cls, raw, _has_seal, _strict in DOCUMENTS:
            with self.subTest(document=name, case="absent"):
                path = _write(self._directory(), dict(raw))
                before = path.read_bytes()
                model = cls.from_file(path, sealed=False)
                self.assertEqual(path.read_bytes(), before)
                self.assertIs(type(model), cls)
                expected = 2 if name == "Pack" else 1
                self.assertEqual(model.model_dump().get("format_version"), expected)
                self.assertFalse(model.is_signed())

            with self.subTest(document=name, case="version_1"):
                document = dict(raw)
                document["format_version"] = 1
                path = _write(self._directory(), document)
                before = path.read_bytes()
                model = cls.from_file(path, sealed=False)
                self.assertEqual(path.read_bytes(), before)
                self.assertIs(type(model), cls)
                self.assertFalse(model.is_signed())

    def test_signed_block_makes_is_signed_true_without_writing(self):
        for name, cls, raw, has_seal, _strict in DOCUMENTS:
            if not has_seal:
                continue
            with self.subTest(document=name):
                document = dict(raw)
                document["signed"] = dict(SIGNED)
                path = _write(self._directory(), document)
                before = path.read_bytes()
                model = cls.from_file(path, sealed=False)
                self.assertEqual(path.read_bytes(), before)
                self.assertTrue(model.is_signed())

    def test_rejections_leave_the_bytes(self):
        for name, cls, raw, has_seal, strict in DOCUMENTS:
            newer = 3 if name == "Pack" else 2
            cases = [
                {**raw, "format_version": newer},
                {**raw, "format_version": "1"},
            ]
            if strict:
                cases.append({**raw, "not_a_field": 1})
            for document in cases:
                with self.subTest(document=name, payload=document):
                    path = _write(self._directory(), document)
                    before = path.read_bytes()
                    with self.assertRaises((ModelError, ValueError)):
                        cls.from_file(path, sealed=False)
                    self.assertEqual(path.read_bytes(), before)

            if has_seal:
                with self.subTest(document=name, payload="sealed"):
                    path = _write(self._directory(), dict(raw))
                    before = path.read_bytes()
                    with self.assertRaises((ModelError, ValueError)):
                        cls.from_file(path, sealed=True)
                    self.assertEqual(path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
