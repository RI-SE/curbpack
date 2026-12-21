"""GEN-01 follow-up. One write path, dirty and upgraded flags, and no unlink shortcut.

These tests lock the integration corrections after GEN-01:
ownership writes a new working copy in the current format without deleting the
copied files first; Document.save writes from dirty and upgraded; save_*
adapters pass do_upgrade through and do not keep a second document lifecycle.
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from claims.bind import write_claim
from common.jsonio import dump_text
from common.signing import generate_keypair, sign_object
from common.store import load_claim, load_pack, save_claim, save_pack, save_requirement
from models.pydantic.claim import Claim
from models.pydantic.pack import Pack
from requirements.ownership import take_ownership
from studio.claim.claims_model import claim_write_needs_ask
from studio.compile.impl.report import report_write_needs_ask
from studio.review.impl.items import items_write_needs_ask
from studio.upgrade import reset_upgrade_session, still_needs_upgrade


PACK = {
    "id": "cra-baseline",
    "name": "CRA baseline",
    "version": "1.0.0",
    "namespace": "OTHER/CRA baseline",
    "status": "reviewed",
}

REQUIREMENT = {
    "id": "REQ-A",
    "pack_id": "cra-baseline",
    "namespace": "OTHER/CRA baseline",
    "status": "reviewed",
    "source": {
        "framework": "EU",
        "instrument": "CRA",
        "identifier": "VII.3",
        "language": "en",
        "url": "https://example.invalid/cra",
    },
    "references": [{"nr": 1, "locator": "VII.3", "law_text": "Assess the risk."}],
}

CLAIM = {
    "id": "claim-a",
    "requirement_id": "REQ-A",
    "namespace": "OTHER/CRA baseline",
    "pack_id": "cra-baseline",
    "requirement_digest": "a" * 64,
    "source": "src/app.py",
    "description": "Original evidence.",
    "args": {},
    "checks": [],
}


class Gen01FollowupTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        reset_upgrade_session()
        self.addCleanup(reset_upgrade_session)

    def _write(self, directory: Path, name: str, document: dict) -> Path:
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / name
        path.write_text(dump_text(document), encoding="utf-8")
        return path

    def test_save_uses_dirty_and_upgraded_without_status_codes(self):
        """A caller tells a completed save from flags. Document.save does not ask."""
        path = self._write(self.root, "pack.json", dict(PACK))
        pack = Pack.from_file(path)
        before = path.read_bytes()
        pack.save()
        self.assertEqual(path.read_bytes(), before)
        self.assertFalse(pack.dirty)

        pack.name = "changed"
        pack.save()
        self.assertEqual(path.read_bytes(), before)
        self.assertTrue(pack.dirty)
        self.assertTrue(pack.upgraded)
        self.assertTrue(still_needs_upgrade(pack))

        pack.save(do_upgrade=True)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["name"], "changed")
        self.assertFalse(pack.dirty)
        self.assertFalse(pack.upgraded)
        after = path.read_bytes()
        pack.save()
        self.assertEqual(path.read_bytes(), after)

    def test_save_claim_writes_only_when_the_caller_allows_upgrade(self):
        """save_claim is a thin adapter: it writes through Claim and returns the Claim."""
        path = self._write(self.root, "claim-a.json", dict(CLAIM))
        loaded = load_claim(path)
        before = path.read_bytes()
        unchanged = save_claim(path.parent, loaded)
        self.assertEqual(path.read_bytes(), before)
        self.assertFalse(unchanged.dirty)

        changed = dict(CLAIM)
        changed["description"] = "Changed evidence."
        blocked = save_claim(path.parent, changed)
        self.assertEqual(path.read_bytes(), before)
        self.assertTrue(still_needs_upgrade(blocked))

        wrote = save_claim(path.parent, changed, do_upgrade=True)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["description"], "Changed evidence.")
        self.assertFalse(wrote.dirty)
        self.assertFalse(wrote.upgraded)

        created = dict(CLAIM)
        created["id"] = "claim-b"
        created_model = save_claim(self.root, created)
        self.assertEqual(
            json.loads((self.root / "claim-b.json").read_text(encoding="utf-8"))["format_version"],
            1,
        )
        self.assertFalse(created_model.dirty)

    def test_write_claim_does_not_write_an_older_file_without_upgrade(self):
        """write_claim does not hide whether the Claim save still needs an upgrade."""
        path = self._write(self.root, "claim-a.json", dict(CLAIM))
        changed = dict(CLAIM)
        changed["description"] = "Changed evidence."
        before = path.read_bytes()
        blocked = write_claim(path.parent, changed)
        self.assertEqual(path.read_bytes(), before)
        self.assertTrue(still_needs_upgrade(blocked))
        wrote = write_claim(path.parent, changed, do_upgrade=True)
        self.assertFalse(still_needs_upgrade(wrote))
        self.assertEqual(
            json.loads(path.read_text(encoding="utf-8"))["description"],
            "Changed evidence.",
        )

    def test_ui_ask_helpers_use_dirty_and_upgraded_not_file_bytes(self):
        """The UI decides from dirty and upgraded. Unchanged bytes are not the signal."""
        path = self._write(self.root, "claim-a.json", dict(CLAIM))
        claim = Claim.from_file(path)
        self.assertFalse(claim_write_needs_ask(claim))
        claim.description = "Changed evidence."
        claim.save()
        self.assertTrue(claim_write_needs_ask(claim))
        self.assertTrue(claim_write_needs_ask(claim, {}))
        self.assertFalse(claim_write_needs_ask(claim, {"upgrade": ["0"]}))
        claim.save(do_upgrade=True)
        self.assertFalse(claim_write_needs_ask(claim))

        from models.pydantic.review_items import ReviewItems
        from models.pydantic.review_report import ReviewReport
        from studio.compile.impl.report import compile_report

        items_path = self._write(self.root, "review_items.json", {"items": [], "notes": "keep"})
        items = ReviewItems.from_file(items_path)
        items.notes = "changed"
        items.save()
        self.assertTrue(items_write_needs_ask(items))
        items.save(do_upgrade=True)
        self.assertFalse(items_write_needs_ask(items))

        report = compile_report(
            run_result={
                "tool": "curbcheck",
                "tool_version": "0.0.1a",
                "packs": [{"id": "cra-baseline", "version": "0.1.0", "digest": "abc"}],
                "claims": [],
            },
            requirements=[],
            claims=[],
        )
        report_path = self._write(self.root, "review-report.json", report)
        loaded_report = ReviewReport.from_file(report_path)
        loaded_report.decision = "I read the first run."
        loaded_report.save()
        self.assertTrue(report_write_needs_ask(loaded_report))
        loaded_report.save(do_upgrade=True)
        self.assertFalse(report_write_needs_ask(loaded_report))

    def test_ownership_writes_current_format_without_unlinking_copied_files(self):
        """A new working copy is saved in the current format. Copied files stay in place."""
        source = self.root / "source"
        destination = self.root / "studio"
        destination.mkdir()
        self._write(source, "pack.json", dict(PACK))
        self._write(source, "REQ-A.json", dict(REQUIREMENT))
        before = {
            path.relative_to(source).as_posix(): path.read_bytes()
            for path in sorted(source.rglob("*"))
            if path.is_file()
        }
        unlinked: list[Path] = []
        original = Path.unlink

        def tracking(path: Path, *args, **kwargs):
            unlinked.append(Path(path))
            return original(path, *args, **kwargs)

        with patch.object(Path, "unlink", tracking):
            copied = take_ownership(
                source,
                destination,
                namespace_base="ACME",
                requirement_id="REQ-A",
                edits={"note": "Owned note."},
                at="2026-12-21T160000Z",
            )

        copied_names = {path.name for path in unlinked}
        self.assertNotIn("pack.json", copied_names)
        self.assertNotIn("REQ-A.json", copied_names)
        self.assertEqual(
            {
                path.relative_to(source).as_posix(): path.read_bytes()
                for path in sorted(source.rglob("*"))
                if path.is_file()
            },
            before,
        )
        pack = json.loads((copied / "pack.json").read_text(encoding="utf-8"))
        requirement = json.loads((copied / "REQ-A.json").read_text(encoding="utf-8"))
        self.assertEqual(pack["format_version"], 1)
        self.assertEqual(requirement["format_version"], 1)
        self.assertEqual(pack["namespace"], "ACME/CRA baseline")
        self.assertEqual(requirement["note"], "Owned note.")
        self.assertTrue((copied / "pack.json").read_text(encoding="utf-8").lstrip().startswith('{\n  "format_version"') or (copied / "pack.json").read_text(encoding="utf-8").lstrip().startswith('{"format_version"'))

    def test_save_pack_of_an_older_file_does_not_bypass_the_upgrade_question(self):
        """Editing an existing older Pack still needs do_upgrade. Ownership is the new-copy path."""
        directory = self.root / "pack"
        path = self._write(directory, "pack.json", dict(PACK))
        before = path.read_bytes()
        changed = dict(PACK)
        changed["status"] = "draft"
        blocked = save_pack(directory, changed)
        self.assertEqual(path.read_bytes(), before)
        self.assertTrue(still_needs_upgrade(blocked))
        loaded = load_pack(path)
        self.assertEqual(loaded["status"], "reviewed")

    def test_changed_signed_claim_keeps_a_new_seal_and_drops_the_old_one(self):
        """The adapter applies the caller's seal. It does not keep a stale signature."""
        private, _public = generate_keypair()
        sealed = sign_object(
            dict(CLAIM),
            name="Ada",
            private_key=private,
            at="2026-12-21T12:00:00Z",
        )
        path = self._write(self.root, "claim-a.json", sealed)
        changed = dict(load_claim(path))
        changed["description"] = "Changed evidence."
        wrote = save_claim(path.parent, changed, do_upgrade=True)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertNotIn("signed", stored)
        self.assertFalse(wrote.dirty)

        resealed = sign_object(
            {key: value for key, value in stored.items() if key != "signed"},
            name="Ada",
            private_key=private,
            at="2026-12-21T13:00:00Z",
        )
        wrote_seal = save_claim(path.parent, resealed)
        saved = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(saved["signed"]["at"], "2026-12-21T13:00:00Z")
        self.assertEqual(Claim.from_file(path).description, "Changed evidence.")
        self.assertFalse(wrote_seal.dirty)

    def test_save_requirement_of_an_older_changed_file_needs_upgrade(self):
        """save_requirement writes an older changed file only when do_upgrade is true."""
        directory = self.root / "pack"
        self._write(directory, "pack.json", dict(PACK))
        path = self._write(directory, "REQ-A.json", dict(REQUIREMENT))
        changed = dict(REQUIREMENT)
        changed["note"] = "Edited."
        before = path.read_bytes()
        blocked = save_requirement(directory, changed)
        self.assertEqual(path.read_bytes(), before)
        self.assertTrue(still_needs_upgrade(blocked))
        save_requirement(directory, changed, do_upgrade=True)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["note"], "Edited.")
