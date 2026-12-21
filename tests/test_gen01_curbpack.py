"""GEN-01 Task 5. CurbpackConfig is the only reader and the only writer of curbpack.json.

GEN1-R01, GEN1-R02, GEN1-R03, GEN1-R04. Opening does not ask and does not write.
Without a change there is no save. A dirty upgraded save asks. format_version
is first. curbcheck --add-check refuses an older curbpack.json, writes nothing,
and exits non-zero.
"""

from __future__ import annotations

import io
import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from contextlib import redirect_stderr, redirect_stdout
from http.server import ThreadingHTTPServer
from pathlib import Path

from app.server import Workspace, make_handler
from checks.__main__ import main as checks_main
from checks.defaults import created_curbpack
from checks.run import packs_dir, run_repository
from checks.schema import add_check
from common.errors import ModelError
from common.jsonio import dump_text, read_json, write_json
from common.validate import load_curbpack, read_curbpack, save_curbpack, validate_pack
from requirements.extract.pipeline import draft_pack
from discovery.door import (
    open_paths,
    pack_display_name,
    repo_claims_dir,
    repo_pack_requirements,
    save_directory_fields,
    set_open_repo,
)
from discovery.repos import add_repo, load_repos, save_repos
from models.pydantic import base as document_base
from models.pydantic.curbpack import CurbpackConfig
from studio.pack.requirement_editor import _namespace_base_for_edit
from studio.review.resolve import resolve_chain


def _page(url: str) -> str:
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            return response.read().decode()
    except urllib.error.HTTPError as exc:
        return exc.read().decode()


def _post(url: str, form: dict) -> str:
    data = urllib.parse.urlencode(form).encode()
    request = urllib.request.Request(url, data=data, method="POST")
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode()


def _curbpack(**overrides) -> dict:
    document = created_curbpack(
        packs=["cra-baseline"],
        packs_dir="tree/packs",
        claims_dir="kept/claims",
        results_dir="runs/out",
        reports_dir="signed/reports",
        **overrides,
    )
    document.pop("format_version", None)
    return document


def _truncated_prefix_curbpack() -> str:
    document = _curbpack()
    rest = json.dumps(document, separators=(", ", ": "))[1:]
    return '{"format_version":' + (" " * 24) + "1, " + rest + "\n"


def _starts_with_format_version(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    stored = json.loads(text)
    stripped = text.lstrip()
    return list(stored)[:1] == ["format_version"] and (
        stripped.startswith('{"format_version"') or stripped.startswith('{\n  "format_version"')
    )


def _description() -> dict:
    return {
        "format_version": 1,
        "id": "docs_exist",
        "command": "curbcheck-exist",
        "args_schema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["paths"],
            "properties": {
                "paths": {"type": "array", "minItems": 1, "items": {"type": "string", "minLength": 1}},
            },
        },
        "remediation_hint": "Install curbcheck-tools.",
    }


class Gen01CurbpackTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        CurbpackConfig.reset_save_session()

    def _workspace(self, document: dict | None = None) -> Path:
        repo = self.root / "widget"
        repo.mkdir()
        (repo / "README.md").write_text("hello\n", encoding="utf-8")
        pack = validate_pack(draft_pack())
        pack.pop("format_version", None)
        pack_dir = repo / "tree" / "packs" / "cra-baseline" / pack["version"]
        pack_dir.mkdir(parents=True)
        write_json(pack_dir / "pack.json", pack)
        (repo / "kept" / "claims").mkdir(parents=True)
        path = repo / "curbpack.json"
        path.write_text(dump_text(document or _curbpack()), encoding="utf-8")
        save_repos(self.root, add_repo(self.root, load_repos(self.root), name="Widget", path=str(repo)))
        set_open_repo(self.root, "widget")
        return repo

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

    def _save_form(self, document: dict) -> dict:
        return {
            "repo": "widget",
            "action": "save",
            "packs": ",".join(document["packs"]),
            "exclude_requirements": "",
            "packs_dir": document["packs_dir"],
            "claims_dir": document["claims_dir"],
            "results_dir": document["results_dir"],
            "reports_dir": document["reports_dir"],
            "namespace_base": document["namespace_base"],
            "search_hints": json.dumps(document["search_hints"]),
        }

    def test_read_curbpack_loads_through_curbpack_config_and_keeps_the_path(self):
        """GEN1-R01, GEN1-R02: production curbpack.json load goes through CurbpackConfig and keeps the path."""
        repo = self._workspace()
        path = repo / "curbpack.json"
        before = path.read_bytes()
        model, read_version, current_version = read_curbpack(path)
        self.assertIsInstance(model, CurbpackConfig)
        self.assertEqual(model.load_path, path)
        self.assertFalse(model.dirty)
        self.assertTrue(model.upgraded)
        self.assertEqual(read_version, 0)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)

    def test_load_curbpack_still_returns_a_dict_for_read_only_callers(self):
        """GEN1-R02: load_curbpack may still return a dict. The class remains the reader."""
        repo = self._workspace()
        path = repo / "curbpack.json"
        loaded = load_curbpack(path)
        self.assertIsInstance(loaded, dict)
        self.assertEqual(loaded["packs"], ["cra-baseline"])
        self.assertNotIn("dirty", loaded)
        self.assertNotIn("upgraded", loaded)
        self.assertNotIn("load_path", loaded)
        model, _read_version, _current_version = read_curbpack(path)
        self.assertIsInstance(model, CurbpackConfig)
        self.assertEqual(model.load_path, path)

    def test_read_curbpack_searches_a_sorted_version_1_file(self):
        """GEN1-R01: read_curbpack uses the compatibility search when format_version is not first."""
        document = _curbpack()
        document["format_version"] = 1
        repo = self._workspace(document)
        path = repo / "curbpack.json"
        before = path.read_bytes()
        self.assertFalse(before.lstrip().startswith(b'{\n  "format_version"'))
        model, read_version, current_version = read_curbpack(path)
        self.assertIsInstance(model, CurbpackConfig)
        self.assertEqual(model.load_path, path)
        self.assertFalse(model.dirty)
        self.assertFalse(model.upgraded)
        self.assertEqual(read_version, 1)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)

    def test_read_curbpack_rejects_a_truncated_format_version_prefix(self):
        """GEN1-R01: read_curbpack rejects a prefix that names format_version and yields no integer."""
        repo = self._workspace()
        path = repo / "curbpack.json"
        path.write_text(_truncated_prefix_curbpack(), encoding="utf-8")
        before = path.read_bytes()
        with self.assertRaises(ModelError) as raised:
            read_curbpack(path)
        self.assertEqual(raised.exception.field, "format_version")
        self.assertEqual(path.read_bytes(), before)

    def test_opening_an_older_curbpack_does_not_ask_or_write(self):
        """GEN1-R04: opening an older curbpack.json does not ask and does not write."""
        repo = self._workspace()
        path = repo / "curbpack.json"
        before = path.read_bytes()
        base = self._serve()
        page = _page(base + "/requirements?repo=widget")
        self.assertIn("curbpack.json", page)
        self.assertNotIn("Convert curbpack.json", page)
        self.assertNotIn('class="format-upgrade"', page)
        self.assertEqual(path.read_bytes(), before)
        _post(
            base + "/format-upgrade",
            {
                "kind": "curbpack",
                "repo": "widget",
                "format_upgrade": "upgrade",
                "next": "/requirements?repo=widget",
            },
        )
        self.assertEqual(path.read_bytes(), before)

    def test_requirements_page_does_not_load_a_file_that_curbpack_config_rejects(self):
        """GEN1-R01: the Requirements page reads curbpack.json only through CurbpackConfig."""
        repo = self._workspace()
        path = repo / "curbpack.json"
        path.write_text(_truncated_prefix_curbpack(), encoding="utf-8")
        before = path.read_bytes()
        with self.assertRaises(ModelError):
            CurbpackConfig.from_file(path)
        page = _page(self._serve() + "/requirements?repo=widget")
        self.assertNotIn('value="cra-baseline"', page)
        self.assertIn("format_version", page)
        self.assertEqual(path.read_bytes(), before)

    def test_remaining_curbpack_readers_do_not_load_a_file_that_curbpack_config_rejects(self):
        """GEN1-R01: remaining production curbpack.json readers do not read a CurbpackConfig-rejected file."""
        repo = self._workspace()
        path = repo / "curbpack.json"
        path.write_text(_truncated_prefix_curbpack(), encoding="utf-8")
        before = path.read_bytes()
        with self.assertRaises(ModelError):
            CurbpackConfig.from_file(path)
        with self.assertRaises(ModelError):
            packs_dir(repo)
        with self.assertRaises(ModelError):
            repo_claims_dir(repo)
        with self.assertRaises(ModelError):
            _namespace_base_for_edit(Workspace(self.root), {"repo": ["widget"]})
        with self.assertRaises(ModelError):
            resolve_chain(repo, {"claims": []})
        descriptor = self.root / "descriptor.json"
        write_json(descriptor, _description())
        with self.assertRaises(ModelError):
            add_check(repo, descriptor)
        with self.assertRaises(ModelError):
            run_repository(repo)
        with self.assertRaises(ModelError):
            repo_pack_requirements(repo, "cra-baseline")
        with self.assertRaises(ModelError):
            pack_display_name(repo, "cra-baseline")
        with self.assertRaises(ModelError):
            open_paths(self.root)
        base = self._serve()
        check_page = _page(base + "/check?repo=widget")
        discover_page = _page(base + "/discover?repo=widget")
        review_page = _page(base + "/review?repo=widget")
        project_page = _page(base + "/project")
        self.assertNotIn("CRA baseline", check_page)
        self.assertNotIn("cra-baseline", discover_page)
        self.assertNotIn("runs/out", review_page)
        self.assertNotIn('value="tree/packs"', project_page)
        self.assertIn("format_version", check_page)
        self.assertIn("format_version", discover_page)
        self.assertIn("format_version", review_page)
        self.assertIn("format_version", project_page)
        self.assertEqual(path.read_bytes(), before)

    def test_read_curbpack_rejects_a_current_file_that_fails_curbpack_fields(self):
        """GEN1-R02: CurbpackConfig construction is the current-version curbpack validation."""
        document = _curbpack()
        document["format_version"] = 1
        document["namespace_base"] = ""
        repo = self._workspace(document)
        path = repo / "curbpack.json"
        before = path.read_bytes()
        with self.assertRaises(ModelError) as raised:
            read_curbpack(path)
        self.assertEqual(raised.exception.field, "namespace_base")
        with self.assertRaises(ModelError):
            CurbpackConfig.from_file(path)
        self.assertEqual(path.read_bytes(), before)

    def test_creating_a_curbpack_writes_format_version_first(self):
        """GEN1-R03, GEN1-R04: creating curbpack.json writes the newest format through CurbpackConfig."""
        asked = self._ask(upgrade=True)
        path = self.root / "curbpack.json"
        save_curbpack(path, _curbpack())
        self.assertTrue(path.is_file())
        self.assertEqual(asked, [])
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["packs"], ["cra-baseline"])
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)
        self.assertNotIn("load_path", stored)

        empty = self.root / "empty"
        empty.mkdir()
        save_repos(self.root, add_repo(self.root, load_repos(self.root), name="Empty", path=str(empty)))
        _post(
            self._serve() + "/project",
            {
                "action": "create",
                "repo_id": "empty",
                "packs_dir": "tree/packs",
                "claims_dir": "kept/claims",
                "results_dir": "runs/out",
                "reports_dir": "signed/reports",
            },
        )
        created = empty / "curbpack.json"
        self.assertTrue(created.is_file())
        created_stored = json.loads(created.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(created))
        self.assertEqual(created_stored["format_version"], 1)
        self.assertNotIn("dirty", created_stored)
        self.assertNotIn("upgraded", created_stored)
        self.assertNotIn("load_path", created_stored)

    def test_unchanged_curbpack_save_does_not_write(self):
        """GEN1-R04: without a change there is no save, including an upgraded load."""
        repo = self._workspace()
        path = repo / "curbpack.json"
        before = path.read_bytes()
        loaded = load_curbpack(path)
        save_curbpack(path, loaded)
        self.assertEqual(path.read_bytes(), before)

    def test_dirty_upgraded_curbpack_save_does_not_write_without_accept(self):
        """GEN1-R04: a dirty upgraded curbpack.json save asks and does not write on decline."""
        repo = self._workspace()
        path = repo / "curbpack.json"
        config = CurbpackConfig.from_file(path)
        config.namespace_base = "CHANGED"
        before = path.read_bytes()
        asked = []

        def ask(dialog):
            asked.append(dialog)
            return {"upgrade": False, "stop_asking": False, "revert": False}

        config.save(ask=ask)
        self.assertEqual(len(asked), 1)
        self.assertTrue(asked[0].get("recommend_upgrade"))
        self.assertEqual(path.read_bytes(), before)
        document_base._ASK = ask
        self.addCleanup(lambda: setattr(document_base, "_ASK", None))
        changed = dict(config.model_dump())
        changed["namespace_base"] = "CHANGED"
        save_curbpack(path, changed)
        self.assertGreaterEqual(len(asked), 2)
        self.assertEqual(path.read_bytes(), before)

    def test_accepted_curbpack_save_writes_format_version_first(self):
        """GEN1-R03: CurbpackConfig save writes format_version first to the kept path."""
        repo = self._workspace()
        path = repo / "curbpack.json"
        config = CurbpackConfig.from_file(path)
        config.namespace_base = "CHANGED"
        asked = []

        def ask(dialog):
            asked.append(dialog)
            return {"upgrade": True, "stop_asking": False, "revert": False}

        config.save(ask=ask)
        self.assertEqual(len(asked), 1)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["namespace_base"], "CHANGED")
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)
        self.assertNotIn("load_path", stored)

    def test_studio_curbpack_save_asks_before_an_older_file_is_saved(self):
        """GEN1-R04: Studio curbpack save asks before a dirty upgraded curbpack.json is written."""
        repo = self._workspace()
        path = repo / "curbpack.json"
        before = path.read_bytes()
        document = _curbpack()
        document["namespace_base"] = "CHANGED"
        asked = self._ask(upgrade=False)
        page = _post(self._serve() + "/requirements/curbpack", self._save_form(document))
        self.assertGreaterEqual(len(asked), 1)
        self.assertEqual(path.read_bytes(), before)
        self.assertNotIn("Saved curbpack.json", page)
        document_base._ASK = lambda dialog: {"upgrade": True, "stop_asking": False, "revert": False}
        _post(self._serve() + "/requirements/curbpack", self._save_form(document))
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["namespace_base"], "CHANGED")
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)
        self.assertNotIn("load_path", stored)

    def test_directory_fields_and_pack_list_ask_before_an_older_file_is_saved(self):
        """GEN1-R03, GEN1-R04: remaining curbpack.json writers go through CurbpackConfig and ask."""
        repo = self._workspace()
        path = repo / "curbpack.json"
        before = path.read_bytes()
        asked = self._ask(upgrade=False)
        save_directory_fields(repo, packs_dir="other/packs")
        self.assertGreaterEqual(len(asked), 1)
        self.assertEqual(path.read_bytes(), before)
        from app.server import _write_curbpack

        _write_curbpack(repo, ["cra-baseline", "other"])
        self.assertGreaterEqual(len(asked), 2)
        self.assertEqual(path.read_bytes(), before)
        document_base._ASK = lambda dialog: {"upgrade": True, "stop_asking": False, "revert": False}
        save_directory_fields(repo, packs_dir="other/packs")
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["packs_dir"], "other/packs")
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)
        self.assertNotIn("load_path", stored)
        path.write_text(dump_text(_curbpack()), encoding="utf-8")
        _write_curbpack(repo, ["cra-baseline", "other"])
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["packs"], ["cra-baseline", "other"])
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)
        self.assertNotIn("load_path", stored)

    def test_add_check_refuses_an_older_curbpack_and_writes_nothing(self):
        """GEN1-R04: curbcheck --add-check refuses an older curbpack.json, writes nothing, and exits non-zero."""
        repo = self._workspace()
        path = repo / "curbpack.json"
        before = path.read_bytes()
        descriptor = self.root / "descriptor.json"
        write_json(descriptor, _description())
        with self.assertRaises(ModelError):
            add_check(repo, descriptor)
        self.assertEqual(path.read_bytes(), before)
        self.assertFalse((repo / "check_configs" / "docs_exist.json").is_file())
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = checks_main(["--add-check", str(descriptor), "--repo", str(repo)])
        self.assertNotEqual(code, 0)
        self.assertIn("must be updated", stdout.getvalue() + stderr.getvalue())
        self.assertEqual(path.read_bytes(), before)
        self.assertFalse((repo / "check_configs" / "docs_exist.json").is_file())

    def test_add_check_on_a_current_file_writes_format_version_first(self):
        """GEN1-R03: --add-check on a current curbpack.json writes the newest format through CurbpackConfig."""
        document = _curbpack()
        document["format_version"] = 1
        repo = self._workspace(document)
        path = repo / "curbpack.json"
        descriptor = self.root / "descriptor.json"
        write_json(descriptor, _description())
        asked = self._ask(upgrade=True)
        add_check(repo, descriptor)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(asked, [])
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["check_configs"], ["check_configs/docs_exist.json"])
        self.assertTrue((repo / "check_configs" / "docs_exist.json").is_file())
