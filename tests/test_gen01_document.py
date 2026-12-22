"""GEN-01 Task 1. Shared Document load, path, flags, setters, and save.

GEN1-R01, GEN1-R02, GEN1-R03, GEN1-R04 for the shared Document path.
Pack is the concrete class under test. Per-class only-reader, seal, Review Sign,
and --add-check belong to later class tasks. Opening does not write.
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from common.canonical import pack_directory_digest
from common.errors import ModelError
from common.jsonio import dump_text
from common.signing import generate_keypair, signed_block
from models.pydantic import Pack
from models.pydantic.base import Document
from studio.pack.impl.editing import read_pack_seal
from studio.upgrade import confirm_upgrade, reset_upgrade_session, revert_upgrade

PACK = {
    "id": "pack",
    "name": "pack",
    "version": "1",
    "namespace": "RISE/pack",
    "status": "draft",
}

REPO = Path(__file__).resolve().parents[1]


class Gen01DocumentTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        reset_upgrade_session()
        self.addCleanup(reset_upgrade_session)

    def _write(self, document: dict, name: str = "pack.json") -> Path:
        path = self.root / name
        path.write_text(dump_text(document), encoding="utf-8")
        return path

    def _write_text(self, text: str, name: str = "pack.json") -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_prefix_reads_format_version_before_the_rest_of_the_file(self):
        """GEN1-R01: the prefix yields the integer; a newer version is rejected."""
        path = self._write_text(
            '{"format_version": 3, "id": "pack", "name": "pack", "version": "1", "namespace": "RISE/pack", "status": "draft"}\n'
        )
        before = path.read_bytes()
        self.assertIn(b"format_version", before[:32])
        with self.assertRaises(ModelError) as raised:
            Pack.from_file(path)
        self.assertEqual(raised.exception.field, "format_version")
        self.assertEqual(path.read_bytes(), before)

    def test_truncated_prefix_format_version_is_rejected(self):
        """GEN1-R01: prefix names format_version and does not yield an integer."""
        path = self._write_text(
            '{"format_version":'
            + (" " * 20)
            + '\n1, "id": "pack", "name": "pack", "version": "1", "namespace": "RISE/pack", "status": "draft"}\n'
        )
        before = path.read_bytes()
        self.assertIn(b"format_version", before[:32])
        self.assertNotRegex(before[:32].decode("ascii"), r"format_version\"\s*:\s*-?\d")
        with self.assertRaises(ModelError) as raised:
            Pack.from_file(path)
        self.assertEqual(raised.exception.field, "format_version")
        self.assertEqual(path.read_bytes(), before)

    def test_sorted_version_1_file_still_loads(self):
        """GEN1-R01: prefix lacks the key; the whole-file search still loads version 1."""
        document = dict(PACK)
        document["description"] = "House pack"
        document["format_version"] = 1
        path = self._write(document)
        before = path.read_bytes()
        self.assertNotIn(b"format_version", before[:32])
        pack = Pack.from_file(path)
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(pack.format_version, 2)
        self.assertTrue(pack.upgraded)
        self.assertFalse(pack.dirty)

    def test_search_path_rejects_a_non_integer_format_version(self):
        """GEN1-R01: a later non-integer format_version is rejected, not treated as version 0."""
        path = self._write_text(
            '{\n  "description": "House pack",\n  "format_version": true,\n  "id": "pack",\n  "name": "pack",\n  "namespace": "RISE/pack",\n  "status": "draft",\n  "version": "1"\n}\n'
        )
        before = path.read_bytes()
        self.assertNotIn(b"format_version", before[:32])
        with self.assertRaises(ModelError) as raised:
            Pack.from_file(path)
        self.assertEqual(raised.exception.field, "format_version")
        self.assertEqual(path.read_bytes(), before)

    def test_stored_format_version_0_is_rejected(self):
        """GEN1-R01: a present format_version 0 is rejected; Packs v2 stores 1 or 2."""
        path = self._write_text(
            '{"format_version": 0, "id": "pack", "name": "pack", "version": "1", "namespace": "RISE/pack", "status": "draft"}\n'
        )
        before = path.read_bytes()
        with self.assertRaises(ModelError) as raised:
            Pack.from_file(path)
        self.assertEqual(raised.exception.field, "format_version")
        self.assertEqual(path.read_bytes(), before)

    def test_from_json_uses_the_same_prefix_and_search_rules(self):
        """GEN1-R01, GEN1-R02: from_json follows the same version rules and keeps no path."""
        absent = Pack.from_json(json.dumps(PACK))
        self.assertTrue(absent.upgraded)
        self.assertIsNone(absent.load_path)
        sorted_v1 = dump_text({**PACK, "description": "House pack", "format_version": 1})
        loaded = Pack.from_json(sorted_v1)
        self.assertTrue(loaded.upgraded)
        truncated = '{"format_version":' + (" " * 20) + '\n1, "id": "pack", "name": "pack", "version": "1", "namespace": "RISE/pack", "status": "draft"}'
        with self.assertRaises(ModelError) as raised:
            Pack.from_json(truncated)
        self.assertEqual(raised.exception.field, "format_version")
        with self.assertRaises(ModelError) as newer:
            Pack.from_json('{"format_version": 3, "id": "pack", "name": "pack", "version": "1", "namespace": "RISE/pack", "status": "draft"}')
        self.assertEqual(newer.exception.field, "format_version")

    def test_absent_format_version_is_version_0_and_sets_upgraded(self):
        """GEN1-R01, GEN1-R02: missing key is version 0; convert sets upgraded; load does not ask."""
        path = self._write(dict(PACK))
        before = path.read_bytes()
        pack = Pack.from_file(path)
        self.assertEqual(path.read_bytes(), before)
        self.assertTrue(pack.upgraded)
        self.assertFalse(pack.dirty)
        self.assertEqual(pack.format_version, 2)
        self.assertEqual(pack.id, "pack")
        self.assertEqual(pack.name, "pack")

    def test_non_integer_format_version_is_rejected_and_is_not_version_0(self):
        """GEN1-R01: boolean and string are rejected, not treated as version 0."""
        for value in (True, "1"):
            with self.subTest(value=value):
                path = self._write_text(
                    '{"format_version": %s, "id": "pack", "name": "pack", "version": "1", "namespace": "RISE/pack", "status": "draft"}\n'
                    % json.dumps(value)
                )
                before = path.read_bytes()
                with self.assertRaises(ModelError) as raised:
                    Pack.from_file(path)
                self.assertEqual(raised.exception.field, "format_version")
                self.assertEqual(path.read_bytes(), before)

    def test_newer_than_the_class_is_rejected(self):
        """GEN1-R01: format_version greater than the class constant is rejected."""
        path = self._write_text(
            '{"format_version": 3, "id": "pack", "name": "pack", "version": "1", "namespace": "RISE/pack", "status": "draft"}\n'
        )
        before = path.read_bytes()
        with self.assertRaises(ModelError) as raised:
            Pack.from_file(path)
        self.assertEqual(raised.exception.field, "format_version")
        self.assertEqual(path.read_bytes(), before)

    def test_file_over_1_mib_is_refused_on_prefix_and_search_paths(self):
        """GEN1-R01: a file over 1 MiB is refused whether or not the prefix has the key."""
        prefix = self.root / "prefix.json"
        prefix.write_text(
            '{"format_version": 1, "id": "pack", "name": "pack", "version": "1", "namespace": "RISE/pack", "status": "draft"}'
            + (" " * 1_048_576),
            encoding="utf-8",
        )
        search = self.root / "search.json"
        search.write_text(
            '{\n  "description": "House pack",\n  "id": "pack",\n  "name": "pack",\n  "namespace": "RISE/pack",\n  "status": "draft",\n  "version": "1"\n}'
            + (" " * 1_048_576),
            encoding="utf-8",
        )
        self.assertGreater(prefix.stat().st_size, 1_048_576)
        self.assertGreater(search.stat().st_size, 1_048_576)
        with self.assertRaises(ValueError):
            Pack.from_file(prefix)
        with self.assertRaises(ValueError):
            Pack.from_file(search)

    def test_from_file_keeps_the_path_and_from_json_does_not(self):
        """GEN1-R02: load path stays in memory; from_json has no disk path."""
        path = self._write(dict(PACK))
        loaded = Pack.from_file(path)
        self.assertEqual(loaded.load_path, path)
        parsed = Pack.from_json(path.read_text(encoding="utf-8"))
        self.assertIsNone(parsed.load_path)
        dumped = loaded.model_dump()
        self.assertNotIn("upgraded", dumped)
        self.assertNotIn("dirty", dumped)
        self.assertNotIn("load_path", dumped)

    def test_assignment_sets_dirty_and_rejects_an_invalid_value(self):
        """GEN1-R04: change goes through the object; invalid assignment is rejected."""
        path = self._write({**PACK, "format_version": 1})
        pack = Pack.from_file(path)
        self.assertFalse(pack.dirty)
        pack.name = "changed"
        self.assertTrue(pack.dirty)
        self.assertEqual(pack.name, "changed")
        with self.assertRaises((ModelError, ValueError)):
            pack.name = 8
        self.assertEqual(pack.name, "changed")

    def test_create_is_dirty_and_not_upgraded(self):
        """GEN1-R04: a new document starts dirty and not upgraded."""
        pack = Pack(**PACK)
        self.assertTrue(pack.dirty)
        self.assertFalse(pack.upgraded)
        self.assertIsNone(pack.load_path)

    def test_change_to_a_signed_object_removes_signed(self):
        """GEN1-R04: a signed object that is changed is no longer signed."""
        document = dict(PACK)
        document["format_version"] = 1
        document["signed"] = {
            "at": "2026-12-20T12:00:00Z",
            "name": "maintainer",
            "signature": "sig",
        }
        path = self._write(document)
        pack = Pack.from_file(path)
        self.assertTrue(pack.is_signed())
        pack.name = "changed"
        self.assertTrue(pack.dirty)
        self.assertFalse(pack.is_signed())
        self.assertIsNone(pack.signed)

    def test_changed_signed_save_writes_no_signed_block(self):
        """GEN1-R04: save of a changed formerly signed object writes no signed block."""
        document = dict(PACK)
        document["format_version"] = 1
        document["description"] = "House pack"
        document["signed"] = {
            "at": "2026-12-20T12:00:00Z",
            "name": "maintainer",
            "signature": "sig",
        }
        path = self._write(document)
        pack = Pack.from_file(path)
        pack.name = "changed"
        pack.save(do_upgrade=True)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertNotIn("signed", stored)
        self.assertEqual(stored["name"], "changed")

    def test_unchanged_save_does_not_write(self):
        """GEN1-R04: without a change there is no save, including an upgraded load."""
        current = self._write({**PACK, "format_version": 1}, "current.json")
        older = self._write(dict(PACK), "older.json")
        before_current = current.read_bytes()
        before_older = older.read_bytes()
        Pack.from_file(current).save()
        Pack.from_file(older).save()
        self.assertEqual(current.read_bytes(), before_current)
        self.assertEqual(older.read_bytes(), before_older)

    def test_save_uses_dirty_and_upgraded_without_a_dialog(self):
        """Save writes from dirty and upgraded. Document.save does not ask."""
        current = self._write({**PACK, "format_version": 2, "sections": []}, "current.json")
        older = self._write(dict(PACK), "older.json")
        clean = Pack.from_file(current)
        self.assertFalse(clean.dirty)
        self.assertFalse(clean.upgraded)
        before_current = current.read_bytes()
        clean.save()
        self.assertEqual(current.read_bytes(), before_current)

        upgraded = Pack.from_file(older)
        self.assertFalse(upgraded.dirty)
        self.assertTrue(upgraded.upgraded)
        before_older = older.read_bytes()
        upgraded.save()
        upgraded.save(do_upgrade=True)
        self.assertEqual(older.read_bytes(), before_older)

        created = Pack(**PACK)
        created.name = "created"
        self.assertTrue(created.dirty)
        self.assertFalse(created.upgraded)
        created_path = self.root / "created-flags.json"
        created.save(created_path)
        self.assertEqual(json.loads(created_path.read_text(encoding="utf-8"))["name"], "created")
        self.assertFalse(created.dirty)
        self.assertFalse(created.upgraded)

        pack = Pack.from_file(older)
        pack.name = "changed"
        self.assertTrue(pack.dirty)
        self.assertTrue(pack.upgraded)
        pack.save()
        self.assertEqual(older.read_bytes(), before_older)
        self.assertTrue(pack.dirty)
        self.assertTrue(pack.upgraded)
        pack.save(do_upgrade=True)
        stored = json.loads(older.read_text(encoding="utf-8"))
        self.assertEqual(stored["format_version"], 2)
        self.assertEqual(stored["name"], "changed")
        self.assertFalse(pack.dirty)
        self.assertFalse(pack.upgraded)

    def test_dirty_upgraded_save_asks_and_decline_leaves_the_file(self):
        """GEN1-R04: dirty upgraded save asks; decline does not write and leaves the object."""
        path = self._write(dict(PACK))
        before = path.read_bytes()
        pack = Pack.from_file(path)
        pack.name = "changed"
        asked = []

        def dialog(document):
            asked.append(document)
            return False, False

        from studio import upgrade as upgrade_dialog

        upgrade_dialog.show_upgrade_dialog = dialog
        self.addCleanup(lambda: setattr(upgrade_dialog, "show_upgrade_dialog", upgrade_dialog._default_dialog))
        if pack.dirty and (not pack.upgraded or confirm_upgrade(pack)):
            pack.save(do_upgrade=True)
        self.assertEqual(len(asked), 1)
        self.assertIs(asked[0], pack)
        pack.save()
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(pack.name, "changed")
        self.assertTrue(pack.dirty)
        self.assertTrue(pack.upgraded)

    def test_revert_reloads_from_the_load_path(self):
        """GEN1-R04: decline can revert a loaded object from its path."""
        path = self._write(dict(PACK))
        pack = Pack.from_file(path)
        pack.name = "changed"
        before = path.read_bytes()
        self.assertIsNotNone(pack.load_path)
        revert_upgrade(pack)
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(pack.name, "pack")
        self.assertFalse(pack.dirty)
        self.assertTrue(pack.upgraded)
        self.assertEqual(pack.load_path, path)

    def test_object_without_a_path_does_not_offer_revert(self):
        """GEN1-R04: without a load path, revert is not offered and the object stays."""
        pack = Pack.from_json(json.dumps(PACK))
        pack.name = "changed"
        self.assertIsNone(pack.load_path)
        revert_upgrade(pack)
        self.assertEqual(pack.name, "changed")
        self.assertTrue(pack.dirty)

    def test_accept_writes_newest_format_first_and_clears_flags(self):
        """GEN1-R03, GEN1-R04: accept writes format_version first and clears flags."""
        document = dict(PACK)
        document["description"] = "House pack"
        path = self._write(document)
        pack = Pack.from_file(path)
        pack.name = "changed"
        from studio import upgrade as upgrade_dialog

        upgrade_dialog.show_upgrade_dialog = lambda document: (True, False)
        self.addCleanup(lambda: setattr(upgrade_dialog, "show_upgrade_dialog", upgrade_dialog._default_dialog))
        if pack.dirty and (not pack.upgraded or confirm_upgrade(pack)):
            pack.save(do_upgrade=True)
        text = path.read_text(encoding="utf-8")
        stripped = text.lstrip()
        self.assertTrue(
            stripped.startswith('{"format_version"') or stripped.startswith('{\n  "format_version"')
        )
        stored = json.loads(text)
        self.assertEqual(stored["format_version"], 2)
        self.assertEqual(stored["name"], "changed")
        self.assertEqual(stored["description"], "House pack")
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)
        self.assertNotIn("load_path", stored)
        self.assertFalse(pack.dirty)
        self.assertFalse(pack.upgraded)

    def test_create_save_uses_the_path_the_caller_gave(self):
        """GEN1-R03: create save writes the caller path with format_version first."""
        pack = Pack(**PACK)
        pack.description = "House pack"
        path = self.root / "created.json"
        pack.save(path=path)
        text = path.read_text(encoding="utf-8")
        stripped = text.lstrip()
        self.assertTrue(
            stripped.startswith('{"format_version"') or stripped.startswith('{\n  "format_version"')
        )
        stored = json.loads(text)
        self.assertEqual(stored["format_version"], 2)
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)
        self.assertNotIn("load_path", stored)
        self.assertFalse(pack.dirty)
        self.assertFalse(pack.upgraded)

    def test_checkbox_accept_asks_once_in_this_process(self):
        """GEN1-R04: stop-asking plus accept writes a later dirty upgraded save without asking."""
        first = self._write(dict(PACK), "one.json")
        pack = Pack.from_file(first)
        pack.name = "one"
        asks = []

        def dialog(document):
            asks.append(document)
            return True, True

        from studio import upgrade as upgrade_dialog

        upgrade_dialog.show_upgrade_dialog = dialog
        self.addCleanup(lambda: setattr(upgrade_dialog, "show_upgrade_dialog", upgrade_dialog._default_dialog))
        if pack.dirty and (not pack.upgraded or confirm_upgrade(pack)):
            pack.save(do_upgrade=True)
        second = self._write(dict(PACK), "two.json")
        other = Pack.from_file(second)
        other.name = "two"
        if other.dirty and (not other.upgraded or confirm_upgrade(other)):
            other.save(do_upgrade=True)
        self.assertEqual(len(asks), 1)
        second_text = second.read_text(encoding="utf-8")
        self.assertTrue(
            second_text.lstrip().startswith('{"format_version"')
            or second_text.lstrip().startswith('{\n  "format_version"')
        )
        self.assertEqual(json.loads(second_text)["name"], "two")
        self.assertFalse(other.dirty)
        self.assertFalse(other.upgraded)
        reset_upgrade_session()
        third = self._write(dict(PACK), "three.json")
        again = Pack.from_file(third)
        again.name = "three"
        if again.dirty and (not again.upgraded or confirm_upgrade(again)):
            again.save(do_upgrade=True)
        self.assertEqual(len(asks), 2)

    def test_decline_does_not_write_and_a_later_save_asks_again(self):
        """A no applies to the current save. The next dirty upgraded save asks again."""
        first = self._write(dict(PACK), "one.json")
        before_first = first.read_bytes()
        pack = Pack.from_file(first)
        pack.name = "one"
        asks = []

        def dialog(document):
            asks.append(document)
            return False, True

        from studio import upgrade as upgrade_dialog

        upgrade_dialog.show_upgrade_dialog = dialog
        self.addCleanup(lambda: setattr(upgrade_dialog, "show_upgrade_dialog", upgrade_dialog._default_dialog))
        if pack.dirty and (not pack.upgraded or confirm_upgrade(pack)):
            pack.save(do_upgrade=True)
        self.assertEqual(first.read_bytes(), before_first)
        second = self._write(dict(PACK), "two.json")
        before = second.read_bytes()
        other = Pack.from_file(second)
        other.name = "two"
        if other.dirty and (not other.upgraded or confirm_upgrade(other)):
            other.save(do_upgrade=True)
        self.assertEqual(len(asks), 2)
        self.assertEqual(second.read_bytes(), before)

    def test_signed_converted_pack_still_verifies(self):
        """GEN1-R04: a signed version-0 pack that load converted still verifies while dirty is false."""
        private, public = generate_keypair()
        path = self._write(dict(PACK))
        pending = dict(PACK)
        pending["signed"] = {"at": "2026-12-20T12:00:00Z", "name": "Ada", "signature": ""}
        path.write_text(dump_text(pending), encoding="utf-8")
        digest = pack_directory_digest(self.root)
        sealed = dict(PACK)
        sealed["signed"] = signed_block(
            digest, name="Ada", private_key=private, at="2026-12-20T12:00:00Z"
        )
        path.write_text(dump_text(sealed), encoding="utf-8")
        before = path.read_bytes()
        pack = Pack.from_file(path)
        self.assertEqual(path.read_bytes(), before)
        self.assertTrue(pack.upgraded)
        self.assertFalse(pack.dirty)
        self.assertTrue(pack.is_signed())
        reading = read_pack_seal(self.root, {"Ada": public})
        self.assertTrue(reading.get("verifiable"))

    def test_compatibility_search_lives_in_one_module(self):
        """GEN1-R01: the temporary search lives in one module; Pack does not copy it."""
        search = REPO / "models/pydantic/legacy_format.py"
        self.assertTrue(search.is_file())
        pack_source = (REPO / "models/pydantic/pack.py").read_text(encoding="utf-8")
        self.assertNotIn("legacy_format", pack_source)


if __name__ == "__main__":
    unittest.main()
