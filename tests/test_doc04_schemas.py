"""DOC-04. Generated document schemas match the shared Pydantic models."""

from __future__ import annotations

import importlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "models" / "schema"

DOCUMENTS = (
    ("pack", "models.pydantic.pack", "Pack"),
    ("run_result", "models.pydantic.run_result", "RunResult"),
    ("claim", "models.pydantic.claim", "Claim"),
    ("requirement", "models.pydantic.requirement", "Requirement"),
    ("curbpack", "models.pydantic.curbpack", "CurbpackConfig"),
    ("review_report", "models.pydantic.review_report", "ReviewReport"),
    ("remedy_report", "models.pydantic.remedy_report", "RemedyReport"),
    ("review_items", "models.pydantic.review_items", "ReviewItems"),
)


class DocumentSchemaTest(unittest.TestCase):
    def test_checked_in_schemas_match_model_json_schema(self):
        for name, module_name, class_name in DOCUMENTS:
            with self.subTest(document=name):
                module = importlib.import_module(module_name)
                cls = getattr(module, class_name)
                expected = json.dumps(cls.model_json_schema(mode="validation"), indent=2, sort_keys=True) + "\n"
                path = SCHEMA_DIR / f"{name}.schema.json"
                self.assertTrue(path.is_file(), f"missing {path}")
                self.assertEqual(path.read_text(encoding="utf-8"), expected)

    def test_schema_readme_states_packs2_is_normative(self):
        readme = (SCHEMA_DIR / "README.md").read_text(encoding="utf-8")
        self.assertIn("packs2.md", readme)
        self.assertIn("not replace them", readme.lower())


if __name__ == "__main__":
    unittest.main()
