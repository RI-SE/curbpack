"""GEN-01 Task 6. RunResult is the only reader and the only writer of a run-result file.

GEN1-R01, GEN1-R02, GEN1-R03, GEN1-R04. Opening does not ask and does not write.
Without a change there is no save. A dirty upgraded save asks. format_version
is first. A curbcheck run writes a new run-result file.
"""

from __future__ import annotations

import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from app.review_model import _remedy_source_run
from app.server import Workspace, make_handler
from checks.defaults import created_curbpack
from common.errors import ModelError
from common.jsonio import dump_text, write_json
from common.store import load_run_result, read_run_result, save_run_result
from discovery.door import set_open_repo
from discovery.repos import add_repo, load_repos, save_repos
from models.pydantic import base as document_base
from models.pydantic.run_result import RunResult
from studio.check.check_model import _load_compared_run, _remedy_full_check_counts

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


def _truncated_prefix_run() -> str:
    rest = json.dumps(RUN, separators=(", ", ": "))[1:]
    return '{"format_version":' + (" " * 24) + "1, " + rest + "\n"


def _starts_with_format_version(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    stored = json.loads(text)
    stripped = text.lstrip()
    return list(stored)[:1] == ["format_version"] and (
        stripped.startswith('{"format_version"') or stripped.startswith('{\n  "format_version"')
    )


class Gen01RunResultTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        RunResult.reset_save_session()

    def _write_run(self, document: dict | None = None, *, name: str = "run-result_20261126T080000Z.json") -> Path:
        folder = self.root / "runs" / "out"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / name
        path.write_text(dump_text(document or dict(RUN)), encoding="utf-8")
        return path

    def _workspace(self, document: dict | None = None) -> tuple[Path, Path]:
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
        folder = repo / "runs" / "out"
        folder.mkdir(parents=True)
        path = folder / "run-result_20261126T080000Z.json"
        path.write_text(dump_text(document or dict(RUN)), encoding="utf-8")
        save_repos(self.root, add_repo(self.root, load_repos(self.root), name="Widget", path=str(repo)))
        set_open_repo(self.root, "widget")
        return repo, path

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

    def test_read_run_result_loads_through_run_result_and_keeps_the_path(self):
        """GEN1-R01, GEN1-R02: production run-result load goes through RunResult and keeps the path."""
        path = self._write_run()
        before = path.read_bytes()
        model, read_version, current_version = read_run_result(path)
        self.assertIsInstance(model, RunResult)
        self.assertEqual(model.load_path, path)
        self.assertFalse(model.dirty)
        self.assertTrue(model.upgraded)
        self.assertEqual(read_version, 0)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)

    def test_load_run_result_still_returns_a_dict_for_read_only_callers(self):
        """GEN1-R02: load_run_result may still return a dict. The class remains the reader."""
        path = self._write_run()
        loaded = load_run_result(path)
        self.assertIsInstance(loaded, dict)
        self.assertEqual(loaded["tool"], "curbcheck")
        self.assertNotIn("dirty", loaded)
        self.assertNotIn("upgraded", loaded)
        self.assertNotIn("load_path", loaded)
        model, _read_version, _current_version = read_run_result(path)
        self.assertIsInstance(model, RunResult)
        self.assertEqual(model.load_path, path)

    def test_read_run_result_searches_a_sorted_version_1_file(self):
        """GEN1-R01: read_run_result uses the compatibility search when format_version is not first."""
        document = dict(RUN)
        document["format_version"] = 1
        path = self._write_run(document)
        before = path.read_bytes()
        self.assertFalse(before.lstrip().startswith(b'{\n  "format_version"'))
        model, read_version, current_version = read_run_result(path)
        self.assertIsInstance(model, RunResult)
        self.assertEqual(model.load_path, path)
        self.assertFalse(model.dirty)
        self.assertFalse(model.upgraded)
        self.assertEqual(read_version, 1)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)

    def test_read_run_result_rejects_a_truncated_format_version_prefix(self):
        """GEN1-R01: read_run_result rejects a prefix that names format_version and yields no integer."""
        path = self._write_run()
        path.write_text(_truncated_prefix_run(), encoding="utf-8")
        before = path.read_bytes()
        with self.assertRaises(ModelError) as raised:
            read_run_result(path)
        self.assertEqual(raised.exception.field, "format_version")
        self.assertEqual(path.read_bytes(), before)

    def test_read_run_result_rejects_a_current_file_that_fails_run_result_fields(self):
        """GEN1-R02: RunResult construction is the current-version run-result validation."""
        document = dict(RUN)
        document["format_version"] = 1
        document["extra"] = 1
        path = self._write_run(document)
        before = path.read_bytes()
        with self.assertRaises(ModelError):
            read_run_result(path)
        self.assertEqual(path.read_bytes(), before)

    def test_opening_an_older_run_result_does_not_ask_or_write(self):
        """GEN1-R04: opening an older run-result file does not ask and does not write."""
        _repo, path = self._workspace()
        before = path.read_bytes()
        asked = self._ask(upgrade=True)
        page = _page(self._serve() + "/check?repo=widget")
        self.assertNotIn("Convert", page)
        self.assertEqual(asked, [])
        self.assertEqual(path.read_bytes(), before)
        review = _page(self._serve() + "/review?repo=widget")
        self.assertNotIn("Convert", review)
        self.assertEqual(path.read_bytes(), before)

    def test_remaining_run_result_readers_do_not_load_a_file_that_run_result_rejects(self):
        """GEN1-R01: remaining production run-result readers do not read a RunResult-rejected file."""
        repo, path = self._workspace()
        path.write_text(_truncated_prefix_run(), encoding="utf-8")
        before = path.read_bytes()
        with self.assertRaises(ModelError):
            load_run_result(path)
        with self.assertRaises(ModelError):
            _load_compared_run(path)
        remedy_dir = self.root / "remedy"
        remedy_dir.mkdir()
        remedy_path = remedy_dir / "run-result.json"
        remedy_path.write_text(_truncated_prefix_run(), encoding="utf-8")
        remedy_before = remedy_path.read_bytes()
        with self.assertRaises(ModelError):
            _remedy_source_run(remedy_dir)
        self.assertEqual(remedy_path.read_bytes(), remedy_before)
        stamp = "run-result_20261126T080000Z"
        full_dir = repo / ".curbpack" / "tmp" / "remediation-runs" / stamp
        full_dir.mkdir(parents=True)
        full_path = full_dir / "run-result.json"
        full_path.write_text(_truncated_prefix_run(), encoding="utf-8")
        full_before = full_path.read_bytes()
        self.assertIsNone(
            _remedy_full_check_counts(repo, None, {"projected_runs": [stamp]})
        )
        self.assertEqual(full_path.read_bytes(), full_before)
        self.assertEqual(path.read_bytes(), before)
        page = _page(self._serve() + "/check?repo=widget")
        self.assertNotIn('"tool": "curbcheck"', page)
        review = _page(self._serve() + "/review?repo=widget")
        self.assertTrue("run-result" in review or "Check" in review)
        self.assertEqual(path.read_bytes(), before)

    def test_creating_a_run_result_writes_format_version_first(self):
        """GEN1-R03, GEN1-R04: creating a run-result file writes the newest format through RunResult."""
        path = self.root / "run-result_20261126T080000Z.json"
        save_run_result(path, dict(RUN))
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["tool"], "curbcheck")
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)
        self.assertNotIn("load_path", stored)

    def test_unchanged_run_result_save_does_not_write(self):
        """GEN1-R04: without a change there is no save, including an upgraded load."""
        path = self._write_run()
        before = path.read_bytes()
        loaded = load_run_result(path)
        save_run_result(path, loaded)
        self.assertEqual(path.read_bytes(), before)

    def test_dirty_upgraded_run_result_save_does_not_write_without_accept(self):
        """GEN1-R04: a dirty upgraded run-result save asks and does not write on decline."""
        path = self._write_run()
        before = path.read_bytes()
        asked = self._ask(upgrade=False)
        changed = dict(RUN)
        changed["tool_version"] = "0.0.2"
        save_run_result(path, changed)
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
        save_run_result(path, changed)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["tool_version"], "0.0.2")

    def test_accepted_run_result_save_writes_format_version_first(self):
        """GEN1-R03: RunResult save writes format_version first to the kept path."""
        path = self._write_run()
        model, _read_version, _current_version = read_run_result(path)
        model.tool_version = "0.0.2"
        asked = self._ask(upgrade=True)
        model.save()
        self.assertEqual(len(asked), 1)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["tool_version"], "0.0.2")
        self.assertFalse(model.dirty)
        self.assertFalse(model.upgraded)
