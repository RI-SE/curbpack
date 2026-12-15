"""DOC-04. packs2.md stays the one Packs v2 authority."""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Packs2AuthorityTest(unittest.TestCase):
    def test_no_competing_docs_models_packs2(self):
        self.assertFalse((ROOT / "docs" / "models" / "packs2.md").exists())

    def test_generated_schema_readme_defers_to_packs2(self):
        readme = (ROOT / "models" / "schema" / "README.md").read_text(encoding="utf-8")
        self.assertIn("docs/reference/packs2.md", readme)
        self.assertIn("normative", readme.lower())


if __name__ == "__main__":
    unittest.main()
