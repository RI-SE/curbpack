"""AD-02: the CRA text adapter extracts Annex V.

Story: docs/agile/epics/done/14-regulation-adapters/stories/done/AD-02-cra-annex-v.md
Criteria: AD2-R01 (Annex V is ready on the text adapter), AD2-R02 (provisions
match the 8 loci the story names). The story's "Do not copy" section has a
narrow guard at the end.

The locus list below is the story's oracle and is written out here on purpose.
The pinned Formex package is read only to compare the wording of each locus.
It is not the adapter. The adapter is the fixture plus the text atomizer.
"""

from __future__ import annotations

import unittest

from requirements.extract.adapter import ADAPTERS, load_adapter, section_provisions
from requirements.extract.atomize import atomize
from studio.pack.impl.extract.adapter import extract_section_provisions

_DATA = (ADAPTERS / ".." / "data").resolve()
_FORMEX_CRA = _DATA / "official_xml" / "cra"

# AD-02: "loci 1-8".
_LOCI = ["1", "2", "3", "4", "5", "6", "7", "8"]


def _flat(text: str) -> str:
    return " ".join(text.split())


class CraAnnexVTest(unittest.TestCase):
    def setUp(self):
        self.adapter_dir = ADAPTERS / "cra"
        self.adapter = load_adapter(self.adapter_dir / "adapter.json")
        self.sections = {item["id"]: item for item in self.adapter["sections"]}

    def _cut(self):
        """Section V as the adapter cuts it. The fixture must exist first, so a missing file is the failure."""
        fixture = (self.adapter_dir / "../../data/annex_v.txt").resolve()
        self.assertTrue(fixture.is_file(), f"Annex V fixture is missing: {fixture}")
        return section_provisions(self.adapter_dir, self.adapter, "V")

    def test_ad2_r01_section_v_is_ready_with_a_fixture_under_the_studio_adapter(self):
        """Given the Studio cra adapter, when adapter.json is read, then V is in_scope and ready with its Annex V fixture."""
        section = self.sections["V"]
        self.assertTrue(section["in_scope"])
        self.assertTrue(section["ready"])
        self.assertEqual(section["fixture"], "../../data/annex_v.txt")
        self.assertTrue((self.adapter_dir / section["fixture"]).resolve().is_file())

        # Every other section keeps the flags it has after AD-01.
        for section_id in ("I", "II", "VII"):
            with self.subTest(section=section_id):
                self.assertTrue(self.sections[section_id]["in_scope"])
                self.assertTrue(self.sections[section_id]["ready"])
        for section_id in ("III", "IV", "VI"):
            with self.subTest(section=section_id):
                self.assertFalse(self.sections[section_id]["in_scope"])
                self.assertFalse(self.sections[section_id]["ready"])
        # VIII is in scope and not ready. This story adds no annex text for it.
        # Its own story (AD-03) adds data/annex_viii.txt and flips the flag, so
        # VIII is ready here only when its own annex text exists (plan/AD-02.md D1).
        viii = self.sections["VIII"]
        own = _DATA / "annex_viii.txt"
        self.assertTrue(viii["in_scope"])
        self.assertEqual(viii["ready"], own.is_file())
        self.assertEqual("fixture" in viii, own.is_file())

        # cra-xml stays out of this story.
        xml = load_adapter(ADAPTERS / "cra-xml" / "adapter.json")
        xml_sections = {item["id"]: item for item in xml["sections"]}
        for section_id in ("II", "V"):
            with self.subTest(section=f"cra-xml {section_id}"):
                self.assertTrue(xml_sections[section_id]["in_scope"])
                self.assertFalse(xml_sections[section_id]["ready"])
                self.assertNotIn("fixture", xml_sections[section_id])

    def test_ad2_r02_atomizer_returns_the_eight_loci(self):
        """Given the Annex V fixture, when the text atomizer runs, then loci 1-8 come back, none missing, added or renamed."""
        cut = self._cut()
        fixture = (self.adapter_dir / self.sections["V"]["fixture"]).resolve()
        atoms = atomize(fixture.read_text(encoding="utf-8"))
        self.assertEqual([item["locus"] for item in atoms], _LOCI)
        self.assertEqual([item["locus"] for item in cut["provisions"]], _LOCI)

    def test_ad2_r02_law_text_matches_the_pinned_official_text(self):
        """The law_text of each locus is the wording in the pinned Formex package, whitespace aside."""
        cut = self._cut()
        by_locus = {item["locus"]: _flat(item["law_text"]) for item in cut["provisions"]}
        official = extract_section_provisions(_FORMEX_CRA, "V")["provisions"]
        self.assertEqual([item["locus"] for item in official], _LOCI)
        for item in official:
            with self.subTest(locus=item["locus"]):
                self.assertEqual(by_locus[item["locus"]], _flat(item["law_text"]))

    def test_ad2_r02_law_text_carries_the_annex_v_wording(self):
        """Spot checks that do not depend on the Formex code path."""
        cut = self._cut()
        by_locus = {item["locus"]: _flat(item["law_text"]) for item in cut["provisions"]}
        self.assertEqual(sorted(by_locus), sorted(_LOCI))
        self.assertIn("unique identification of the product with digital elements", by_locus["1"])
        self.assertIn("authorised representative", by_locus["2"])
        self.assertIn("issued under the sole responsibility of the provider", by_locus["3"])
        self.assertIn("which may include a photograph", by_locus["4"])
        self.assertIn("relevant Union harmonisation legislation", by_locus["5"])
        self.assertIn("cybersecurity certification", by_locus["6"])
        self.assertIn("name and number of the notified body", by_locus["7"])
        self.assertEqual(by_locus["8"], "Additional information:")
        self.assertNotIn("shall contain all of the following information", by_locus["1"])

    def test_ad2_do_not_copy_adapter_directory_is_unchanged_and_no_yaml_comes_in(self):
        """No claim prompt, hunt map or unaccepted claim package comes in with Annex V.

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
