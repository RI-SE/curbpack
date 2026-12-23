"""AD-01: the CRA text adapter extracts Annex II.

Story: docs/agile/epics/done/14-regulation-adapters/stories/done/AD-01-cra-annex-ii.md
Criteria: AD1-R01 (Annex II is ready on the text adapter), AD1-R02 (provisions
match the 14 loci the story names), AD1-R03 (no hunt YAML or claim package).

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

# AD-01: "1-7, 8(a)-8(f), and 9".
_LOCI = [
    "1",
    "2",
    "3",
    "4",
    "5",
    "6",
    "7",
    "8(a)",
    "8(b)",
    "8(c)",
    "8(d)",
    "8(e)",
    "8(f)",
    "9",
]

_LEAD_IN = "detailed instructions or an internet address referring to such detailed instructions and information on:"


def _flat(text: str) -> str:
    return " ".join(text.split())


class CraAnnexIITest(unittest.TestCase):
    def setUp(self):
        self.adapter_dir = ADAPTERS / "cra"
        self.adapter = load_adapter(self.adapter_dir / "adapter.json")
        self.sections = {item["id"]: item for item in self.adapter["sections"]}

    def _cut(self):
        """Section II as the adapter cuts it. The fixture must exist first, so a missing file is the failure."""
        fixture = (self.adapter_dir / "../../data/annex_ii.txt").resolve()
        self.assertTrue(fixture.is_file(), f"Annex II fixture is missing: {fixture}")
        return section_provisions(self.adapter_dir, self.adapter, "II")

    def test_ad1_r01_section_ii_is_ready_with_a_fixture_under_the_studio_adapter(self):
        """Given the Studio cra adapter, when adapter.json is read, then II is in_scope and ready with its Annex II fixture."""
        section = self.sections["II"]
        self.assertTrue(section["in_scope"])
        self.assertTrue(section["ready"])
        self.assertEqual(section["fixture"], "../../data/annex_ii.txt")
        self.assertTrue((self.adapter_dir / section["fixture"]).resolve().is_file())

        # The sections this story does not change keep the flags they have.
        for section_id in ("I", "VII"):
            with self.subTest(section=section_id):
                self.assertTrue(self.sections[section_id]["in_scope"])
                self.assertTrue(self.sections[section_id]["ready"])
        for section_id in ("III", "IV", "VI"):
            with self.subTest(section=section_id):
                self.assertFalse(self.sections[section_id]["in_scope"])
                self.assertFalse(self.sections[section_id]["ready"])
        # V and VIII are in scope and not ready. This story adds no annex text for
        # them. Their own stories (AD-02, AD-03) add data/annex_v.txt and
        # data/annex_viii.txt and flip the flag, so a section is ready here only
        # when its own annex text exists (plan/AD-01.md D1).
        for section_id in ("V", "VIII"):
            with self.subTest(section=section_id):
                section = self.sections[section_id]
                own = _DATA / f"annex_{section_id.lower()}.txt"
                self.assertTrue(section["in_scope"])
                self.assertEqual(section["ready"], own.is_file())
                self.assertEqual("fixture" in section, own.is_file())

        # cra-xml stays out of this story.
        xml = load_adapter(ADAPTERS / "cra-xml" / "adapter.json")
        xml_sections = {item["id"]: item for item in xml["sections"]}
        for section_id in ("II", "V"):
            with self.subTest(section=f"cra-xml {section_id}"):
                self.assertTrue(xml_sections[section_id]["in_scope"])
                self.assertFalse(xml_sections[section_id]["ready"])
                self.assertNotIn("fixture", xml_sections[section_id])

    def test_ad1_r02_atomizer_returns_the_fourteen_loci(self):
        """Given the Annex II fixture, when the text atomizer runs, then the 14 story loci come back, none missing, added or renamed."""
        cut = self._cut()
        fixture = (self.adapter_dir / self.sections["II"]["fixture"]).resolve()
        atoms = atomize(fixture.read_text(encoding="utf-8"))
        self.assertEqual([item["locus"] for item in atoms], _LOCI)
        self.assertEqual([item["locus"] for item in cut["provisions"]], _LOCI)

    def test_ad1_r02_law_text_matches_the_pinned_official_text(self):
        """The law_text of each locus is the wording in the pinned Formex package, whitespace aside."""
        cut = self._cut()
        by_locus = {item["locus"]: _flat(item["law_text"]) for item in cut["provisions"]}
        official = extract_section_provisions(_FORMEX_CRA, "II")["provisions"]
        self.assertEqual([item["locus"] for item in official], _LOCI)
        for item in official:
            with self.subTest(locus=item["locus"]):
                self.assertEqual(by_locus[item["locus"]], _flat(item["law_text"]))

    def test_ad1_r02_law_text_carries_the_annex_ii_wording(self):
        """Spot checks that do not depend on the Formex code path."""
        cut = self._cut()
        by_locus = {item["locus"]: _flat(item["law_text"]) for item in cut["provisions"]}
        self.assertIn("name, registered trade name or registered trademark of the manufacturer", by_locus["1"])
        self.assertIn("coordinated vulnerability disclosure", by_locus["2"])
        self.assertIn("end-date of the support period", by_locus["7"])
        for letter in "abcdef":
            with self.subTest(letter=letter):
                self.assertIn(_LEAD_IN, by_locus[f"8({letter})"])
                self.assertIn(f"({letter}) ", by_locus[f"8({letter})"])
        self.assertIn("the secure decommissioning of the product", by_locus["8(d)"])
        self.assertIn("documentation requirements set out in Annex VII", by_locus["8(f)"])
        self.assertIn("software bill of materials", by_locus["9"])
        self.assertNotIn("At minimum, the product with digital elements shall be accompanied by", by_locus["1"])

    def test_ad1_r03_adapter_directory_is_unchanged_and_no_hunt_yaml_comes_in(self):
        """The annex text goes under requirements/extract/data. The cra adapter directory gains nothing, and no YAML comes in.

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
