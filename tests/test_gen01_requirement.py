"""GEN-01 Task 3. Requirement is the only reader and the only writer of a Requirement file.

GEN1-R01, GEN1-R02, GEN1-R03, GEN1-R04. Opening does not ask and does not write.
Without a change there is no save. A dirty upgraded save asks. format_version
is first. A signed version-0 Requirement that load converted still verifies
against the saved representation while dirty is false.
"""

from __future__ import annotations

import base64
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
from common.canonical import version_digest
from common.errors import ModelError
from common.jsonio import dump_text, read_json, write_json
from common.signing import generate_keypair, read_signature, sign_object
from common.store import load_requirement, read_requirement, save_requirement
from discovery.door import created_curbpack, set_open_repo
from discovery.repos import add_repo, load_repos, save_repos
from models.pydantic import base as document_base
from models.pydantic.requirement import Requirement
from requirements.editing import save_working_requirement
from requirements.extract.pipeline import draft_pack
from common.validate import validate_pack, validate_requirement

REQUIREMENT = {
    "id": "REQ-A",
    "pack_id": "cra-baseline",
    "namespace": "RISE/CRA baseline",
    "applicability": "House pack",
    "source": {
        "framework": "EU",
        "instrument": "CRA",
        "identifier": "CELEX:32024R2847",
        "language": "en",
        "url": "https://example.invalid/cra",
    },
    "references": [{"nr": 1, "locator": "VII.1(a)", "law_text": "its intended purpose"}],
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


def _truncated_prefix_requirement() -> str:
    return (
        '{"format_version":'
        + (" " * 24)
        + '1, "id": "REQ-A", "pack_id": "cra-baseline", '
        + '"namespace": "RISE/CRA baseline", "applicability": "House pack", "source": {'
        + '"framework": "EU", "instrument": "CRA", '
        + '"identifier": "CELEX:32024R2847", "language": "en", '
        + '"url": "https://example.invalid/cra"}, '
        + '"references": [{"nr": 1, "locator": "VII.1(a)", '
        + '"law_text": "its intended purpose"}]}\n'
    )


def _starts_with_format_version(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    stored = json.loads(text)
    stripped = text.lstrip()
    return list(stored)[:1] == ["format_version"] and (
        stripped.startswith('{"format_version"') or stripped.startswith('{\n  "format_version"')
    )


def _pack() -> dict:
    document = validate_pack(draft_pack())
    document.pop("format_version", None)
    return document


class Gen01RequirementTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        Requirement.reset_save_session()

    def _write_requirement(self, document: dict, directory: Path | None = None) -> Path:
        folder = directory or self.root
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{document['id']}.json"
        path.write_text(dump_text(document), encoding="utf-8")
        return path

    def _workspace(self, requirement: dict | None = None) -> tuple[Path, Path]:
        repo = self.root / "widget"
        repo.mkdir()
        (repo / "README.md").write_text("hello\n", encoding="utf-8")
        pack = _pack()
        pack_dir = repo / "tree" / "packs" / "cra-baseline" / pack["version"]
        pack_dir.mkdir(parents=True)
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
        write_json(pack_dir / "pack.json", pack)
        self._write_requirement(requirement or dict(REQUIREMENT), pack_dir)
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

    def test_read_requirement_loads_through_requirement_and_keeps_the_path(self):
        """GEN1-R01, GEN1-R02: production Requirement load goes through Requirement and keeps the path."""
        path = self._write_requirement(dict(REQUIREMENT))
        before = path.read_bytes()
        model, read_version, current_version = read_requirement(path)
        self.assertIsInstance(model, Requirement)
        self.assertEqual(model.load_path, path)
        self.assertFalse(model.dirty)
        self.assertTrue(model.upgraded)
        self.assertEqual(read_version, 0)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)

    def test_load_requirement_still_returns_a_dict_for_read_only_callers(self):
        """GEN1-R02: load_requirement may still return a dict. The class remains the reader."""
        path = self._write_requirement(dict(REQUIREMENT))
        loaded = load_requirement(path)
        self.assertIsInstance(loaded, dict)
        self.assertEqual(loaded["id"], "REQ-A")
        self.assertNotIn("dirty", loaded)
        self.assertNotIn("upgraded", loaded)
        self.assertNotIn("load_path", loaded)
        model, _read_version, _current_version = read_requirement(path)
        self.assertIsInstance(model, Requirement)
        self.assertEqual(model.load_path, path)

    def test_read_requirement_searches_a_sorted_version_1_file(self):
        """GEN1-R01: read_requirement uses the compatibility search when format_version is not first."""
        document = dict(REQUIREMENT)
        document["format_version"] = 1
        path = self.root / "REQ-A.json"
        path.write_text(
            json.dumps(document, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        before = path.read_bytes()
        self.assertFalse(before.lstrip().startswith(b'{\n  "format_version"'))
        model, read_version, current_version = read_requirement(path)
        self.assertIsInstance(model, Requirement)
        self.assertEqual(model.load_path, path)
        self.assertFalse(model.dirty)
        self.assertFalse(model.upgraded)
        self.assertEqual(read_version, 1)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)

    def test_read_requirement_rejects_a_truncated_format_version_prefix(self):
        """GEN1-R01: read_requirement rejects a prefix that names format_version and yields no integer."""
        path = self.root / "REQ-A.json"
        path.write_text(_truncated_prefix_requirement(), encoding="utf-8")
        before = path.read_bytes()
        with self.assertRaises(ModelError) as raised:
            read_requirement(path)
        self.assertEqual(raised.exception.field, "format_version")
        self.assertEqual(path.read_bytes(), before)

    def test_opening_an_older_requirement_does_not_ask_or_write(self):
        """GEN1-R04: opening an older Requirement does not ask and does not write."""
        _repo, pack_dir = self._workspace()
        path = pack_dir / "REQ-A.json"
        before = path.read_bytes()
        base = self._serve()
        page = _page(
            base + "/requirements/requirement/REQ-A?repo=widget&pack=cra-baseline"
        )
        self.assertIn("<h1>REQ-A</h1>", page)
        self.assertNotIn("Convert REQ-A.json", page)
        self.assertNotIn('class="format-upgrade"', page)
        self.assertEqual(path.read_bytes(), before)
        _post(
            base + "/format-upgrade",
            {
                "kind": "requirement",
                "repo": "widget",
                "pack": "cra-baseline",
                "requirement": "REQ-A",
                "format_upgrade": "upgrade",
                "next": "/requirements/requirement/REQ-A?repo=widget&pack=cra-baseline",
            },
        )
        self.assertEqual(path.read_bytes(), before)

    def test_requirement_editor_does_not_load_a_file_that_requirement_rejects(self):
        """GEN1-R01: the Requirement editor reads a Requirement file only through Requirement."""
        _repo, pack_dir = self._workspace()
        path = pack_dir / "REQ-A.json"
        path.write_text(_truncated_prefix_requirement(), encoding="utf-8")
        before = path.read_bytes()
        with self.assertRaises(ModelError):
            Requirement.from_file(path)
        page = _page(
            self._serve() + "/requirements/requirement/REQ-A?repo=widget&pack=cra-baseline"
        )
        self.assertNotIn("its intended purpose", page)
        self.assertNotIn("<h1>REQ-A</h1>", page)
        self.assertIn("format_version", page)
        self.assertEqual(path.read_bytes(), before)

    def test_creating_a_requirement_writes_format_version_first(self):
        """GEN1-R03, GEN1-R04: creating a Requirement writes the newest format through Requirement."""
        asked = self._ask(upgrade=True)
        save_requirement(self.root, dict(REQUIREMENT))
        path = self.root / "REQ-A.json"
        self.assertTrue(path.is_file())
        self.assertEqual(asked, [])
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["id"], "REQ-A")
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)
        self.assertNotIn("load_path", stored)

    def test_unchanged_requirement_save_does_not_write(self):
        """GEN1-R04: without a change there is no save, including an upgraded load."""
        path = self._write_requirement(dict(REQUIREMENT))
        before = path.read_bytes()
        loaded = load_requirement(path)
        save_requirement(path.parent, loaded)
        self.assertEqual(path.read_bytes(), before)

    def test_dirty_upgraded_requirement_save_does_not_write_without_accept(self):
        """GEN1-R04: a dirty upgraded Requirement save asks and does not write on decline."""
        path = self._write_requirement(dict(REQUIREMENT))
        requirement = Requirement.from_file(path)
        requirement.note = "changed"
        before = path.read_bytes()
        asked = []

        def ask(dialog):
            asked.append(dialog)
            return {"upgrade": False, "stop_asking": False, "revert": False}

        requirement.save(ask=ask)
        self.assertEqual(len(asked), 1)
        self.assertTrue(asked[0].get("recommend_upgrade"))
        self.assertEqual(path.read_bytes(), before)
        document_base._ASK = ask
        self.addCleanup(lambda: setattr(document_base, "_ASK", None))
        changed = requirement.model_dump()
        save_requirement(path.parent, changed)
        self.assertGreaterEqual(len(asked), 2)
        self.assertEqual(path.read_bytes(), before)

    def test_accepted_requirement_save_writes_format_version_first(self):
        """GEN1-R03: Requirement save writes format_version first to the kept path."""
        path = self._write_requirement(dict(REQUIREMENT))
        requirement = Requirement.from_file(path)
        requirement.note = "changed"

        def ask(dialog):
            return {"upgrade": True, "stop_asking": False, "revert": False}

        requirement.save(ask=ask)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["note"], "changed")
        self.assertFalse(requirement.dirty)
        self.assertFalse(requirement.upgraded)
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)
        self.assertNotIn("load_path", stored)

    def test_save_requirement_asks_and_writes_the_newest_format_after_a_change(self):
        """GEN1-R03, GEN1-R04: save_requirement uses the same ask-and-save procedure."""
        path = self._write_requirement(dict(REQUIREMENT))
        requirement = Requirement.from_file(path)
        requirement.note = "changed"
        asked = self._ask(upgrade=True)
        save_requirement(path.parent, requirement.model_dump())
        self.assertEqual(len(asked), 1)
        self.assertTrue(asked[0].get("recommend_upgrade"))
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["note"], "changed")

    def test_save_working_requirement_asks_and_writes_the_newest_format(self):
        """GEN1-R03, GEN1-R04: save_working_requirement uses the same ask-and-save procedure."""
        path = self._write_requirement(dict(REQUIREMENT))
        edited = dict(REQUIREMENT)
        edited["note"] = "Kept on the newest format."
        asked = self._ask(upgrade=False)
        save_working_requirement(
            path.parent,
            edited,
            expected_digest=version_digest(read_json(path)),
        )
        self.assertEqual(len(asked), 1)
        self.assertTrue(asked[0].get("recommend_upgrade"))
        self.assertEqual(path.read_bytes(), dump_text(REQUIREMENT).encode("utf-8"))
        asked.clear()
        document_base._ASK = lambda dialog: asked.append(dialog) or {
            "upgrade": True,
            "stop_asking": False,
            "revert": False,
        }
        save_working_requirement(
            path.parent,
            edited,
            expected_digest=version_digest(read_json(path)),
        )
        self.assertEqual(len(asked), 1)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["note"], "Kept on the newest format.")

    def test_updating_an_older_requirement_asks_and_writes_the_newest_format(self):
        """GEN1-R03, GEN1-R04: a Requirement edit save asks and writes the newest format."""
        _repo, pack_dir = self._workspace()
        path = pack_dir / "REQ-A.json"
        before = path.read_bytes()
        asked = self._ask(upgrade=False)
        base = self._serve()
        _post(
            base + "/requirements/requirement/REQ-A",
            {
                "repo": "widget",
                "pack": "cra-baseline",
                "present": "note",
                "note": "Changed note.",
                "expected_digest": version_digest(read_json(path)),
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
            base + "/requirements/requirement/REQ-A",
            {
                "repo": "widget",
                "pack": "cra-baseline",
                "present": "note",
                "note": "Changed note.",
                "expected_digest": version_digest(read_json(path)),
            },
        )
        self.assertEqual(len(asked), 1)
        self.assertTrue(asked[0].get("recommend_upgrade"))
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["note"], "Changed note.")
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)

    def test_signed_converted_requirement_still_verifies(self):
        """GEN1-R04: a signed version-0 Requirement that load converted still verifies while dirty is false."""
        private, public = generate_keypair()
        document = validate_requirement(dict(REQUIREMENT))
        document.pop("format_version", None)
        signed = sign_object(
            document, name="Ada", private_key=private, at="2026-12-21T09:00:00Z"
        )
        path = self._write_requirement(signed)
        before = path.read_bytes()
        model, read_version, _current = read_requirement(path)
        self.assertEqual(read_version, 0)
        self.assertTrue(model.upgraded)
        self.assertFalse(model.dirty)
        self.assertTrue(model.is_signed())
        reading = read_signature(read_json(path), {"Ada": public}, what="requirement")
        self.assertTrue(reading["verifiable"])
        self.assertEqual(path.read_bytes(), before)
        _repo, pack_dir = self._workspace(signed)
        keys = self.root / "keys"
        keys.mkdir()
        write_json(
            keys / "keys.json",
            {
                "keys": [
                    {
                        "name": "Ada",
                        "private": base64.b64encode(private).decode("ascii"),
                        "public": base64.b64encode(public).decode("ascii"),
                    }
                ]
            },
        )
        page = _page(
            self._serve() + "/requirements/requirement/REQ-A?repo=widget&pack=cra-baseline"
        )
        self.assertIn("<h1>REQ-A</h1>", page)
        self.assertIn('data-signature="valid"', page)
        self.assertEqual((pack_dir / "REQ-A.json").read_bytes(), dump_text(signed).encode("utf-8"))
