#!/usr/bin/env python3
"""Generate JSON Schema files from the shared document Pydantic models.

The normative contract stays docs/reference/packs2.md (and the other document
pages named in ARCH-02). These files are derived output for callers that need
JSON Schema. They do not change the norm.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "models" / "schema"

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


def schema_text(cls: type) -> str:
    schema = cls.model_json_schema(mode="validation")
    return json.dumps(schema, indent=2, sort_keys=True) + "\n"


def generate() -> list[Path]:
    import importlib

    OUT.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for name, module_name, class_name in DOCUMENTS:
        module = importlib.import_module(module_name)
        cls = getattr(module, class_name)
        path = OUT / f"{name}.schema.json"
        path.write_text(schema_text(cls), encoding="utf-8")
        written.append(path)
    return written


def main() -> int:
    paths = generate()
    for path in paths:
        print(path.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    raise SystemExit(main())
