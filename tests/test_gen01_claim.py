"""GEN-01 Task 4. Claim is the only reader and the only writer of a Claim file.

GEN1-R01, GEN1-R02, GEN1-R03, GEN1-R04. Opening does not ask and does not write.
Without a change there is no save. A dirty upgraded save asks. format_version
is first. write_claim and rollback write through Claim. A signed version-0
Claim that load converted still verifies against the saved representation
while dirty is false.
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
from claims.bind import build_claim, write_claim
from common.canonical import version_digest
from common.errors import ModelError
from common.jsonio import dump_text, read_json, write_json
from common.signing import generate_keypair, read_signature, sign_object
from common.store import load_claim, read_claim, save_claim
from discovery.door import created_curbpack, set_open_repo
from discovery.repos import add_repo, load_repos, save_repos
from models.pydantic import base as document_base
from models.pydantic.claim import Claim
from requirements.extract.pipeline import draft_pack
from studio.review.impl.items import remember_studio_edit, rollback_pending, write_items

REQUIREMENT = {
    "id": "REQ-A",
    "pack_id": "cra-baseline",
    "namespace": "RISE/CRA baseline",
    "status": "draft",
    "source": {
        "framework": "EU",
        "instrument": "CRA",
        "identifier": "CELEX:32024R2847",
        "language": "en",
        "url": "https://example.invalid/cra",
    },
    "references": [{"nr": 1, "locator": "VII.1(a)", "law_text": "its intended purpose"}],
}


def _claim() -> dict:
    claim = build_claim(
        claim_id="claim-a",
        requirement=REQUIREMENT,
        source="documents",
        args={"path": "README.md"},
        checks=[{"check": "exist", "args": {"paths": ["README.md"]}}],
        description="The file is the evidence.",
    )
    claim.pop("format_version", None)
    return claim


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


def _starts_with_format_version(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    stored = json.loads(text)
    stripped = text.lstrip()
    return list(stored)[:1] == ["format_version"] and (
        stripped.startswith('{"format_version"') or stripped.startswith('{\n  "format_version"')
    )


def _truncated_prefix_claim(document: dict | None = None) -> str:
    body = json.dumps(document or _claim(), ensure_ascii=False)
    return '{"format_version":' + (" " * 24) + "1, " + body[1:] + "\n"


class Gen01ClaimTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        Claim.reset_save_session()

    def _write_claim(self, document: dict, directory: Path | None = None) -> Path:
        folder = directory or self.root
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{document['id']}.json"
        path.write_text(dump_text(document), encoding="utf-8")
        return path

    def _workspace(self, claim: dict | None = None) -> tuple[Path, Path]:
        repo = self.root / "widget"
        repo.mkdir()
        (repo / "README.md").write_text("hello\n", encoding="utf-8")
        pack = draft_pack()
        pack.pop("format_version", None)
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
        write_json(pack_dir / "REQ-A.json", dict(REQUIREMENT))
        claims_dir = repo / "kept" / "claims"
        self._write_claim(claim or _claim(), claims_dir)
        save_repos(self.root, add_repo(self.root, load_repos(self.root), name="Widget", path=str(repo)))
        set_open_repo(self.root, "widget")
        return repo, claims_dir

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

    def test_read_claim_loads_through_claim_and_keeps_the_path(self):
        """GEN1-R01, GEN1-R02: production Claim load goes through Claim and keeps the path."""
        path = self._write_claim(_claim())
        before = path.read_bytes()
        model, read_version, current_version = read_claim(path)
        self.assertIsInstance(model, Claim)
        self.assertEqual(model.load_path, path)
        self.assertFalse(model.dirty)
        self.assertTrue(model.upgraded)
        self.assertEqual(read_version, 0)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)

    def test_load_claim_still_returns_a_dict_for_read_only_callers(self):
        """GEN1-R02: load_claim may still return a dict. The class remains the reader."""
        path = self._write_claim(_claim())
        loaded = load_claim(path)
        self.assertIsInstance(loaded, dict)
        self.assertEqual(loaded["id"], "claim-a")
        self.assertNotIn("dirty", loaded)
        self.assertNotIn("upgraded", loaded)
        self.assertNotIn("load_path", loaded)
        model, _read_version, _current_version = read_claim(path)
        self.assertIsInstance(model, Claim)
        self.assertEqual(model.load_path, path)

    def test_read_claim_searches_a_sorted_version_1_file(self):
        """GEN1-R01: read_claim uses the compatibility search when format_version is not first."""
        document = _claim()
        document["format_version"] = 1
        path = self.root / "claim-a.json"
        path.write_text(dump_text(document), encoding="utf-8")
        before = path.read_bytes()
        self.assertFalse(before.lstrip().startswith(b'{\n  "format_version"'))
        model, read_version, current_version = read_claim(path)
        self.assertIsInstance(model, Claim)
        self.assertEqual(model.load_path, path)
        self.assertFalse(model.dirty)
        self.assertFalse(model.upgraded)
        self.assertEqual(read_version, 1)
        self.assertEqual(current_version, 1)
        self.assertEqual(path.read_bytes(), before)

    def test_read_claim_rejects_a_truncated_format_version_prefix(self):
        """GEN1-R01: read_claim rejects a prefix that names format_version and yields no integer."""
        path = self.root / "claim-a.json"
        path.write_text(_truncated_prefix_claim(), encoding="utf-8")
        before = path.read_bytes()
        with self.assertRaises(ModelError) as raised:
            read_claim(path)
        self.assertEqual(raised.exception.field, "format_version")
        self.assertEqual(path.read_bytes(), before)

    def test_opening_an_older_claim_does_not_ask_or_write(self):
        """GEN1-R04: opening an older Claim does not ask and does not write."""
        _repo, claims_dir = self._workspace()
        path = claims_dir / "claim-a.json"
        before = path.read_bytes()
        base = self._serve()
        page = _page(base + "/claims?repo=widget")
        self.assertIn("claim-a", page)
        self.assertNotIn("Convert claim-a.json", page)
        self.assertNotIn('class="format-upgrade"', page)
        self.assertEqual(path.read_bytes(), before)
        _post(
            base + "/format-upgrade",
            {
                "kind": "claim",
                "repo": "widget",
                "claim": "claim-a",
                "format_upgrade": "upgrade",
                "next": "/claims?repo=widget",
            },
        )
        self.assertEqual(path.read_bytes(), before)

    def test_claims_page_does_not_load_a_file_that_claim_rejects(self):
        """GEN1-R01: the Claims page reads a Claim file only through Claim."""
        _repo, claims_dir = self._workspace()
        path = claims_dir / "claim-a.json"
        path.write_text(_truncated_prefix_claim(), encoding="utf-8")
        before = path.read_bytes()
        with self.assertRaises(ModelError):
            Claim.from_file(path)
        page = _page(self._serve() + "/claims?repo=widget")
        self.assertNotIn("The file is the evidence.", page)
        self.assertNotIn('id="claim-claim-a"', page)
        self.assertIn("format_version", page)
        self.assertEqual(path.read_bytes(), before)

    def test_remaining_claim_readers_do_not_load_a_file_that_claim_rejects(self):
        """GEN1-R01: remaining production Claim readers do not read a Claim-rejected file."""
        from common.validate import validate_curbpack_config
        from studio.pack.requirement_editor import _open_claims
        from studio.review.impl.retire import refuse_conflicts
        from studio.review.resolve import _current_claims

        stale = _claim()
        stale["requirement_digest"] = "0" * 64
        repo, claims_dir = self._workspace(stale)
        path = claims_dir / "claim-a.json"
        page_url = "/requirements/requirement/REQ-A?repo=widget&pack=cra-baseline"
        loaded_page = _page(self._serve() + page_url)
        self.assertIn('data-affected-claim="claim-a"', loaded_page)
        path.write_text(_truncated_prefix_claim(stale), encoding="utf-8")
        before = path.read_bytes()
        with self.assertRaises(ModelError):
            Claim.from_file(path)
        ws = Workspace(self.root)
        opened = _open_claims(ws, {"repo": ["widget"]})
        self.assertEqual([item.get("id") for item in opened], [])
        config = validate_curbpack_config(read_json(repo / "curbpack.json"))
        current = _current_claims(repo, config)
        self.assertEqual([item.get("id") for item in current], [])
        parsed = json.loads(path.read_text(encoding="utf-8"))
        report = {
            "remove_retired_checks": True,
            "claims": [parsed],
            "assessments": [
                {
                    "kind": "check",
                    "claim_id": "claim-a",
                    "index": 0,
                    "disposition": "retire",
                    "text": "This check no longer applies.",
                }
            ],
        }
        with self.assertRaises(ModelError):
            refuse_conflicts(report, claims_dir, {})
        page = _page(self._serve() + page_url)
        self.assertNotIn('data-affected-claim="claim-a"', page)
        self.assertEqual(path.read_bytes(), before)

    def test_creating_a_claim_writes_format_version_first(self):
        """GEN1-R03, GEN1-R04: creating a Claim writes the newest format through Claim."""
        asked = self._ask(upgrade=True)
        save_claim(self.root, _claim())
        path = self.root / "claim-a.json"
        self.assertTrue(path.is_file())
        self.assertEqual(asked, [])
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["id"], "claim-a")
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)
        self.assertNotIn("load_path", stored)

    def test_unchanged_claim_save_does_not_write(self):
        """GEN1-R04: without a change there is no save, including an upgraded load."""
        path = self._write_claim(_claim())
        before = path.read_bytes()
        loaded = load_claim(path)
        save_claim(path.parent, loaded)
        self.assertEqual(path.read_bytes(), before)

    def test_dirty_upgraded_claim_save_does_not_write_without_accept(self):
        """GEN1-R04: a dirty upgraded Claim save asks and does not write on decline."""
        path = self._write_claim(_claim())
        claim = Claim.from_file(path)
        claim.description = "Changed evidence."
        before = path.read_bytes()
        asked = []

        def ask(dialog):
            asked.append(dialog)
            return {"upgrade": False, "stop_asking": False, "revert": False}

        claim.save(ask=ask)
        self.assertEqual(len(asked), 1)
        self.assertTrue(asked[0].get("recommend_upgrade"))
        self.assertEqual(path.read_bytes(), before)
        document_base._ASK = ask
        self.addCleanup(lambda: setattr(document_base, "_ASK", None))
        changed = dict(claim.model_dump())
        changed["description"] = "Changed evidence."
        save_claim(path.parent, changed)
        self.assertGreaterEqual(len(asked), 2)
        self.assertEqual(path.read_bytes(), before)

    def test_accepted_claim_save_writes_format_version_first(self):
        """GEN1-R03: Claim save writes format_version first to the kept path."""
        path = self._write_claim(_claim())
        claim = Claim.from_file(path)
        claim.description = "Changed evidence."

        def ask(dialog):
            return {"upgrade": True, "stop_asking": False, "revert": False}

        claim.save(ask=ask)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["description"], "Changed evidence.")
        self.assertFalse(claim.dirty)
        self.assertFalse(claim.upgraded)
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)
        self.assertNotIn("load_path", stored)

    def test_write_claim_asks_and_writes_the_newest_format_after_a_change(self):
        """GEN1-R03, GEN1-R04: write_claim uses the same ask-and-save procedure."""
        path = self._write_claim(_claim())
        before = path.read_bytes()
        asked = self._ask(upgrade=False)
        changed = dict(_claim())
        changed["description"] = "Changed evidence."
        write_claim(path.parent, changed)
        self.assertEqual(len(asked), 1)
        self.assertTrue(asked[0].get("recommend_upgrade"))
        self.assertEqual(path.read_bytes(), before)
        asked.clear()
        document_base._ASK = lambda dialog: asked.append(dialog) or {
            "upgrade": True,
            "stop_asking": False,
            "revert": False,
        }
        write_claim(path.parent, changed)
        self.assertEqual(len(asked), 1)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["description"], "Changed evidence.")
        path.write_text(_truncated_prefix_claim(), encoding="utf-8")
        rejected = path.read_bytes()
        with self.assertRaises(ModelError):
            Claim.from_file(path)
        with self.assertRaises(ModelError):
            write_claim(path.parent, changed)
        self.assertEqual(path.read_bytes(), rejected)

    def test_claim_editor_save_asks_and_writes_the_newest_format(self):
        """GEN1-R03, GEN1-R04: a Claim edit save asks and writes the newest format."""
        _repo, claims_dir = self._workspace()
        path = claims_dir / "claim-a.json"
        before = path.read_bytes()
        asked = self._ask(upgrade=False)
        base = self._serve()
        form = {
            "repo_id": "widget",
            "requirement_id": "REQ-A",
            "source": "documents",
            "severity": "",
            "description": "Changed evidence.",
            "args": '{"path": "README.md"}',
            "checks": '[{"check": "exist", "args": {"paths": ["README.md"]}}]',
        }
        _post(base + "/claims/claim-a", form)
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
        _post(base + "/claims/claim-a", form)
        self.assertEqual(len(asked), 1)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["description"], "Changed evidence.")
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)

    def test_claim_sign_asks_and_writes_the_newest_format(self):
        """GEN1-R03, GEN1-R04: Claim seal save asks and writes the newest format through Claim."""
        _repo, claims_dir = self._workspace()
        path = claims_dir / "claim-a.json"
        before = path.read_bytes()
        asked = self._ask(upgrade=False)
        base = self._serve()
        _post(base + "/claims/claim-a/sign", {"repo_id": "widget", "name": "Ada"})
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
        _post(base + "/claims/claim-a/sign", {"repo_id": "widget", "name": "Ada"})
        self.assertEqual(len(asked), 1)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertIn("signed", stored)
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)
        self.assertNotIn("load_path", stored)

    def test_retire_sign_updates_a_named_claim_through_claim(self):
        """GEN1-R03, GEN1-R04: Review Sign updates a named Claim through Claim in the newest format."""
        from studio.review.impl.retire import apply_pending

        claim = build_claim(
            claim_id="claim-a",
            requirement=REQUIREMENT,
            source="documents",
            args={"path": "README.md"},
            checks=[
                {"check": "exist", "args": {"paths": ["README.md"]}},
                {"check": "exist", "args": {"paths": ["docs/a.md"]}},
            ],
            description="The file is the evidence.",
        )
        claim.pop("format_version", None)
        _repo, claims_dir = self._workspace(claim)
        path = claims_dir / "claim-a.json"
        before = path.read_bytes()
        private, _public = generate_keypair()
        report = {
            "remove_retired_checks": True,
            "claims": [claim],
            "assessments": [
                {
                    "kind": "check",
                    "claim_id": "claim-a",
                    "index": 0,
                    "disposition": "retire",
                    "text": "This check no longer applies.",
                }
            ],
        }
        asked = self._ask(upgrade=False)
        apply_pending(
            report,
            claims_dir,
            {},
            name="Ada",
            private_key=private,
            at="2026-12-21T09:00:00Z",
        )
        self.assertEqual(len(asked), 1)
        self.assertTrue(asked[0].get("recommend_upgrade"))
        self.assertEqual(path.read_bytes(), before)
        asked.clear()
        document_base._ASK = lambda dialog: asked.append(dialog) or {
            "upgrade": True,
            "stop_asking": False,
            "revert": False,
        }
        apply_pending(
            report,
            claims_dir,
            {},
            name="Ada",
            private_key=private,
            at="2026-12-21T09:00:00Z",
        )
        self.assertEqual(len(asked), 1)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["checks"], [claim["checks"][1]])
        self.assertIn("signed", stored)
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)

    def test_rollback_writes_the_claim_through_claim(self):
        """GEN1-R03, GEN1-R04: remediation rollback uses the same ask-and-save procedure."""
        repo = self.root / "repo"
        claims_dir = repo / "claims"
        path = self._write_claim(_claim(), claims_dir)
        original = read_json(path)
        items_path = repo / "review_items.json"
        write_items(items_path, [], marker={"review_locked": True})
        remember_studio_edit(
            items_path,
            original,
            "claims/claim-a.json",
            {"claim_id": "claim-a", "check": "exist"},
        )
        changed = dict(_claim())
        changed["description"] = "Changed evidence."
        path.write_text(dump_text(changed), encoding="utf-8")
        before = path.read_bytes()
        asked = self._ask(upgrade=False)
        rollback_pending(items_path, repo)
        self.assertEqual(len(asked), 1)
        self.assertTrue(asked[0].get("recommend_upgrade"))
        self.assertEqual(path.read_bytes(), before)
        asked.clear()
        document_base._ASK = lambda dialog: asked.append(dialog) or {
            "upgrade": True,
            "stop_asking": False,
            "revert": False,
        }
        rollback_pending(items_path, repo)
        self.assertEqual(len(asked), 1)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(stored["description"], "The file is the evidence.")
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)

    def test_signed_converted_claim_still_verifies(self):
        """GEN1-R04: a signed version-0 Claim that load converted still verifies while dirty is false."""
        private, public = generate_keypair()
        document = dict(_claim())
        document.pop("format_version", None)
        signed = sign_object(
            document, name="Ada", private_key=private, at="2026-12-21T09:00:00Z"
        )
        path = self._write_claim(signed)
        before = path.read_bytes()
        model, read_version, _current = read_claim(path)
        self.assertEqual(read_version, 0)
        self.assertTrue(model.upgraded)
        self.assertFalse(model.dirty)
        self.assertTrue(model.is_signed())
        reading = read_signature(read_json(path), {"Ada": public}, what="claim")
        self.assertTrue(reading["verifiable"])
        self.assertEqual(version_digest(read_json(path)), version_digest(signed))
        self.assertEqual(path.read_bytes(), before)
        loaded = load_claim(path)
        self.assertEqual(version_digest(loaded), version_digest(signed))
        self.assertNotIn("format_version", loaded)
        _repo, claims_dir = self._workspace(signed)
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
        page = _page(self._serve() + "/claims?repo=widget")
        self.assertIn("Signed · verifiable", page)
        self.assertEqual((claims_dir / "claim-a.json").read_bytes(), dump_text(signed).encode("utf-8"))
