"""GEN-01 Task 7. ReviewItems is the only reader and the only writer of review items.

GEN1-R01, GEN1-R02, GEN1-R03, GEN1-R04. Opening does not ask and does not write.
Without a change there is no save. A dirty upgraded save asks. format_version
is first. Review Sign saves review-report_*.items.json through ReviewItems and
keeps review_locked on review_items.json.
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

from app.review_model import _require_open_remediation, _review_is_locked
from app.server import Workspace, make_handler
from checks.defaults import created_curbpack
from common.canonical import version_digest
from common.errors import ModelError
from common.jsonio import dump_text, read_json, write_json
from common.signing import generate_keypair, read_signature
from discovery.door import set_open_repo
from discovery.repos import add_repo, load_repos, save_repos
from models.pydantic import base as document_base
from models.pydantic.review_items import ReviewItems
from studio.compile.impl.report import compile_report, write_report
from studio.check.check_model import _document_is_signed, _items_document
from studio.review.impl.decision import save_report_signature, sign_report
from studio.review.impl.items import (
    _newest_sealed_review,
    _signed_item_rows,
    _verified_decision_rows,
    latest_signed_review_items,
    load_items,
    read_review_items,
    remediation_is_sealed,
    save_review_items,
    sign_items_document,
    write_items,
)
from studio.review.model import _review_view

ITEMS = {"items": [], "notes": "keep"}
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


def _post(url: str, form: dict) -> str:
    data = urllib.parse.urlencode(form).encode()
    request = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read().decode()
    except urllib.error.HTTPError as exc:
        return exc.read().decode()


def _truncated_prefix_items(document: dict | None = None) -> str:
    rest = json.dumps(document or ITEMS, separators=(", ", ": "))[1:]
    return '{"format_version":' + (" " * 24) + "1, " + rest + "\n"


def _starts_with_format_version(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    stored = json.loads(text)
    stripped = text.lstrip()
    return list(stored)[:1] == ["format_version"] and (
        stripped.startswith('{"format_version"') or stripped.startswith('{\n  "format_version"')
    )


class Gen01ReviewItemsTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        ReviewItems.reset_save_session()

    def _write_items(self, document: dict | None = None, *, path: Path | None = None) -> Path:
        target = path or (self.root / "review_items.json")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(dump_text(document or dict(ITEMS)), encoding="utf-8")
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
        items_path = run_dir / "review_items.json"
        items_path.write_text(dump_text(document or dict(ITEMS)), encoding="utf-8")
        save_repos(self.root, add_repo(self.root, load_repos(self.root), name="Widget", path=str(repo)))
        set_open_repo(self.root, "widget")
        return repo, run_path, items_path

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

    def test_read_review_items_loads_through_review_items_and_keeps_the_path(self):
        """GEN1-R01, GEN1-R02: production review-items load goes through ReviewItems and keeps the path."""
        path = self._write_items()
        before = path.read_bytes()
        model, read_version, current_version = read_review_items(path)
        self.assertIsInstance(model, ReviewItems)
        self.assertEqual(model.load_path, path)
        self.assertFalse(model.dirty)
        self.assertTrue(model.upgraded)
        self.assertEqual(read_version, 0)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)

    def test_load_items_still_returns_a_list_for_read_only_callers(self):
        """GEN1-R02: load_items may still return a list. The class remains the reader."""
        path = self._write_items()
        loaded = load_items(path)
        self.assertIsInstance(loaded, list)
        model, _read_version, _current_version = read_review_items(path)
        self.assertIsInstance(model, ReviewItems)
        self.assertEqual(model.load_path, path)
        dumped = model.model_dump()
        self.assertNotIn("dirty", dumped)
        self.assertNotIn("upgraded", dumped)
        self.assertNotIn("load_path", dumped)

    def test_read_review_items_searches_a_sorted_version_1_file(self):
        """GEN1-R01: read_review_items uses the compatibility search when format_version is not first."""
        path = self._write_items()
        path.write_text('{\n  "items": [],\n  "notes": "keep",\n  "format_version": 1\n}\n', encoding="utf-8")
        before = path.read_bytes()
        self.assertFalse(before.lstrip().startswith(b'{\n  "format_version"'))
        model, read_version, current_version = read_review_items(path)
        self.assertIsInstance(model, ReviewItems)
        self.assertEqual(model.load_path, path)
        self.assertFalse(model.dirty)
        self.assertFalse(model.upgraded)
        self.assertEqual(read_version, 1)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)

    def test_read_review_items_rejects_a_truncated_format_version_prefix(self):
        """GEN1-R01: read_review_items rejects a prefix that names format_version and yields no integer."""
        path = self._write_items()
        path.write_text(_truncated_prefix_items(), encoding="utf-8")
        before = path.read_bytes()
        with self.assertRaises(ModelError) as raised:
            read_review_items(path)
        self.assertEqual(raised.exception.field, "format_version")
        self.assertEqual(path.read_bytes(), before)

    def test_read_review_items_rejects_a_current_file_that_fails_review_items_fields(self):
        """GEN1-R02: ReviewItems construction is the current-version review-items validation."""
        path = self._write_items({"items": "nope", "format_version": 1})
        before = path.read_bytes()
        with self.assertRaises((ModelError, ValueError)):
            read_review_items(path)
        self.assertEqual(path.read_bytes(), before)

    def test_opening_an_older_review_items_file_does_not_ask_or_write(self):
        """GEN1-R04: opening an older review_items.json does not ask and does not write."""
        _repo, run_path, items_path = self._workspace()
        before = items_path.read_bytes()
        asked = self._ask(upgrade=True)
        base = self._serve()
        page = _page(
            base
            + "/review?repo=widget&result="
            + urllib.parse.quote(str(run_path.resolve()))
        )
        self.assertNotIn("Convert", page)
        self.assertNotIn('class="format-upgrade"', page)
        self.assertEqual(asked, [])
        self.assertEqual(items_path.read_bytes(), before)
        _post(
            base + "/format-upgrade",
            {
                "kind": "review_items",
                "repo": "widget",
                "result": str(run_path.resolve()),
                "next": "/review?repo=widget",
                "format_upgrade": "upgrade",
            },
        )
        self.assertEqual(items_path.read_bytes(), before)

    def test_remaining_review_items_readers_do_not_load_a_file_that_review_items_rejects(self):
        """GEN1-R01: remaining production review-items readers do not read a ReviewItems-rejected file."""
        repo, run_path, items_path = self._workspace({"items": [], "notes": "keep", "review_locked": True})
        items_path.write_text(
            _truncated_prefix_items({"items": [], "notes": "keep", "review_locked": True}),
            encoding="utf-8",
        )
        before = items_path.read_bytes()
        with self.assertRaises(ModelError):
            load_items(items_path)
        with self.assertRaises(ModelError):
            ReviewItems.from_file(items_path)
        self.assertFalse(_review_is_locked(repo, run_path))
        with self.assertRaises(ModelError):
            _require_open_remediation(items_path)
        sealed_round = items_path.parent / "sealed-round"
        sealed_round.mkdir()
        remedy_locked_path = sealed_round / "review_items.json"
        remedy_locked_path.write_text(
            _truncated_prefix_items(
                {"items": [], "notes": "keep", "review_locked": True, "remedy_locked": True}
            ),
            encoding="utf-8",
        )
        self.assertFalse(remediation_is_sealed(remedy_locked_path))
        self.assertNotEqual(_items_document(items_path).get("notes"), "keep")
        signed_work = items_path.parent / "signed-work.items.json"
        signed_work.write_text(
            _truncated_prefix_items(
                {"items": [], "notes": "keep", "signed": {"name": "Ada Reviewer"}}
            ),
            encoding="utf-8",
        )
        self.assertFalse(_document_is_signed(signed_work))
        with self.assertRaises(ModelError):
            write_items(items_path, [], marker={"notes": "changed"})
        self.assertEqual(items_path.read_bytes(), before)
        with self.assertRaises(ModelError):
            _review_view(
                Workspace(self.root),
                {"repo": ["widget"], "result": [str(run_path.resolve())]},
            )
        self.assertEqual(items_path.read_bytes(), before)
        base = self._serve()
        page = _page(
            base
            + "/review?repo=widget&result="
            + urllib.parse.quote(str(run_path.resolve()))
        )
        self.assertNotIn("keep", page)
        check = _page(base + "/check?repo=widget")
        self.assertNotIn("view=review", check)
        self.assertEqual(items_path.read_bytes(), before)
        private, _public = generate_keypair()
        item = {
            "key": {"claim_id": "claim-old", "check_digest": "aa"},
            "decision": "accepted",
        }
        sealed_items, digest = sign_items_document(
            [item], name="Ada Reviewer", private_key=private, at="2026-12-21T12:00:00Z"
        )
        report = compile_report(run_result=RUN, requirements=[], claims=[])
        report["items_digest"] = digest
        signed_report = sign_report(
            report, name="Ada Reviewer", private_key=private, at="2026-12-21T12:00:00Z"
        )
        report_path = items_path.parent / "review-report_20261221T120000Z.json"
        write_report(report_path, signed_report)
        sealed = report_path.with_name(report_path.stem + ".items.json")
        sealed.write_text(_truncated_prefix_items(sealed_items), encoding="utf-8")
        sealed_before = sealed.read_bytes()
        with self.assertRaises(ModelError):
            read_review_items(sealed)
        self.assertEqual(
            _signed_item_rows(report_path, sealed, RUN, skip_same_content=False),
            [],
        )
        self.assertEqual(
            _verified_decision_rows(report_path, sealed, [{"decision": "fallback"}]),
            [{"decision": "fallback"}],
        )
        self.assertIsNone(_newest_sealed_review(items_path.parent))
        self.assertEqual(
            latest_signed_review_items(
                items_path.parent,
                RUN,
                results_dir=items_path.parent.parent,
            ),
            [],
        )
        self.assertEqual(sealed.read_bytes(), sealed_before)
        self.assertEqual(items_path.read_bytes(), before)

    def test_creating_review_items_writes_format_version_first(self):
        """GEN1-R03, GEN1-R04: creating review_items.json writes the newest format through ReviewItems."""
        path = self.root / "created" / "review_items.json"
        save_review_items(path, dict(ITEMS))
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["notes"], "keep")
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)
        self.assertNotIn("load_path", stored)
        created = self.root / "written" / "review_items.json"
        write_items(created, [])
        self.assertTrue(_starts_with_format_version(created))
        self.assertEqual(json.loads(created.read_text(encoding="utf-8"))["format_version"], 1)

    def test_unchanged_review_items_save_does_not_write(self):
        """GEN1-R04: without a change there is no save, including an upgraded load."""
        path = self._write_items()
        before = path.read_bytes()
        model, _read_version, _current_version = read_review_items(path)
        save_review_items(path, model.model_dump())
        self.assertEqual(path.read_bytes(), before)
        write_items(path, [])
        self.assertEqual(path.read_bytes(), before)

    def test_dirty_upgraded_review_items_save_does_not_write_without_accept(self):
        """GEN1-R04: a dirty upgraded review-items save asks and does not write on decline."""
        path = self._write_items()
        before = path.read_bytes()
        asked = self._ask(upgrade=False)
        changed = dict(ITEMS)
        changed["notes"] = "changed"
        save_review_items(path, changed)
        self.assertEqual(len(asked), 1)
        self.assertTrue(asked[0].get("recommend_upgrade"))
        self.assertTrue(asked[0].get("can_revert"))
        self.assertEqual(path.read_bytes(), before)
        asked.clear()
        write_items(path, [], marker={"notes": "changed"})
        self.assertEqual(len(asked), 1)
        self.assertEqual(path.read_bytes(), before)
        asked.clear()
        document_base._ASK = lambda dialog: asked.append(dialog) or {
            "upgrade": True,
            "stop_asking": False,
            "revert": False,
        }
        save_review_items(path, changed)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["notes"], "changed")

    def test_review_sign_saves_sealed_items_through_review_items(self):
        """GEN1-R03, GEN1-R04: Review Sign saves review-report_*.items.json through ReviewItems and keeps review_locked."""
        repo, run_path, items_path = self._workspace()
        report = compile_report(run_result=RUN, requirements=[], claims=[])
        report_path = run_path.parent / "review-report_20261221T120000Z.json"
        write_report(report_path, report)
        private, _public = generate_keypair()
        before = items_path.read_bytes()
        asked = self._ask(upgrade=False)
        save_report_signature(
            report_path,
            name="Ada Reviewer",
            private_key=private,
            at="2026-12-21T12:00:00Z",
            items=load_items(items_path),
        )
        from app.review_model import _lock_review

        _lock_review(repo, run_path)
        sealed = report_path.with_name(report_path.stem + ".items.json")
        self.assertTrue(sealed.is_file())
        stored = json.loads(sealed.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(sealed))
        self.assertEqual(stored["format_version"], 1)
        self.assertIn("signed", stored)
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)
        self.assertGreaterEqual(len(asked), 1)
        self.assertEqual(items_path.read_bytes(), before)
        self.assertFalse(_review_is_locked(repo, run_path))
        asked.clear()
        document_base._ASK = lambda dialog: asked.append(dialog) or {
            "upgrade": True,
            "stop_asking": False,
            "revert": False,
        }
        _lock_review(repo, run_path)
        locked = json.loads(items_path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(items_path))
        self.assertEqual(locked["format_version"], 1)
        self.assertTrue(locked.get("review_locked"))
        self.assertTrue(_review_is_locked(repo, run_path))
        self.assertNotIn("dirty", locked)
        self.assertNotIn("upgraded", locked)

    def test_signed_converted_review_items_still_verify(self):
        """GEN1-R04: a signed version-0 items file that load converted still verifies while dirty is false."""
        private, public = generate_keypair()
        sealed, _digest = sign_items_document([], name="Ada", private_key=private, at="2026-12-21T12:00:00Z")
        path = self._write_items(sealed)
        before = path.read_bytes()
        model, read_version, _current = read_review_items(path)
        self.assertEqual(read_version, 0)
        self.assertTrue(model.upgraded)
        self.assertFalse(model.dirty)
        self.assertTrue(model.is_signed())
        reading = read_signature(read_json(path), {"Ada": public}, what="review items")
        self.assertTrue(reading["verifiable"])
        self.assertEqual(version_digest(read_json(path)), version_digest(sealed))
        self.assertEqual(path.read_bytes(), before)
        loaded = model.model_dump()
        self.assertEqual(version_digest(read_json(path)), version_digest(sealed))
        self.assertNotIn("format_version", read_json(path))
        self.assertEqual(loaded.get("items"), [])

    def test_accepted_review_items_save_writes_format_version_first(self):
        """GEN1-R03: ReviewItems save writes format_version first to the kept path."""
        path = self._write_items()
        model, _read_version, _current_version = read_review_items(path)
        model.notes = "changed"
        asked = self._ask(upgrade=True)
        model.save()
        self.assertEqual(len(asked), 1)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["notes"], "changed")
        self.assertFalse(model.dirty)
        self.assertFalse(model.upgraded)
