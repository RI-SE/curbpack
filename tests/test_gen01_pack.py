"""GEN-01 Task 2. Pack is the only reader and the only writer of pack.json.

GEN1-R01, GEN1-R02, GEN1-R03, GEN1-R04. Opening does not ask and does not write.
Without a change there is no save. A dirty upgraded save asks. Seal saves
pack.json and does not write Requirement files. format_version is first.
A prefix-first Requirement file changes the pack directory digest. pack.json
is hashed as canonical JSON, so its key order does not.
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
from common.canonical import pack_directory_digest
from common.errors import ModelError
from common.jsonio import dump_document_text, dump_text, write_json
from common.signing import generate_keypair
from common.store import load_pack, read_pack, save_pack, save_requirement
from checks.defaults import created_curbpack
from discovery.door import set_open_repo
from discovery.repos import add_repo, load_repos, save_repos
from models.pydantic import Pack
from models.pydantic import base as document_base
from requirements.workspace import export_pack
from studio.pack.impl.editing import seal_pack_directory
from studio.pack.impl.editing import read_pack_seal

PACK = {
    "id": "pack",
    "name": "House pack",
    "version": "1",
    "namespace": "RISE/pack",
    "status": "draft",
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
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode()


def _truncated_prefix_pack(*, pack_id: str, name: str, version: str, namespace: str) -> str:
    return (
        '{"format_version":'
        + (" " * 24)
        + f'1, "id": "{pack_id}", "name": "{name}", "version": "{version}", '
        + f'"namespace": "{namespace}", "status": "draft"}}\n'
    )


def _starts_with_format_version(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    stored = json.loads(text)
    stripped = text.lstrip()
    return list(stored)[:1] == ["format_version"] and (
        stripped.startswith('{"format_version"') or stripped.startswith('{\n  "format_version"')
    )


class Gen01PackTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        Pack.reset_save_session()

    def _write_pack(self, document: dict, directory: Path | None = None) -> Path:
        folder = directory or self.root
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "pack.json"
        path.write_text(dump_text(document), encoding="utf-8")
        return path

    def _product(self, document: dict | None = None, *, pack_id: str = "pack") -> tuple[Path, Path]:
        repo = self.root / "widget"
        repo.mkdir()
        (repo / "README.md").write_text("hello\n", encoding="utf-8")
        pack_dir = repo / "tree" / "packs" / pack_id / "1"
        pack_dir.mkdir(parents=True)
        write_json(
            repo / "curbpack.json",
            created_curbpack(
                packs=[pack_id],
                packs_dir="tree/packs",
                claims_dir="kept/claims",
                results_dir="runs/out",
                reports_dir="signed/reports",
            ),
        )
        if document is not None:
            self._write_pack(document, pack_dir)
        save_repos(self.root, add_repo(self.root, load_repos(self.root), name="Widget", path=str(repo)))
        set_open_repo(self.root, "widget")
        return repo, pack_dir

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

    def test_read_pack_loads_through_pack_and_keeps_the_path(self):
        """GEN1-R01, GEN1-R02: production Pack load goes through Pack and keeps the path."""
        path = self._write_pack(dict(PACK))
        before = path.read_bytes()
        model, read_version, current_version = read_pack(path)
        self.assertIsInstance(model, Pack)
        self.assertEqual(model.load_path, path)
        self.assertFalse(model.dirty)
        self.assertTrue(model.upgraded)
        self.assertEqual(read_version, 0)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)

    def test_load_pack_still_returns_a_dict_for_read_only_callers(self):
        """GEN1-R02: load_pack may still return a dict. The class remains the reader."""
        path = self._write_pack(dict(PACK))
        loaded = load_pack(path)
        self.assertIsInstance(loaded, dict)
        self.assertEqual(loaded["id"], "pack")
        self.assertEqual(loaded["name"], "House pack")
        self.assertNotIn("dirty", loaded)
        self.assertNotIn("upgraded", loaded)
        self.assertNotIn("load_path", loaded)
        model, _read_version, _current_version = read_pack(path)
        self.assertIsInstance(model, Pack)
        self.assertEqual(model.load_path, path)

    def test_read_pack_searches_a_sorted_version_1_file(self):
        """GEN1-R01: read_pack uses the compatibility search when format_version is not first."""
        document = dict(PACK)
        document["description"] = "House pack"
        document["format_version"] = 1
        path = self._write_pack(document)
        before = path.read_bytes()
        self.assertFalse(before.lstrip().startswith(b'{\n  "format_version"'))
        model, read_version, current_version = read_pack(path)
        self.assertIsInstance(model, Pack)
        self.assertEqual(model.load_path, path)
        self.assertFalse(model.dirty)
        self.assertFalse(model.upgraded)
        self.assertEqual(read_version, 1)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)

    def test_read_pack_rejects_a_truncated_format_version_prefix(self):
        """GEN1-R01: read_pack rejects a prefix that names format_version and yields no integer."""
        path = self.root / "pack.json"
        path.write_text(
            _truncated_prefix_pack(
                pack_id="pack", name="House pack", version="1", namespace="RISE/pack"
            ),
            encoding="utf-8",
        )
        before = path.read_bytes()
        with self.assertRaises(ModelError) as raised:
            read_pack(path)
        self.assertEqual(raised.exception.field, "format_version")
        self.assertEqual(path.read_bytes(), before)

    def test_opening_an_older_pack_does_not_ask_or_write(self):
        """GEN1-R04: opening an older pack.json does not ask and does not write."""
        _repo, pack_dir = self._product(dict(PACK))
        path = pack_dir / "pack.json"
        before = path.read_bytes()
        page = _page(self._serve() + "/requirements?repo=widget")
        self.assertIn("<h1>Pack Sources</h1>", page)
        self.assertIn("House pack", page)
        self.assertIn('data-document="pack"', page)
        self.assertNotIn("Convert pack/pack.json", page)
        self.assertEqual(path.read_bytes(), before)
        _post(
            self._serve() + "/format-upgrade",
            {
                "kind": "pack",
                "repo": "widget",
                "pack": "pack",
                "format_upgrade": "upgrade",
                "next": "/requirements?repo=widget",
            },
        )
        self.assertEqual(path.read_bytes(), before)

    def test_pack_sources_does_not_load_a_pack_json_that_pack_rejects(self):
        """GEN1-R01: Pack Sources reads pack.json only through Pack."""
        _repo, pack_dir = self._product()
        path = pack_dir / "pack.json"
        path.write_text(
            _truncated_prefix_pack(
                pack_id="pack",
                name="Rejected Pack",
                version="1",
                namespace="RISE/pack",
            ),
            encoding="utf-8",
        )
        before = path.read_bytes()
        with self.assertRaises(ModelError):
            Pack.from_file(path)
        page = _page(self._serve() + "/requirements?repo=widget")
        self.assertNotIn("Rejected Pack", page)
        if "<h1>Pack Sources</h1>" in page:
            self.assertNotIn('data-name="Rejected Pack"', page)
        else:
            self.assertIn("pack: field format_version: expected 1, or absent", page)
        self.assertEqual(path.read_bytes(), before)

    def test_pack_editor_does_not_load_a_pack_json_that_pack_rejects(self):
        """GEN1-R01: Pack Editor locates pack.json only through Pack."""
        _repo, pack_dir = self._product()
        path = pack_dir / "pack.json"
        path.write_text(
            _truncated_prefix_pack(
                pack_id="pack",
                name="Rejected Pack",
                version="1",
                namespace="RISE/pack",
            ),
            encoding="utf-8",
        )
        before = path.read_bytes()
        with self.assertRaises(ModelError):
            Pack.from_file(path)
        page = _page(self._serve() + "/requirements?document=pack&repo=widget")
        self.assertNotIn("Rejected Pack", page)
        if "<h1>Pack Editor</h1>" not in page:
            self.assertIn("format_version: expected 1, or absent", page)
        self.assertEqual(path.read_bytes(), before)

    def test_check_page_does_not_read_a_pack_json_that_pack_rejects(self):
        """GEN1-R01: the Check page reads pack.json only through Pack."""
        repo = self.root / "widget"
        repo.mkdir()
        pack_dir = repo / "curbpack" / "packs" / "flat-pack"
        pack_dir.mkdir(parents=True)
        write_json(
            repo / "curbpack.json",
            created_curbpack(packs=["flat-pack"]),
        )
        path = pack_dir / "pack.json"
        path.write_text(
            _truncated_prefix_pack(
                pack_id="flat-pack",
                name="flat-pack",
                version="9.9.9",
                namespace="RISE/flat-pack",
            ),
            encoding="utf-8",
        )
        before = path.read_bytes()
        save_repos(self.root, add_repo(self.root, load_repos(self.root), name="Widget", path=str(repo)))
        with self.assertRaises(ModelError):
            Pack.from_file(path)
        page = _page(self._serve() + "/check?repo=widget")
        self.assertNotIn("9.9.9", page)
        if "<h1>Check</h1>" not in page:
            self.assertIn("format_version: expected 1, or absent", page)
        self.assertEqual(path.read_bytes(), before)

    def test_export_does_not_read_a_pack_json_that_pack_rejects(self):
        """GEN1-R01: export reads pack.json only through Pack."""
        path = self.root / "pack.json"
        path.write_text(
            _truncated_prefix_pack(
                pack_id="pack", name="House pack", version="1", namespace="RISE/pack"
            ),
            encoding="utf-8",
        )
        save_requirement(
            self.root,
            {
                "id": "REQ-A",
                "pack_id": "pack",
                "namespace": "RISE/pack",
                "source": {
                    "framework": "CRA",
                    "instrument": "Annex",
                    "identifier": "VII.3",
                    "language": "en",
                    "url": "https://example.invalid/cra",
                },
                "references": [{"nr": 1, "locator": "VII.3", "law_text": "Assess the risk."}],
            },
        )
        destination = self.root / "export"
        destination.mkdir()
        with self.assertRaises(ModelError):
            Pack.from_file(path)
        with self.assertRaises(ModelError):
            export_pack(self.root, destination)
        self.assertEqual(list(destination.iterdir()), [])

    def test_creating_a_pack_writes_format_version_first(self):
        """GEN1-R03, GEN1-R04: creating a Pack writes the newest format through Pack."""
        repo, _pack_dir = self._product()
        asked = self._ask(upgrade=True)
        _post(
            self._serve() + "/requirements/documents",
            {
                "repo": "widget",
                "name": "House Pack",
                "official_name": "",
                "url": "",
            },
        )
        path = repo / "tree" / "packs" / "house-pack" / "0.1.0" / "pack.json"
        self.assertTrue(path.is_file())
        # Pack create has no load path. A Pack ask would set can_revert false.
        # Saving the older curbpack.json that lists the new pack may ask with can_revert true.
        self.assertFalse(any(not dialog.get("can_revert") for dialog in asked))
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["name"], "House Pack")
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)
        self.assertNotIn("load_path", stored)

    def test_updating_an_older_pack_asks_and_writes_the_newest_format(self):
        """GEN1-R03, GEN1-R04: a Pack edit save asks and writes the newest format."""
        document = dict(PACK)
        document["description"] = "House pack"
        _repo, pack_dir = self._product(document)
        path = pack_dir / "pack.json"
        before = path.read_bytes()
        asked = self._ask(upgrade=False)
        base = self._serve()
        _post(
            base + "/requirements/documents",
            {
                "repo": "widget",
                "action": "update",
                "pack": "pack",
                "name": "Changed pack",
                "official_name": "",
                "url": "",
                "adapter_id": "manual",
            },
        )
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
        _post(
            base + "/requirements/documents",
            {
                "repo": "widget",
                "action": "update",
                "pack": "pack",
                "name": "Changed pack",
                "official_name": "",
                "url": "",
                "adapter_id": "manual",
            },
        )
        self.assertEqual(len(asked), 1)
        self.assertTrue(asked[0].get("recommend_upgrade"))
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["name"], "Changed pack")
        self.assertEqual(stored["description"], "House pack")
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)

    def test_unchanged_pack_save_does_not_write(self):
        """GEN1-R04: without a change there is no save, including an upgraded load."""
        path = self._write_pack(dict(PACK))
        before = path.read_bytes()
        loaded = load_pack(path)
        save_pack(path.parent, loaded)
        self.assertEqual(path.read_bytes(), before)

    def test_dirty_upgraded_pack_save_does_not_write_without_accept(self):
        """GEN1-R04: a dirty upgraded Pack save asks and does not write on decline."""
        path = self._write_pack(dict(PACK))
        pack = Pack.from_file(path)
        pack.name = "changed"
        before = path.read_bytes()
        asked = []

        def ask(dialog):
            asked.append(dialog)
            return {"upgrade": False, "stop_asking": False, "revert": False}

        pack.save(ask=ask)
        self.assertEqual(len(asked), 1)
        self.assertTrue(asked[0].get("recommend_upgrade"))
        self.assertEqual(path.read_bytes(), before)
        document_base._ASK = ask
        self.addCleanup(lambda: setattr(document_base, "_ASK", None))
        save_pack(path.parent, pack.model_dump())
        self.assertGreaterEqual(len(asked), 2)
        self.assertEqual(path.read_bytes(), before)

    def test_accepted_pack_save_writes_format_version_first(self):
        """GEN1-R03: Pack save writes format_version first to the kept path."""
        document = dict(PACK)
        document["description"] = "House pack"
        path = self._write_pack(document)
        pack = Pack.from_file(path)
        pack.name = "changed"

        def ask(dialog):
            return {"upgrade": True, "stop_asking": False, "revert": False}

        pack.save(ask=ask)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["name"], "changed")
        self.assertFalse(pack.dirty)
        self.assertFalse(pack.upgraded)
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)
        self.assertNotIn("load_path", stored)

    def test_save_pack_asks_and_writes_the_newest_format_after_a_change(self):
        """GEN1-R03, GEN1-R04: save_pack uses the same ask-and-save procedure."""
        document = dict(PACK)
        document["description"] = "House pack"
        path = self._write_pack(document)
        pack = Pack.from_file(path)
        pack.name = "changed"
        asked = self._ask(upgrade=True)
        save_pack(path.parent, pack.model_dump())
        self.assertEqual(len(asked), 1)
        self.assertTrue(asked[0].get("recommend_upgrade"))
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["name"], "changed")

    def test_prefix_first_requirement_bytes_change_the_directory_digest(self):
        """GEN1-R03: Requirement bytes are hashed as stored, so prefix-first bytes change the digest."""
        document = dict(PACK)
        document["description"] = "House pack"
        document["format_version"] = 1
        requirement = {
            "id": "REQ-A",
            "pack_id": "pack",
            "namespace": "RISE/pack",
            "applicability": "House pack",
            "format_version": 1,
            "source": {
                "framework": "CRA",
                "instrument": "Annex",
                "identifier": "VII.3",
                "language": "en",
                "url": "https://example.invalid/cra",
            },
            "references": [{"nr": 1, "locator": "VII.3", "law_text": "Assess the risk."}],
        }
        sorted_requirement = dump_text(requirement)
        prefix_requirement = dump_document_text(requirement)
        self.assertNotEqual(sorted_requirement, prefix_requirement)
        order_sorted = self.root / "order-sorted"
        order_prefix = self.root / "order-prefix"
        order_sorted.mkdir()
        order_prefix.mkdir()
        (order_sorted / "pack.json").write_text(dump_text(document), encoding="utf-8")
        (order_prefix / "pack.json").write_text(dump_document_text(document), encoding="utf-8")
        (order_sorted / "REQ-A.json").write_text(sorted_requirement, encoding="utf-8")
        (order_prefix / "REQ-A.json").write_text(sorted_requirement, encoding="utf-8")
        self.assertNotEqual(
            (order_sorted / "pack.json").read_bytes(),
            (order_prefix / "pack.json").read_bytes(),
        )
        self.assertEqual(pack_directory_digest(order_sorted), pack_directory_digest(order_prefix))
        same_pack = dump_document_text(document)
        sorted_dir = self.root / "sorted"
        prefix_dir = self.root / "prefix"
        sorted_dir.mkdir()
        prefix_dir.mkdir()
        (sorted_dir / "pack.json").write_text(same_pack, encoding="utf-8")
        (prefix_dir / "pack.json").write_text(same_pack, encoding="utf-8")
        (sorted_dir / "REQ-A.json").write_text(sorted_requirement, encoding="utf-8")
        (prefix_dir / "REQ-A.json").write_text(prefix_requirement, encoding="utf-8")
        self.assertNotEqual(pack_directory_digest(sorted_dir), pack_directory_digest(prefix_dir))

    def test_pack_seal_saves_only_pack_json_in_the_newest_format(self):
        """GEN1-R04: Pack Seal saves pack.json and does not write Requirement files."""
        private, public = generate_keypair()
        document = dict(PACK)
        document["description"] = "House pack"
        path = self._write_pack(document)
        requirement = {
            "id": "REQ-A",
            "pack_id": "pack",
            "namespace": "RISE/pack",
            "source": {
                "framework": "CRA",
                "instrument": "Annex",
                "identifier": "VII.3",
                "language": "en",
                "url": "https://example.invalid/cra",
            },
            "references": [{"nr": 1, "locator": "VII.3", "law_text": "Assess the risk."}],
        }
        save_requirement(self.root, requirement)
        req_path = self.root / "REQ-A.json"
        req_before = req_path.read_bytes()
        pack_before = path.read_bytes()
        asked = self._ask(upgrade=False)
        seal_pack_directory(
            self.root, name="Ada", private_key=private, at="2026-12-20T12:00:00Z"
        )
        self.assertEqual(len(asked), 1)
        self.assertTrue(asked[0].get("recommend_upgrade"))
        self.assertEqual(path.read_bytes(), pack_before)
        self.assertEqual(req_path.read_bytes(), req_before)
        asked.clear()
        document_base._ASK = lambda dialog: asked.append(dialog) or {
            "upgrade": True,
            "stop_asking": False,
            "revert": False,
        }
        seal_pack_directory(
            self.root, name="Ada", private_key=private, at="2026-12-20T12:00:00Z"
        )
        self.assertEqual(len(asked), 1)
        self.assertTrue(asked[0].get("recommend_upgrade"))
        self.assertEqual(req_path.read_bytes(), req_before)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertIn("signed", stored)
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)
        self.assertNotIn("load_path", stored)
        self.assertTrue(read_pack_seal(self.root, {"Ada": public})["verifiable"])
