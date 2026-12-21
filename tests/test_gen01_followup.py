"""GEN-01 follow-up. One write path, an explicit save result, and no unlink shortcut.

These tests lock the three integration corrections after GEN-01:
ownership writes a new working copy in the current format without deleting the
copied files first; Document.save reports whether the write happened, was
declined, or still needs an answer; save_* adapters pass that result through
and do not keep a second document lifecycle.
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
from models.pydantic import base as document_base
from models.pydantic.base import Document
from models.pydantic.claim import Claim
from models.pydantic.pack import Pack
from requirements.ownership import take_ownership
from studio.claim.claims_model import claim_write_needs_ask
from studio.compile.impl.report import report_write_needs_ask
from studio.review.impl.items import items_write_needs_ask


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
        Document.reset_save_session()
        self.addCleanup(Document.reset_save_session)
        document_base._ASK = None
        self.addCleanup(lambda: setattr(document_base, "_ASK", None))

    def _write(self, directory: Path, name: str, document: dict) -> Path:
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / name
        path.write_text(dump_text(document), encoding="utf-8")
        return path

    def test_save_reports_wrote_declined_needs_ask_and_unchanged(self):
        """A caller can tell a completed save from a declined or unanswered upgrade."""
        path = self._write(self.root, "pack.json", dict(PACK))
        pack = Pack.from_file(path)
        self.assertEqual(pack.save(), Document.SAVE_UNCHANGED)

        pack.name = "changed"
        before = path.read_bytes()
        self.assertEqual(pack.save(), Document.SAVE_NEEDS_ASK)
        self.assertEqual(path.read_bytes(), before)

        declined = pack.save(
            ask=lambda dialog: {"upgrade": False, "stop_asking": False, "revert": False}
        )
        self.assertEqual(declined, Document.SAVE_DECLINED)
        self.assertEqual(path.read_bytes(), before)

        wrote = pack.save(
            ask=lambda dialog: {"upgrade": True, "stop_asking": False, "revert": False}
        )
        self.assertEqual(wrote, Document.SAVE_WROTE)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["name"], "changed")
        self.assertEqual(pack.save(), Document.SAVE_UNCHANGED)

    def test_save_claim_returns_the_document_save_result(self):
        """save_claim is a thin adapter: it returns Document.save's result."""
        path = self._write(self.root, "claim-a.json", dict(CLAIM))
        loaded = load_claim(path)
        self.assertEqual(save_claim(path.parent, loaded), Document.SAVE_UNCHANGED)

        changed = dict(CLAIM)
        changed["description"] = "Changed evidence."
        before = path.read_bytes()
        self.assertEqual(save_claim(path.parent, changed), Document.SAVE_NEEDS_ASK)
        self.assertEqual(path.read_bytes(), before)

        declined = save_claim(
            path.parent,
            changed,
            ask=lambda dialog: {"upgrade": False, "stop_asking": False, "revert": False},
        )
        self.assertEqual(declined, Document.SAVE_DECLINED)
        self.assertEqual(path.read_bytes(), before)

        wrote = save_claim(
            path.parent,
            changed,
            ask=lambda dialog: {"upgrade": True, "stop_asking": False, "revert": False},
        )
        self.assertEqual(wrote, Document.SAVE_WROTE)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["description"], "Changed evidence.")

        created = dict(CLAIM)
        created["id"] = "claim-b"
        self.assertEqual(save_claim(self.root, created), Document.SAVE_WROTE)
        self.assertEqual(
            json.loads((self.root / "claim-b.json").read_text(encoding="utf-8"))["format_version"],
            1,
        )

    def test_write_claim_returns_the_same_save_result(self):
        """write_claim does not hide whether the Claim save wrote or asked."""
        path = self._write(self.root, "claim-a.json", dict(CLAIM))
        changed = dict(CLAIM)
        changed["description"] = "Changed evidence."
        self.assertEqual(write_claim(path.parent, changed), Document.SAVE_NEEDS_ASK)
        self.assertEqual(
            write_claim(
                path.parent,
                changed,
                ask=lambda dialog: {"upgrade": False, "stop_asking": False, "revert": False},
            ),
            Document.SAVE_DECLINED,
        )

    def test_ui_ask_helpers_use_the_save_result_not_file_bytes(self):
        """The UI decides from the save result. Unchanged bytes are not the signal."""
        self.assertTrue(claim_write_needs_ask(Document.SAVE_NEEDS_ASK))
        self.assertFalse(claim_write_needs_ask(Document.SAVE_DECLINED))
        self.assertFalse(claim_write_needs_ask(Document.SAVE_WROTE))
        self.assertFalse(claim_write_needs_ask(Document.SAVE_UNCHANGED))
        self.assertTrue(items_write_needs_ask(Document.SAVE_NEEDS_ASK))
        self.assertFalse(items_write_needs_ask(Document.SAVE_DECLINED))
        self.assertTrue(report_write_needs_ask(Document.SAVE_NEEDS_ASK))
        self.assertFalse(report_write_needs_ask(Document.SAVE_WROTE))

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
        """Editing an existing older Pack still asks. Ownership is the new-copy path."""
        directory = self.root / "pack"
        path = self._write(directory, "pack.json", dict(PACK))
        before = path.read_bytes()
        changed = dict(PACK)
        changed["status"] = "draft"
        self.assertEqual(save_pack(directory, changed), Document.SAVE_NEEDS_ASK)
        self.assertEqual(path.read_bytes(), before)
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
        wrote = save_claim(
            path.parent,
            changed,
            ask=lambda dialog: {"upgrade": True, "stop_asking": False, "revert": False},
        )
        self.assertEqual(wrote, Document.SAVE_WROTE)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertNotIn("signed", stored)

        resealed = sign_object(
            {key: value for key, value in stored.items() if key != "signed"},
            name="Ada",
            private_key=private,
            at="2026-12-21T13:00:00Z",
        )
        wrote_seal = save_claim(path.parent, resealed)
        self.assertEqual(wrote_seal, Document.SAVE_WROTE)
        saved = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(saved["signed"]["at"], "2026-12-21T13:00:00Z")
        self.assertEqual(Claim.from_file(path).description, "Changed evidence.")

    def test_save_requirement_of_an_older_changed_file_asks(self):
        """save_requirement uses the same save result as Document.save."""
        directory = self.root / "pack"
        self._write(directory, "pack.json", dict(PACK))
        path = self._write(directory, "REQ-A.json", dict(REQUIREMENT))
        changed = dict(REQUIREMENT)
        changed["note"] = "Edited."
        before = path.read_bytes()
        self.assertEqual(save_requirement(directory, changed), Document.SAVE_NEEDS_ASK)
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(
            save_requirement(
                directory,
                changed,
                ask=lambda dialog: {"upgrade": True, "stop_asking": False, "revert": False},
            ),
            Document.SAVE_WROTE,
        )
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["note"], "Edited.")
