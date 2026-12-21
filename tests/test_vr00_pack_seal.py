"""VR-00 pack seal. Existing directory seal, including unsigned Requirements."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from common.canonical import pack_directory_digest
from common.errors import ModelError
from common.jsonio import dump_text, write_json
from common.signing import (
    complete_pack_digest,
    generate_keypair,
    sign_object,
    signed_block,
    verify_signature,
)
from common.store import load_pack, load_requirement, save_pack, save_requirement
from requirements.editing import read_pack_seal, seal_pack_directory


def _requirement(requirement_id: str = "REQ-A") -> dict:
    return {
        "id": requirement_id,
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


class PackSealTest(unittest.TestCase):
    def _sealed_copy(self) -> tuple[Path, dict[str, bytes]]:
        private, public = generate_keypair()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        save_pack(root, {"id": "pack", "name": "pack", "version": "1", "namespace": "RISE/pack"})
        save_requirement(root, _requirement())
        save_requirement(root, _requirement("REQ-B"))
        seal_pack_directory(root, name="Ada", private_key=private, at="2026-11-11T12:00:00Z")
        self.assertNotIn("signed", (root / "REQ-A.json").read_text(encoding="utf-8"))
        return root, {"Ada": public}

    def test_pack_seal_allows_unsigned_requirements(self):
        root, trust = self._sealed_copy()
        reading = read_pack_seal(root, trust)
        self.assertTrue(reading["verifiable"])

    def test_editing_a_requirement_breaks_the_pack_seal(self):
        root, trust = self._sealed_copy()
        path = root / "REQ-A.json"
        path.write_text(path.read_text(encoding="utf-8").replace("Assess", "Ignore"), encoding="utf-8")
        self.assertFalse(read_pack_seal(root, trust)["verifiable"])

    def test_adding_a_requirement_signature_breaks_the_pack_seal(self):
        root, trust = self._sealed_copy()
        private, _public = generate_keypair()
        requirement = _requirement()
        signed = sign_object(requirement, name="Ada", private_key=private, at="2026-11-11T13:00:00Z")
        save_requirement(root, signed)
        self.assertFalse(read_pack_seal(root, trust)["verifiable"])

    def test_an_unversioned_signed_pack_verifies_until_format_version_is_written(self):
        private, public = generate_keypair()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        requirement = _requirement()
        requirement["status"] = "draft"
        write_json(
            root / "pack.json",
            {"id": "pack", "name": "pack", "version": "1", "namespace": "RISE/pack", "status": "draft"},
        )
        write_json(root / "REQ-A.json", requirement)
        pack_before = (root / "pack.json").read_bytes()
        requirement_before = (root / "REQ-A.json").read_bytes()
        pending = {
            "id": "pack",
            "name": "pack",
            "version": "1",
            "namespace": "RISE/pack",
            "status": "draft",
            "signed": {"at": "2026-11-11T12:00:00Z", "name": "Ada", "signature": ""},
        }
        digest = pack_directory_digest(root, pending)
        signed = dict(pending)
        signed["signed"] = signed_block(digest, name="Ada", private_key=private, at="2026-11-11T12:00:00Z")
        write_json(root / "pack.json", signed)
        trust = {"Ada": public}
        sealed = pack_directory_digest(root)
        self.assertTrue(read_pack_seal(root, trust)["verifiable"])
        self.assertEqual((root / "REQ-A.json").read_bytes(), requirement_before)
        load_pack(root / "pack.json")
        load_requirement(root / "REQ-A.json")
        self.assertEqual((root / "REQ-A.json").read_bytes(), requirement_before)
        self.assertNotEqual((root / "pack.json").read_bytes(), pack_before)
        stored = load_requirement(root / "REQ-A.json")
        stored["format_version"] = 1
        (root / "REQ-A.json").write_text(dump_text(stored), encoding="utf-8")
        self.assertNotEqual(pack_directory_digest(root), sealed)
        self.assertFalse(read_pack_seal(root, trust)["verifiable"])

    def test_a_versioned_requirement_with_an_extra_newline_changes_the_digest(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        save_pack(root, {"id": "pack", "name": "pack", "version": "1", "namespace": "RISE/pack"})
        save_requirement(root, _requirement())
        before = pack_directory_digest(root)
        path = root / "REQ-A.json"
        path.write_bytes(path.read_bytes() + b"\n")
        self.assertNotEqual(pack_directory_digest(root), before)

    def test_a_signature_value_stays_out_of_the_pack_directory_digest(self):
        root, trust = self._sealed_copy()
        before = pack_directory_digest(root)
        self.assertTrue(read_pack_seal(root, trust)["verifiable"])
        pack = load_pack(root / "pack.json", sealed=True)
        pack["signed"]["signature"] = "different"
        self.assertEqual(pack_directory_digest(root, pack), before)
        (root / "pack.json").write_text(dump_text(pack), encoding="utf-8")
        self.assertEqual(pack_directory_digest(root), before)
        self.assertFalse(read_pack_seal(root, trust)["verifiable"])

    def test_adding_format_version_to_a_crlf_requirement_changes_the_digest(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        save_pack(root, {"id": "pack", "name": "pack", "version": "1", "namespace": "RISE/pack"})
        path = root / "REQ-A.json"
        write_json(path, _requirement())
        path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
        before = pack_directory_digest(root)
        document = load_requirement(path)
        document["format_version"] = 1
        path.write_bytes(dump_text(document).replace("\n", "\r\n").encode("utf-8"))
        self.assertIn(b"\r\n", path.read_bytes())
        self.assertIn(b"format_version", path.read_bytes())
        self.assertNotEqual(pack_directory_digest(root), before)

    def test_format_version_2_is_rejected_and_the_file_is_unchanged(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "REQ-A.json"
        requirement = _requirement()
        requirement["format_version"] = 2
        write_json(path, requirement)
        before = path.read_bytes()
        with self.assertRaises(ModelError) as caught:
            load_requirement(path)
        self.assertEqual(caught.exception.field, "format_version")
        self.assertEqual(caught.exception.expected, "1, or absent")
        self.assertEqual(path.read_bytes(), before)

    def test_a_dotfile_is_part_of_the_same_seal(self):
        private, public = generate_keypair()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        save_pack(root, {"id": "pack", "name": "pack", "version": "1", "namespace": "RISE/pack"})
        save_requirement(root, _requirement())
        (root / ".note").write_text("hidden", encoding="utf-8")
        seal_pack_directory(root, name="Ada", private_key=private, at="2026-11-11T12:00:00Z")
        trust = {"Ada": public}
        pack = load_pack(root / "pack.json")
        result = verify_signature(complete_pack_digest(root), pack.get("signed"), trust)
        self.assertTrue(read_pack_seal(root, trust)["verifiable"])
        self.assertEqual(result["status"], "valid")
        self.assertEqual(result["method"], "object")
        (root / ".note").write_text("changed", encoding="utf-8")
        changed = verify_signature(complete_pack_digest(root), pack.get("signed"), trust)
        self.assertFalse(read_pack_seal(root, trust)["verifiable"])
        self.assertEqual(changed["status"], "invalid")
        self.assertEqual(changed["method"], "object")
