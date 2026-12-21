"""GEN-01 Task 9. RemedyReport is the only reader and the only writer of a remedy-report file.

GEN1-R01, GEN1-R02, GEN1-R03, GEN1-R04. Opening does not ask and does not write.
Without a change there is no save. A dirty upgraded save asks. format_version
is first. Sign Off saves the remedy report through RemedyReport and keeps
remedy_locked on review_items.json.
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

from app.server import Workspace, make_handler
from checks.defaults import created_curbpack
from common.canonical import version_digest
from common.errors import ModelError
from common.jsonio import dump_text, read_json, write_json
from common.signing import generate_keypair, read_signature
from discovery.door import set_open_repo
from discovery.repos import add_repo, load_repos, save_repos
from models.pydantic import base as document_base
from models.pydantic.remedy_report import RemedyReport
from studio.check.check_model import _document_is_signed, _remedy_full_check_counts
from studio.review.impl.items import (
    _newest_signed,
    active_remedy_report,
    latest_signed_remedy,
    load_remedy_report,
    read_remedy_report,
    remedy_bundle,
    remediation_is_sealed,
    save_remedy_report,
    sign_remedy_document,
)

RUN = {
    "tool": "curbcheck",
    "tool_version": "0.0.1a",
    "packs": [{"id": "cra-baseline", "version": "0.1.0", "digest": "abc"}],
    "claims": [],
}
ITEM = {
    "key": {"claim_id": "claim-old", "check_digest": "aa"},
    "decision": "must_fix",
}


def _page(url: str) -> str:
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            return response.read().decode()
    except urllib.error.HTTPError as exc:
        return exc.read().decode()


def _sealed(notes: str = "done") -> dict:
    private, _public = generate_keypair()
    sealed = sign_remedy_document(
        [dict(ITEM)],
        name="Ada",
        private_key=private,
        at="2026-12-21T12:00:00Z",
        notes=notes,
        full_checks=["run-result_20261221T120000Z"],
    )
    payload = {key: value for key, value in sealed.items() if key != "signed"}
    payload["aaa"] = "kept"
    from common.signing import sign_object

    return sign_object(payload, name="Ada", private_key=private, at="2026-12-21T12:00:00Z")


def _truncated_prefix_remedy(document: dict | None = None) -> str:
    rest = json.dumps(document or _sealed(), separators=(", ", ": "))[1:]
    return '{"format_version":' + (" " * 24) + "1, " + rest + "\n"


def _starts_with_format_version(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    stored = json.loads(text)
    stripped = text.lstrip()
    return list(stored)[:1] == ["format_version"] and (
        stripped.startswith('{"format_version"') or stripped.startswith('{\n  "format_version"')
    )


class Gen01RemedyReportTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        RemedyReport.reset_save_session()

    def _write_remedy(self, document: dict | None = None, *, path: Path | None = None) -> Path:
        target = path or (self.root / "remedy-report_20261126T080000Z.json")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(dump_text(document or _sealed()), encoding="utf-8")
        return target

    def _workspace(self, document: dict | None = None) -> tuple[Path, Path, Path, Path]:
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
        items_path = run_dir / "review_items.json"
        items_path.write_text(
            dump_text({"items": [dict(ITEM)], "review_locked": True, "remedy": True}),
            encoding="utf-8",
        )
        remedy_path = run_dir / "remedy-report_20261126T080000Z.json"
        remedy_path.write_text(dump_text(document or _sealed()), encoding="utf-8")
        save_repos(self.root, add_repo(self.root, load_repos(self.root), name="Widget", path=str(repo)))
        set_open_repo(self.root, "widget")
        return repo, run_path, items_path, remedy_path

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

    def test_read_remedy_report_loads_through_remedy_report_and_keeps_the_path(self):
        """GEN1-R01, GEN1-R02: production remedy-report load goes through RemedyReport and keeps the path."""
        path = self._write_remedy()
        before = path.read_bytes()
        model, read_version, current_version = read_remedy_report(path)
        self.assertIsInstance(model, RemedyReport)
        self.assertEqual(model.load_path, path)
        self.assertFalse(model.dirty)
        self.assertTrue(model.upgraded)
        self.assertEqual(read_version, 0)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)

    def test_load_remedy_report_still_returns_a_dict_for_read_only_callers(self):
        """GEN1-R02: load_remedy_report may still return a dict. The class remains the reader."""
        path = self._write_remedy()
        loaded = load_remedy_report(path)
        self.assertIsInstance(loaded, dict)
        self.assertEqual(loaded.get("notes"), "done")
        self.assertNotIn("dirty", loaded)
        self.assertNotIn("upgraded", loaded)
        self.assertNotIn("load_path", loaded)
        model, _read_version, _current_version = read_remedy_report(path)
        self.assertIsInstance(model, RemedyReport)
        self.assertEqual(model.load_path, path)

    def test_read_remedy_report_searches_a_sorted_version_1_file(self):
        """GEN1-R01: read_remedy_report uses the compatibility search when format_version is not first."""
        document = _sealed()
        path = self._write_remedy(document)
        body = json.dumps(document, indent=2)
        path.write_text(body[:-2] + ',\n  "format_version": 1\n}\n', encoding="utf-8")
        before = path.read_bytes()
        self.assertFalse(before.lstrip().startswith(b'{\n  "format_version"'))
        model, read_version, current_version = read_remedy_report(path)
        self.assertIsInstance(model, RemedyReport)
        self.assertEqual(model.load_path, path)
        self.assertFalse(model.dirty)
        self.assertFalse(model.upgraded)
        self.assertEqual(read_version, 1)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)

    def test_read_remedy_report_rejects_a_truncated_format_version_prefix(self):
        """GEN1-R01: read_remedy_report rejects a prefix that names format_version and yields no integer."""
        path = self._write_remedy()
        path.write_text(_truncated_prefix_remedy(), encoding="utf-8")
        before = path.read_bytes()
        with self.assertRaises(ModelError) as raised:
            read_remedy_report(path)
        self.assertEqual(raised.exception.field, "format_version")
        self.assertEqual(path.read_bytes(), before)

    def test_read_remedy_report_rejects_a_current_file_that_fails_remedy_report_fields(self):
        """GEN1-R02: RemedyReport construction is the current-version remedy-report validation."""
        path = self._write_remedy()
        path.write_text("[]\n", encoding="utf-8")
        before = path.read_bytes()
        with self.assertRaises((ModelError, ValueError)):
            read_remedy_report(path)
        self.assertEqual(path.read_bytes(), before)

    def test_opening_an_older_remedy_report_does_not_ask_or_write(self):
        """GEN1-R04: opening an older remedy-report file does not ask and does not write."""
        _repo, run_path, _items_path, remedy_path = self._workspace()
        before = remedy_path.read_bytes()
        asked = self._ask(upgrade=True)
        page = _page(
            self._serve()
            + "/review?repo=widget&mode=remediation&result="
            + urllib.parse.quote(str(run_path.resolve()))
        )
        self.assertNotIn("Convert", page)
        self.assertNotIn('class="format-upgrade"', page)
        self.assertEqual(asked, [])
        self.assertEqual(remedy_path.read_bytes(), before)

    def test_remaining_remedy_report_readers_do_not_load_a_file_that_remedy_report_rejects(self):
        """GEN1-R01: remaining production remedy-report readers do not read a RemedyReport-rejected file."""
        repo, run_path, items_path, remedy_path = self._workspace()
        sealed = _sealed()
        remedy_path.write_text(_truncated_prefix_remedy(sealed), encoding="utf-8")
        before = remedy_path.read_bytes()
        with self.assertRaises(ModelError):
            load_remedy_report(remedy_path)
        with self.assertRaises(ModelError):
            RemedyReport.from_file(remedy_path)
        self.assertFalse(_document_is_signed(remedy_path))
        self.assertIsNone(_newest_signed(remedy_path.parent, "remedy-report.json", "remedy-report_*.json"))
        self.assertIsNone(active_remedy_report(remedy_path.parent, {"items": [dict(ITEM)]}))
        self.assertFalse(remediation_is_sealed(items_path))
        full_dir = repo / ".curbpack" / "tmp" / "remediation-runs" / "run-result_20261221T120000Z"
        full_dir.mkdir(parents=True)
        write_json(full_dir / "run-result.json", RUN)
        self.assertIsNone(
            _remedy_full_check_counts(repo, remedy_path.parent, {"projected_runs": []})
        )
        remedy_items, _signed_items = remedy_bundle(
            repo / "signed" / "reports",
            run_path.parent.name,
            results_dir=run_path.parent.parent,
        )
        self.assertEqual(remedy_items, [])
        self.assertIsNone(
            latest_signed_remedy(
                repo / "signed" / "reports",
                RUN,
                results_dir=run_path.parent.parent,
                skip_directory=self.root / "other",
            )
        )
        legacy = repo / "signed" / "reports" / "review-report_20261126T080000Z.remedy.json"
        legacy.parent.mkdir(parents=True, exist_ok=True)
        legacy.write_text(_truncated_prefix_remedy(sealed), encoding="utf-8")
        legacy_before = legacy.read_bytes()
        self.assertIsNone(
            latest_signed_remedy(
                legacy.parent,
                RUN,
                results_dir=self.root / "empty-runs",
            )
        )
        self.assertEqual(legacy.read_bytes(), legacy_before)
        with self.assertRaises(ModelError):
            save_remedy_report(remedy_path, {**sealed, "notes": "changed"})
        self.assertEqual(remedy_path.read_bytes(), before)
        base = self._serve()
        page = _page(
            base
            + "/review?repo=widget&mode=remediation&result="
            + urllib.parse.quote(str(run_path.resolve()))
        )
        self.assertNotIn("Ada", page)
        report_path = remedy_path.parent / "review-report_20261126T080000Z.json"
        write_json(
            report_path,
            {
                "run_result": RUN,
                "requirements": [],
                "claims": [],
                "appendix": [],
                "format_version": 1,
            },
        )
        mapped_remedy = report_path.with_name(report_path.stem + ".remedy.json")
        mapped_remedy.write_text(_truncated_prefix_remedy(sealed), encoding="utf-8")
        mapped_before = mapped_remedy.read_bytes()
        report_page = _page(
            base
            + "/review?repo=widget&mode=remediation&report="
            + urllib.parse.quote(str(report_path.resolve()))
        )
        self.assertNotIn("Ada", report_page)
        self.assertEqual(mapped_remedy.read_bytes(), mapped_before)
        snapshot_page = _page(
            base
            + "/review?repo=widget&mode=remediation&result="
            + urllib.parse.quote(str(run_path.resolve()))
            + "&snapshot="
            + urllib.parse.quote(str(remedy_path.resolve()))
        )
        self.assertNotIn("Ada", snapshot_page)
        check = _page(base + "/check?repo=widget")
        self.assertNotIn("Completed", check)
        self.assertEqual(remedy_path.read_bytes(), before)

    def test_creating_a_remedy_report_writes_format_version_first(self):
        """GEN1-R03, GEN1-R04: creating a remedy-report file writes the newest format through RemedyReport."""
        path = self.root / "created" / "remedy-report_20261126T080000Z.json"
        save_remedy_report(path, _sealed())
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["notes"], "done")
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)
        self.assertNotIn("load_path", stored)

    def test_unchanged_remedy_report_save_does_not_write(self):
        """GEN1-R04: without a change there is no save, including an upgraded load."""
        path = self._write_remedy()
        before = path.read_bytes()
        loaded = load_remedy_report(path)
        save_remedy_report(path, loaded)
        self.assertEqual(path.read_bytes(), before)

    def test_dirty_upgraded_remedy_report_save_does_not_write_without_accept(self):
        """GEN1-R04: a dirty upgraded remedy-report save asks and does not write on decline."""
        path = self._write_remedy()
        before = path.read_bytes()
        asked = self._ask(upgrade=False)
        changed = _sealed("changed")
        save_remedy_report(path, changed)
        self.assertEqual(len(asked), 1)
        self.assertTrue(asked[0].get("recommend_upgrade"))
        self.assertTrue(asked[0].get("can_revert"))
        self.assertEqual(path.read_bytes(), before)
        asked.clear()
        document_base._ASK = lambda dialog: asked.append(dialog) or {
            "upgrade": True,
            "stop_asking": False,
            "revert": False,
        }
        save_remedy_report(path, changed)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["notes"], "changed")

    def test_signed_converted_remedy_report_still_verifies(self):
        """GEN1-R04: a signed version-0 remedy that load converted still verifies while dirty is false."""
        private, public = generate_keypair()
        sealed = sign_remedy_document(
            [dict(ITEM)], name="Ada", private_key=private, at="2026-12-21T12:00:00Z", notes="done"
        )
        payload = {key: value for key, value in sealed.items() if key != "signed"}
        payload["aaa"] = "kept"
        from common.signing import sign_object

        sealed = sign_object(payload, name="Ada", private_key=private, at="2026-12-21T12:00:00Z")
        path = self._write_remedy(sealed)
        before = path.read_bytes()
        model, read_version, _current = read_remedy_report(path)
        self.assertEqual(read_version, 0)
        self.assertTrue(model.upgraded)
        self.assertFalse(model.dirty)
        self.assertTrue(model.is_signed())
        reading = read_signature(read_json(path), {"Ada": public}, what="remedy report")
        self.assertTrue(reading["verifiable"])
        self.assertEqual(version_digest(read_json(path)), version_digest(sealed))
        self.assertEqual(path.read_bytes(), before)
        loaded = load_remedy_report(path)
        self.assertEqual(version_digest(read_json(path)), version_digest(sealed))
        self.assertNotIn("format_version", read_json(path))
        self.assertEqual(loaded.get("notes"), "done")

    def test_accepted_remedy_report_save_writes_format_version_first(self):
        """GEN1-R03: RemedyReport save writes format_version first to the kept path."""
        path = self._write_remedy()
        model, _read_version, _current_version = read_remedy_report(path)
        model.notes = "changed"
        asked = self._ask(upgrade=True)
        model.save()
        self.assertEqual(len(asked), 1)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["notes"], "changed")
        self.assertFalse(model.dirty)
        self.assertFalse(model.upgraded)
