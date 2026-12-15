"""ARCH-02 Task 2 step 2. Remaining readers return their document classes."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from common.errors import ModelError
from common.jsonio import dump_text
from common.store import load_requirement, read_requirement
from common.validate import load_curbpack, read_curbpack
from models.pydantic import (
    CurbpackConfig,
    RemedyReport,
    Requirement,
    ReviewItems,
    ReviewReport,
)
from studio.compile.impl.report import load_report, read_review_report
from studio.review.impl.items import load_remedy_report, read_remedy_report, read_review_items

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
    "run_result": {"tool": "curbcheck", "tool_version": "0.0.1a", "packs": [], "claims": []},
    "requirements": [],
    "claims": [],
    "appendix": [],
}


def _write(directory: Path, name: str, document: dict) -> Path:
    path = directory / name
    path.write_text(dump_text(document), encoding="utf-8")
    return path


class RemainingDocumentReadersTest(unittest.TestCase):
    def _directory(self) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return Path(tmp.name)

    def test_requirement_reader(self):
        path = _write(self._directory(), "REQ-A.json", dict(REQUIREMENT))
        before = path.read_bytes()
        model, read_version, current = read_requirement(path)
        self.assertEqual(path.read_bytes(), before)
        self.assertIs(type(model), Requirement)
        self.assertEqual((read_version, current), (0, 1))
        self.assertEqual(load_requirement(path)["id"], "REQ-A")

    def test_curbpack_reader(self):
        path = _write(self._directory(), "curbpack.json", dict(CURBPACK))
        model, read_version, current = read_curbpack(path)
        self.assertIs(type(model), CurbpackConfig)
        self.assertEqual((read_version, current), (0, 1))
        self.assertEqual(load_curbpack(path)["packs"], ["pack"])

    def test_review_report_reader(self):
        path = _write(self._directory(), "review-report.json", dict(REVIEW_REPORT))
        model, read_version, current = read_review_report(path)
        self.assertIs(type(model), ReviewReport)
        self.assertEqual((read_version, current), (0, 1))
        self.assertIsInstance(load_report(path), dict)

    def test_review_items_reader(self):
        path = _write(self._directory(), "review_items.json", {"items": []})
        model, read_version, current = read_review_items(path)
        self.assertIs(type(model), ReviewItems)
        self.assertEqual((read_version, current), (0, 1))

    def test_remedy_report_reader(self):
        path = _write(self._directory(), "remedy.json", {"notes": "x"})
        model, read_version, current = read_remedy_report(path)
        self.assertIs(type(model), RemedyReport)
        self.assertEqual((read_version, current), (0, 1))
        self.assertEqual(load_remedy_report(path).get("notes"), "x")

    def test_requirement_rejections_leave_bytes(self):
        path = _write(self._directory(), "REQ-A.json", {**REQUIREMENT, "format_version": 2})
        before = path.read_bytes()
        with self.assertRaises((ModelError, ValueError)):
            read_requirement(path)
        self.assertEqual(path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
