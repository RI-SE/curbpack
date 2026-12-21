"""GEN-01 Task 8. ReviewReport is the only reader and the only writer of a review-report file.

GEN1-R01, GEN1-R02, GEN1-R03, GEN1-R04. Opening does not ask and does not write.
Without a change there is no save. A dirty upgraded save asks. format_version
is first. Review Sign saves the report through ReviewReport and keeps
review-report_*.items.json through ReviewItems.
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

from app.review_model import _remedy_reference
from app.server import Workspace, make_handler
from checks.defaults import created_curbpack
from common.canonical import version_digest
from common.errors import ModelError
from common.jsonio import dump_text, read_json, write_json
from common.signing import generate_keypair, read_signature, sign_object
from discovery.door import set_open_repo
from discovery.repos import add_repo, load_repos, save_repos
from models.pydantic import base as document_base
from models.pydantic.review_report import ReviewReport
from studio.check.check_model import _document_is_signed, _load_compared_run, _newest_signed
from studio.compile.impl.report import compile_report, load_report, read_review_report, write_report
from studio.review.impl.decision import save_report_decision, save_report_signature
from studio.review.impl.items import (
    _newest_sealed_review,
    _newest_signed as _items_newest_signed,
    latest_signed_review_items,
    save_review_items,
    sign_items_document,
)
from studio.review.model import _review_view

RUN = {
    "tool": "curbcheck",
    "tool_version": "0.0.1a",
    "packs": [{"id": "cra-baseline", "version": "0.1.0", "digest": "abc"}],
    "claims": [],
}


def _page(url: str) -> str:
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            return response.read().decode()
    except urllib.error.HTTPError as exc:
        return exc.read().decode()


def _report() -> dict:
    return compile_report(run_result=RUN, requirements=[], claims=[])


def _truncated_prefix_report(document: dict | None = None) -> str:
    rest = json.dumps(document or _report(), separators=(", ", ": "))[1:]
    return '{"format_version":' + (" " * 24) + "1, " + rest + "\n"


def _starts_with_format_version(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    stored = json.loads(text)
    stripped = text.lstrip()
    return list(stored)[:1] == ["format_version"] and (
        stripped.startswith('{"format_version"') or stripped.startswith('{\n  "format_version"')
    )


class Gen01ReviewReportTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        ReviewReport.reset_save_session()

    def _write_report(self, document: dict | None = None, *, path: Path | None = None) -> Path:
        target = path or (self.root / "review-report_20261126T080000Z.json")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(dump_text(document or _report()), encoding="utf-8")
        return target

    def _workspace(self, document: dict | None = None) -> tuple[Path, Path, Path]:
        repo = self.root / "widget"
        repo.mkdir()
        (repo / "README.md").write_text("hello\n", encoding="utf-8")
        write_json(
            repo / "curbpack.json",
            created_curbpack(
                packs=["cra-baseline"],
                packs_dir="tree/packs",
                claims_dir="kept/claims",
                results_dir="runs/out",
                reports_dir="signed/reports",
            ),
        )
        run_dir = repo / "runs" / "out" / "run-result_20261126T080000Z"
        run_dir.mkdir(parents=True)
        run_path = run_dir / "run-result.json"
        write_json(run_path, RUN)
        report_path = run_dir / "review-report_20261126T080000Z.json"
        report_path.write_text(dump_text(document or _report()), encoding="utf-8")
        save_repos(self.root, add_repo(self.root, load_repos(self.root), name="Widget", path=str(repo)))
        set_open_repo(self.root, "widget")
        return repo, run_path, report_path

    def _serve(self) -> str:
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Workspace(self.root)))
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        return f"http://127.0.0.1:{httpd.server_address[1]}"

    def _ask(self, *, upgrade: bool) -> list:
        asked = []

        def ask(dialog):
            asked.append(dialog)
            return {"upgrade": upgrade, "stop_asking": False, "revert": False}

        document_base._ASK = ask
        self.addCleanup(lambda: setattr(document_base, "_ASK", None))
        return asked

    def test_read_review_report_loads_through_review_report_and_keeps_the_path(self):
        """GEN1-R01, GEN1-R02: production review-report load goes through ReviewReport and keeps the path."""
        path = self._write_report()
        before = path.read_bytes()
        model, read_version, current_version = read_review_report(path)
        self.assertIsInstance(model, ReviewReport)
        self.assertEqual(model.load_path, path)
        self.assertFalse(model.dirty)
        self.assertTrue(model.upgraded)
        self.assertEqual(read_version, 0)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)

    def test_load_report_still_returns_a_dict_for_read_only_callers(self):
        """GEN1-R02: load_report may still return a dict. The class remains the reader."""
        path = self._write_report()
        loaded = load_report(path)
        self.assertIsInstance(loaded, dict)
        self.assertEqual(loaded["run_result"]["tool"], "curbcheck")
        self.assertNotIn("dirty", loaded)
        self.assertNotIn("upgraded", loaded)
        self.assertNotIn("load_path", loaded)
        model, _read_version, _current_version = read_review_report(path)
        self.assertIsInstance(model, ReviewReport)
        self.assertEqual(model.load_path, path)

    def test_read_review_report_searches_a_sorted_version_1_file(self):
        """GEN1-R01: read_review_report uses the compatibility search when format_version is not first."""
        document = _report()
        document["format_version"] = 1
        path = self._write_report(document)
        before = path.read_bytes()
        self.assertFalse(before.lstrip().startswith(b'{\n  "format_version"'))
        model, read_version, current_version = read_review_report(path)
        self.assertIsInstance(model, ReviewReport)
        self.assertEqual(model.load_path, path)
        self.assertFalse(model.dirty)
        self.assertFalse(model.upgraded)
        self.assertEqual(read_version, 1)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)

    def test_read_review_report_rejects_a_truncated_format_version_prefix(self):
        """GEN1-R01: read_review_report rejects a prefix that names format_version and yields no integer."""
        path = self._write_report()
        path.write_text(_truncated_prefix_report(), encoding="utf-8")
        before = path.read_bytes()
        with self.assertRaises(ModelError) as raised:
            read_review_report(path)
        self.assertEqual(raised.exception.field, "format_version")
        self.assertEqual(path.read_bytes(), before)

    def test_read_review_report_rejects_a_current_file_that_fails_review_report_fields(self):
        """GEN1-R02: ReviewReport construction is the current-version review-report validation."""
        document = _report()
        document["format_version"] = 1
        document["extra"] = 1
        path = self._write_report(document)
        before = path.read_bytes()
        with self.assertRaises(ModelError):
            read_review_report(path)
        self.assertEqual(path.read_bytes(), before)

    def test_opening_an_older_review_report_does_not_ask_or_write(self):
        """GEN1-R04: opening an older review-report file does not ask and does not write."""
        _repo, _run_path, report_path = self._workspace()
        before = report_path.read_bytes()
        asked = self._ask(upgrade=True)
        page = _page(
            self._serve()
            + "/review?repo=widget&report="
            + urllib.parse.quote(str(report_path.resolve()))
        )
        self.assertNotIn("Convert", page)
        self.assertNotIn('class="format-upgrade"', page)
        self.assertEqual(asked, [])
        self.assertEqual(report_path.read_bytes(), before)

    def test_remaining_review_report_readers_do_not_load_a_file_that_review_report_rejects(self):
        """GEN1-R01: remaining production review-report readers do not read a ReviewReport-rejected file."""
        repo, run_path, report_path = self._workspace()
        private, _public = generate_keypair()
        sealed = sign_object(_report(), name="Ada Reviewer", private_key=private, at="2026-12-21T12:00:00Z")
        report_path.write_text(_truncated_prefix_report(sealed), encoding="utf-8")
        before = report_path.read_bytes()
        with self.assertRaises(ModelError):
            load_report(report_path)
        with self.assertRaises(ModelError):
            ReviewReport.from_file(report_path)
        self.assertFalse(_document_is_signed(report_path))
        self.assertIsNone(_newest_signed(report_path.parent, "review-report.json", "review-report_*.json"))
        self.assertIsNone(_items_newest_signed(report_path.parent, "review-report.json", "review-report_*.json"))
        items_path = report_path.with_name(report_path.stem + ".items.json")
        sealed_items, _digest = sign_items_document(
            [], name="Ada Reviewer", private_key=private, at="2026-12-21T12:00:00Z"
        )
        save_review_items(items_path, sealed_items)
        self.assertIsNone(_newest_sealed_review(report_path.parent))
        self.assertEqual(
            latest_signed_review_items(
                report_path.parent,
                RUN,
                results_dir=report_path.parent.parent,
            ),
            [],
        )
        with self.assertRaises(ModelError):
            _load_compared_run(report_path)
        reference = _remedy_reference(report_path.parent, str(run_path))
        self.assertNotEqual(reference.get("reviewer"), "Ada Reviewer")
        with self.assertRaises(ModelError):
            write_report(report_path, {**_report(), "decision": "changed"})
        self.assertEqual(report_path.read_bytes(), before)
        _report_view, _items, error, *_rest = _review_view(
            Workspace(self.root),
            {"repo": ["widget"], "report": [str(report_path.resolve())]},
        )
        self.assertIn("not a readable review report", error)
        self.assertEqual(report_path.read_bytes(), before)
        base = self._serve()
        page = _page(
            base
            + "/review?repo=widget&report="
            + urllib.parse.quote(str(report_path.resolve()))
        )
        self.assertNotIn("Ada Reviewer", page)
        check = _page(base + "/check?repo=widget")
        self.assertNotIn("view=review", check)
        self.assertEqual(report_path.read_bytes(), before)
        self.assertTrue(repo.is_dir())

    def test_creating_a_review_report_writes_format_version_first(self):
        """GEN1-R03, GEN1-R04: creating a review-report file writes the newest format through ReviewReport."""
        path = self.root / "created" / "review-report_20261126T080000Z.json"
        write_report(path, _report())
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["run_result"]["tool"], "curbcheck")
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)
        self.assertNotIn("load_path", stored)

    def test_unchanged_review_report_save_does_not_write(self):
        """GEN1-R04: without a change there is no save, including an upgraded load."""
        path = self._write_report()
        before = path.read_bytes()
        loaded = load_report(path)
        write_report(path, loaded)
        self.assertEqual(path.read_bytes(), before)

    def test_dirty_upgraded_review_report_save_does_not_write_without_accept(self):
        """GEN1-R04: a dirty upgraded review-report save asks and does not write on decline."""
        path = self._write_report()
        before = path.read_bytes()
        asked = self._ask(upgrade=False)
        changed = _report()
        changed["decision"] = "I read the first run."
        write_report(path, changed)
        self.assertEqual(len(asked), 1)
        self.assertTrue(asked[0].get("recommend_upgrade"))
        self.assertTrue(asked[0].get("can_revert"))
        self.assertEqual(path.read_bytes(), before)
        asked.clear()
        save_report_decision(path, "I read the first run.")
        self.assertEqual(len(asked), 1)
        self.assertEqual(path.read_bytes(), before)
        asked.clear()
        document_base._ASK = lambda dialog: asked.append(dialog) or {
            "upgrade": True,
            "stop_asking": False,
            "revert": False,
        }
        write_report(path, changed)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["decision"], "I read the first run.")

    def test_review_sign_saves_the_report_through_review_report(self):
        """GEN1-R03, GEN1-R04: Review Sign saves the review-report file through ReviewReport."""
        _repo, _run_path, report_path = self._workspace()
        save_review_items(report_path.parent / "review_items.json", {"items": []})
        private, _public = generate_keypair()
        before = report_path.read_bytes()
        asked = self._ask(upgrade=False)
        save_report_signature(
            report_path,
            name="Ada Reviewer",
            private_key=private,
            at="2026-12-21T12:00:00Z",
            items=[],
        )
        self.assertGreaterEqual(len(asked), 1)
        self.assertEqual(report_path.read_bytes(), before)
        self.assertNotIn("signed", json.loads(report_path.read_text(encoding="utf-8")))
        self.assertFalse(report_path.with_name(report_path.stem + ".items.json").is_file())
        asked.clear()
        document_base._ASK = lambda dialog: asked.append(dialog) or {
            "upgrade": True,
            "stop_asking": False,
            "revert": False,
        }
        save_report_signature(
            report_path,
            name="Ada Reviewer",
            private_key=private,
            at="2026-12-21T12:00:00Z",
            items=[],
        )
        stored = json.loads(report_path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(report_path))
        self.assertEqual(stored["format_version"], 1)
        self.assertIn("signed", stored)
        sealed = report_path.with_name(report_path.stem + ".items.json")
        self.assertTrue(sealed.is_file())
        self.assertTrue(_starts_with_format_version(sealed))
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)

    def test_signed_converted_review_report_still_verifies(self):
        """GEN1-R04: a signed version-0 report that load converted still verifies while dirty is false."""
        private, public = generate_keypair()
        sealed = sign_object(_report(), name="Ada", private_key=private, at="2026-12-21T12:00:00Z")
        path = self._write_report(sealed)
        before = path.read_bytes()
        model, read_version, _current = read_review_report(path)
        self.assertEqual(read_version, 0)
        self.assertTrue(model.upgraded)
        self.assertFalse(model.dirty)
        self.assertTrue(model.is_signed())
        reading = read_signature(read_json(path), {"Ada": public}, what="review report")
        self.assertTrue(reading["verifiable"])
        self.assertEqual(version_digest(read_json(path)), version_digest(sealed))
        self.assertEqual(path.read_bytes(), before)
        loaded = load_report(path)
        self.assertEqual(version_digest(read_json(path)), version_digest(sealed))
        self.assertNotIn("format_version", read_json(path))
        self.assertEqual(loaded.get("run_result", {}).get("tool"), "curbcheck")

    def test_accepted_review_report_save_writes_format_version_first(self):
        """GEN1-R03: ReviewReport save writes format_version first to the kept path."""
        path = self._write_report()
        model, _read_version, _current_version = read_review_report(path)
        model.decision = "I read the first run."
        asked = self._ask(upgrade=True)
        model.save()
        self.assertEqual(len(asked), 1)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["decision"], "I read the first run.")
        self.assertFalse(model.dirty)
        self.assertFalse(model.upgraded)
