"""FMT-01 load returns version 1 in memory. Save is the only write."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from checks.defaults import created_curbpack
from claims.bind import build_claim
from common.canonical import version_digest
from common.errors import ModelError
from common.jsonio import read_json, write_json
from common.signing import generate_keypair
from common.store import (
    load_claim,
    read_claim,
    read_pack,
    read_requirement,
    read_run_result,
    save_claim,
    save_pack,
    save_requirement,
    save_run_result,
)
from common.validate import read_curbpack, save_curbpack
from studio.compile.impl.report import compile_report, read_review_report, write_report
from studio.review.impl.present import same_run
from studio.review.impl.items import (
    read_remedy_report,
    read_review_items,
    read_run_files,
    save_remedy_report,
    save_review_items,
    save_run_files,
    sign_remedy_document,
)


def _requirement() -> dict:
    return {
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


def _claim() -> dict:
    return build_claim(
        claim_id="claim-a",
        requirement=_requirement(),
        source="documents",
        args={"path": "docs/a.md"},
        checks=[{"check": "exist", "args": {"paths": ["docs/a.md"]}}],
        description="The file is the evidence.",
    )


def _run_result(claim: dict) -> dict:
    return {
        "tool": "curbcheck",
        "tool_version": "0.0.1a",
        "packs": [{"id": "pack", "version": "1", "digest": "abc"}],
        "claims": [
            {
                "id": claim["id"],
                "digest": version_digest(claim),
                "status": "pass",
                "checks": [
                    {
                        "index": 0,
                        "check": "exist",
                        "args": claim["checks"][0]["args"],
                        "status": "pass",
                    }
                ],
            }
        ],
    }


class FormatLoadTest(unittest.TestCase):
    def _round_trip(self, document: dict, filename: str, read, save) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / filename
        write_json(path, document)
        before = path.read_bytes()
        loaded, read_version, current_version = read(path)
        if hasattr(loaded, "model_dump"):
            loaded = loaded.model_dump()
        self.assertEqual(loaded["format_version"], 1)
        self.assertEqual(read_version, 0)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)
        save(path, loaded)
        stored = read_json(path)
        self.assertEqual(stored.pop("format_version"), 1)
        self.assertEqual(stored, document)

    def test_unversioned_pack_loads_as_version_1_until_save(self):
        document = {"id": "pack", "name": "pack", "version": "1", "namespace": "RISE/pack", "status": "draft"}
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "pack.json"
        write_json(path, document)
        before = path.read_bytes()
        loaded, read_version, current_version = read_pack(path)
        dumped = loaded.model_dump()
        self.assertEqual(dumped["format_version"], 2)
        self.assertEqual(read_version, 0)
        self.assertEqual(current_version, 2)
        self.assertEqual(path.read_bytes(), before)
        save_pack(path.parent, dumped)
        self.assertEqual(path.read_bytes(), before)

    def test_unversioned_requirement_loads_as_version_1_until_save(self):
        document = _requirement()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "REQ-A.json"
        write_json(path, document)
        before = path.read_bytes()
        loaded, read_version, current_version = read_requirement(path)
        dumped = loaded.model_dump()
        self.assertEqual(dumped["format_version"], 1)
        self.assertEqual(read_version, 0)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)
        save_requirement(path.parent, dumped)
        self.assertEqual(path.read_bytes(), before)

    def test_unversioned_claim_loads_as_version_1_until_save(self):
        document = _claim()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "claim-a.json"
        write_json(path, document)
        before = path.read_bytes()
        loaded, read_version, current_version = read_claim(path)
        dumped = loaded.model_dump()
        self.assertEqual(dumped["format_version"], 1)
        self.assertEqual(read_version, 0)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)
        save_claim(path.parent, dumped)
        self.assertEqual(path.read_bytes(), before)

    def test_unversioned_curbpack_loads_as_version_1_until_save(self):
        document = created_curbpack()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "curbpack.json"
        write_json(path, document)
        before = path.read_bytes()
        loaded, read_version, current_version = read_curbpack(path)
        dumped = loaded.model_dump()
        self.assertEqual(dumped["format_version"], 1)
        self.assertEqual(read_version, 0)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)
        save_curbpack(path, dumped)
        self.assertEqual(path.read_bytes(), before)

    def test_unversioned_run_result_loads_as_version_1_until_save(self):
        document = _run_result(_claim())
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "run-result_20261126T080000Z.json"
        write_json(path, document)
        before = path.read_bytes()
        loaded, read_version, current_version = read_run_result(path)
        dumped = loaded.model_dump()
        self.assertEqual(dumped["format_version"], 1)
        self.assertEqual(read_version, 0)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)
        save_run_result(path, dumped)
        self.assertEqual(path.read_bytes(), before)

    def test_unversioned_review_items_load_as_version_1_until_save(self):
        document = {"items": [], "notes": "keep"}
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "review_items.json"
        write_json(path, document)
        before = path.read_bytes()
        loaded, read_version, current_version = read_review_items(path)
        dumped = loaded.model_dump()
        self.assertEqual(dumped["format_version"], 1)
        self.assertEqual(read_version, 0)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)
        save_review_items(path, dumped)
        self.assertEqual(path.read_bytes(), before)

    def test_unversioned_review_report_loads_as_version_1_and_is_not_rewritten(self):
        from studio.compile.impl.report import compile_report

        claim = _claim()
        report = compile_report(
            run_result=_run_result(claim),
            requirements=[_requirement()],
            claims=[claim],
        )
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "review-report_20261126T080000Z.json"
        write_json(path, report)
        before = path.read_bytes()
        loaded, read_version, current_version = read_review_report(path)
        dumped = loaded.model_dump()
        self.assertEqual(dumped["format_version"], 1)
        self.assertEqual(read_version, 0)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)
        write_report(path, dumped)
        self.assertEqual(path.read_bytes(), before)

    def test_unversioned_remedy_report_loads_as_version_1_and_is_not_rewritten(self):
        private, _public = generate_keypair()
        sealed = sign_remedy_document(
            [],
            name="Ada",
            private_key=private,
            at="2026-11-26T08:00:00Z",
            notes="done",
        )
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "remedy-report_20261126T080000Z.json"
        write_json(path, sealed)
        before = path.read_bytes()
        loaded, read_version, current_version = read_remedy_report(path)
        dumped = loaded.model_dump()
        self.assertEqual(dumped["format_version"], 1)
        self.assertEqual(read_version, 0)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)
        save_remedy_report(path, dumped)
        self.assertEqual(path.read_bytes(), before)

    def test_unversioned_run_files_sidecar_loads_as_version_1_until_save(self):
        self._round_trip(
            {"checks": []},
            "run-result_20261126T080000Z.files.json",
            read_run_files,
            lambda path, loaded: save_run_files(path, loaded),
        )

    def test_retired_claim_loads_as_the_current_shape_and_the_file_stays(self):
        legacy = {
            "id": "claim-old",
            "requirement_id": "REQ-A",
            "namespace": "RISE/pack",
            "pack_id": "pack",
            "requirement_digest": "recorded",
            "check": "exist",
            "args": {"paths": ["docs/a.md"]},
        }
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "claim-old.json"
        write_json(path, legacy)
        before = path.read_bytes()
        loaded = load_claim(path)
        reading, read_version, current_version = read_claim(path)
        if hasattr(reading, "model_dump"):
            reading = reading.model_dump()
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(loaded["checks"], [{"check": "exist", "args": {"paths": ["docs/a.md"]}}])
        self.assertNotIn("check", loaded)
        self.assertEqual(loaded["format_version"], 1)
        self.assertEqual(reading["format_version"], 1)
        self.assertEqual((read_version, current_version), (0, 1))
        self.assertIn("check", read_json(path))

    def test_a_version_1_file_reports_read_version_1(self):
        document = _requirement()
        document["format_version"] = 1
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "REQ-A.json"
        write_json(path, document)
        before = path.read_bytes()
        loaded, read_version, current_version = read_requirement(path)
        if hasattr(loaded, "model_dump"):
            loaded = loaded.model_dump()
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(loaded["format_version"], 1)
        self.assertEqual((read_version, current_version), (1, 1))

    def test_retired_claim_with_format_version_2_is_rejected_and_the_file_stays(self):
        legacy = {
            "id": "claim-old",
            "requirement_id": "REQ-A",
            "namespace": "RISE/pack",
            "pack_id": "pack",
            "requirement_digest": "recorded",
            "check": "exist",
            "args": {"paths": ["docs/a.md"]},
            "format_version": 2,
        }
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "claim-old.json"
        write_json(path, legacy)
        before = path.read_bytes()
        with self.assertRaises(ModelError) as caught:
            read_claim(path)
        self.assertEqual(caught.exception.field, "format_version")
        self.assertEqual(caught.exception.expected, "1, or absent")
        self.assertEqual(path.read_bytes(), before)

    def test_retired_claim_at_version_1_reports_that_read_version(self):
        legacy = {
            "id": "claim-old",
            "requirement_id": "REQ-A",
            "namespace": "RISE/pack",
            "pack_id": "pack",
            "requirement_digest": "recorded",
            "check": "exist",
            "args": {"paths": ["docs/a.md"]},
            "format_version": 1,
        }
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "claim-old.json"
        write_json(path, legacy)
        before = path.read_bytes()
        loaded, read_version, current_version = read_claim(path)
        if hasattr(loaded, "model_dump"):
            loaded = loaded.model_dump()
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(loaded["format_version"], 1)
        self.assertEqual((read_version, current_version), (1, 1))
        self.assertIn("check", read_json(path))
        self.assertNotIn("check", loaded)

    def test_an_older_review_matches_its_run_and_compile_leaves_nested_copies_unstamped(self):
        claim = _claim()
        requirement = _requirement()
        run = _run_result(claim)
        report = compile_report(run_result=run, requirements=[requirement], claims=[claim])
        self.assertNotIn("format_version", report["run_result"])
        self.assertNotIn("format_version", report["claims"][0])
        self.assertNotIn("format_version", report["requirements"][0])
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        write_json(root / "run-result.json", run)
        write_json(root / "review-report.json", report)
        loaded_run, read_version, _current = read_run_result(root / "run-result.json")
        if hasattr(loaded_run, "model_dump"):
            loaded_run = loaded_run.model_dump()
        loaded_report, report_read_version, _report_current = read_review_report(root / "review-report.json")
        if hasattr(loaded_report, "model_dump"):
            loaded_report = loaded_report.model_dump()
        self.assertEqual(read_version, 0)
        self.assertEqual(report_read_version, 0)
        self.assertEqual(loaded_run["format_version"], 1)
        self.assertNotIn("format_version", loaded_report["run_result"])
        self.assertTrue(same_run(loaded_report, loaded_run))
        versioned_claim = dict(claim)
        versioned_claim["format_version"] = 1
        before_run = (root / "run-result.json").read_bytes()
        before_report = (root / "review-report.json").read_bytes()
        with self.assertRaises(ModelError) as caught:
            compile_report(
                run_result=run,
                requirements=[requirement],
                claims=[versioned_claim],
            )
        self.assertEqual(caught.exception.field, "conditions")
        self.assertIn("Claim claim-a must be the Claim that ran", caught.exception.expected)
        self.assertEqual((root / "run-result.json").read_bytes(), before_run)
        self.assertEqual((root / "review-report.json").read_bytes(), before_report)

    def test_a_requirement_at_version_2_is_rejected_and_the_file_stays(self):
        self._rejected(_requirement(), "REQ-A.json", read_requirement, 2)

    def test_a_pack_at_version_2_loads_and_the_file_stays(self):
        document = {
            "id": "pack",
            "name": "pack",
            "version": "1",
            "namespace": "RISE/pack",
            "status": "draft",
            "format_version": 2,
            "sections": [],
        }
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "pack.json"
        write_json(path, document)
        before = path.read_bytes()
        loaded, read_version, current_version = read_pack(path)
        self.assertEqual(read_version, 2)
        self.assertEqual(current_version, 2)
        self.assertEqual(loaded.model_dump()["format_version"], 2)
        self.assertEqual(path.read_bytes(), before)

    def test_a_pack_at_version_3_is_rejected_and_the_file_stays(self):
        document = {"id": "pack", "name": "pack", "version": "1", "namespace": "RISE/pack", "status": "draft"}
        document["format_version"] = 3
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "pack.json"
        write_json(path, document)
        before = path.read_bytes()
        with self.assertRaises(ModelError) as caught:
            read_pack(path)
        self.assertEqual(caught.exception.field, "format_version")
        self.assertEqual(caught.exception.expected, "1, 2, or absent")
        self.assertEqual(path.read_bytes(), before)

    def test_a_requirement_with_a_text_version_is_rejected_and_the_file_stays(self):
        self._rejected(_requirement(), "REQ-A.json", read_requirement, "1")

    def _rejected(self, document: dict, filename: str, read, version: object) -> None:
        document = dict(document)
        document["format_version"] = version
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / filename
        write_json(path, document)
        before = path.read_bytes()
        with self.assertRaises(ModelError) as caught:
            read(path)
        self.assertEqual(caught.exception.field, "format_version")
        self.assertEqual(caught.exception.expected, "1, or absent")
        self.assertEqual(path.read_bytes(), before)
