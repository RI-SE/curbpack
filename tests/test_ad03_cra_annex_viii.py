"""AD-03: the CRA text adapter has Annex VIII ready.

Story: docs/agile/epics/done/14-regulation-adapters/stories/done/AD-03-cra-annex-viii.md
Criteria: AD3-R01 (Annex VIII is ready on the text adapter). The cut itself
is a person looking in adapter-studio and an AI review. This file does not
name a locus and does not read law_text. The story's "Do not copy" section
has a narrow guard at the end.
"""

from __future__ import annotations

import unittest

from requirements.extract.adapter import ADAPTERS, load_adapter

_DATA = (ADAPTERS / ".." / "data").resolve()

_READY = {
    "I": "../../data/annex_i.txt",
    "II": "../../data/annex_ii.txt",
    "V": "../../data/annex_v.txt",
    "VII": "../../data/annex_vii.txt",
}


class CraAnnexViiiTest(unittest.TestCase):
    def setUp(self):
        self.adapter_dir = ADAPTERS / "cra"
        self.adapter = load_adapter(self.adapter_dir / "adapter.json")
        self.sections = {item["id"]: item for item in self.adapter["sections"]}

    def test_ad3_r01_section_viii_is_ready_with_a_fixture_under_the_studio_adapter(self):
        """Given the Studio cra adapter, when adapter.json is read, then VIII is in_scope and ready with its Annex VIII fixture."""
        section = self.sections["VIII"]
        self.assertTrue(section["in_scope"])
        self.assertTrue(section["ready"])
        self.assertEqual(section["fixture"], "../../data/annex_viii.txt")
        self.assertTrue((self.adapter_dir / section["fixture"]).resolve().is_file())

        for section_id, fixture in _READY.items():
            with self.subTest(section=section_id):
                self.assertTrue(self.sections[section_id]["in_scope"])
                self.assertTrue(self.sections[section_id]["ready"])
                self.assertEqual(self.sections[section_id]["fixture"], fixture)
                self.assertTrue((self.adapter_dir / fixture).resolve().is_file())
        for section_id in ("III", "IV", "VI"):
            with self.subTest(section=section_id):
                self.assertFalse(self.sections[section_id]["in_scope"])
                self.assertFalse(self.sections[section_id]["ready"])
                self.assertNotIn("fixture", self.sections[section_id])

        xml = load_adapter(ADAPTERS / "cra-xml" / "adapter.json")
        viii = next(item for item in xml["sections"] if item["id"] == "VIII")
        self.assertTrue(viii["in_scope"])
        self.assertFalse(viii["ready"])
        self.assertNotIn("fixture", viii)

    def test_ad3_do_not_copy_adapter_directory_is_unchanged_and_no_yaml_comes_in(self):
        """No claim prompt, hunt map or unaccepted claim package comes in with Annex VIII.

        A narrow guard: it passes before and after, and it catches a copied hunt YAML or a new
        file in the adapter directory. It does not recognize every possible claim package.
        """
        names = sorted(
            path.relative_to(self.adapter_dir).as_posix()
            for path in self.adapter_dir.rglob("*")
            if not path.name.startswith(".")
        )
        self.assertEqual(
            names,
            ["adapter.json", "prompts", "prompts/discovery_hints.txt", "prompts/interpret.txt"],
        )
        data = sorted(path.name for path in _DATA.rglob("*") if path.is_file())
        self.assertEqual([name for name in data if name.endswith((".yaml", ".yml"))], [])


if __name__ == "__main__":
    unittest.main()
