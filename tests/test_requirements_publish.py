"""Working-copy edits keep a signature only when the payload is unchanged."""

from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path

from common.canonical import version_digest
from common.errors import ModelError
from common.signing import generate_keypair
from claims.bind import build_claim
from common.store import load_pack_directory, load_requirement, save_pack, save_requirement
from requirements.consolidate import apply_consolidation
from requirements.editing import (
    apply_edits,
    assign_reference_numbers,
    publish_requirement,
    save_working_requirement,
)
from requirements.extract.adapter import ADAPTERS, load_adapter
from requirements.extract.pipeline import draft_pack, extract_annex_vii_risk
from requirements.workspace import (
    extract_section,
    list_published_versions,
    select_published_pack,
)


def _with_edition(requirement: dict) -> dict:
    source = dict(requirement["source"])
    source["edition"] = "2024-11-20"
    return apply_edits(
        requirement,
        {
            "source": source,
            "remediation_hint": "The file should be the product's own assessment, not a placeholder.",
        },
    )


class WorkingEditTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_same_value_edit_keeps_signed_and_stale_save_does_not_write(self):
        private, _public = generate_keypair()
        requirement = publish_requirement(
            _with_edition(extract_annex_vii_risk()),
            name="Ada Jurist",
            private_key=private,
            at="2026-10-12T09:00:00Z",
        )
        again = apply_edits(requirement, {"remediation_hint": requirement["remediation_hint"]})
        self.assertEqual(again["signed"], requirement["signed"])
        changed = apply_edits(requirement, {"remediation_hint": "A different hint."})
        self.assertNotIn("signed", changed)
        self.assertEqual(changed["discovery_hints"], requirement["discovery_hints"])
        root = Path(self.tmp.name)
        save_pack(root, draft_pack())
        save_requirement(root, requirement, published=True)
        digest = version_digest(requirement)
        save_working_requirement(root, changed, expected_digest=digest)
        with self.assertRaises(ModelError):
            save_working_requirement(root, requirement, expected_digest=digest)
        self.assertEqual(
            load_requirement(root / "CRA-ANNEX-VII-RISK.json")["remediation_hint"],
            "A different hint.",
        )

    def test_reference_numbers_reload_and_omitted_hints_keep_args(self):
        requirement = extract_annex_vii_risk()
        requirement["discovery_hints"]["sources"][0]["args"] = {"path": "docs"}
        references = assign_reference_numbers(
            [
                {
                    "locator": requirement["references"][0]["locator"],
                    "law_text": requirement["references"][0]["law_text"],
                },
                {"locator": "VII.1(a)", "law_text": "a statement of the intended purpose"},
            ]
        )
        edited = apply_edits(requirement, {"references": references})
        self.assertEqual([item["nr"] for item in edited["references"]], [1, 2])
        self.assertEqual(edited["discovery_hints"]["sources"][0]["args"], {"path": "docs"})
        root = Path(self.tmp.name)
        save_pack(root, draft_pack())
        save_working_requirement(root, edited, expected_digest=version_digest(requirement))
        loaded = load_requirement(root / "CRA-ANNEX-VII-RISK.json")
        self.assertEqual([item["nr"] for item in loaded["references"]], [1, 2])
        self.assertEqual(loaded["discovery_hints"]["sources"][0]["args"], {"path": "docs"})


def _sample_proposals() -> list[dict]:
    return [
        {
            "locus": "3",
            "id": "CRA-ANNEX-VII-RISK",
            "locator": "VII.3",
            "discovery_hints": {
                "concepts": ["risk assessment"],
                "path_hints": ["*risk*assessment*", "*THREAT*"],
                "sources": [{"source": "documents"}],
            },
        },
        # Pipeline fixture only. Not a CRA id convention.
        {"locus": "1(a)", "id": "FIXTURE-VII-1A", "locator": "VII.1(a)"},
    ]


def _snapshot(directory: Path) -> dict[str, bytes]:
    return {
        path.relative_to(directory).as_posix(): path.read_bytes()
        for path in sorted(directory.rglob("*"))
        if path.is_file()
    }


class PublishedDirectoryReadTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.cra = load_adapter(ADAPTERS / "cra" / "adapter.json")

    def _extracted(self):
        return extract_section(
            self.root,
            ADAPTERS / "cra",
            self.cra,
            "VII",
            _sample_proposals(),
            draft_pack(),
            at="2026-10-13T090000Z",
        )


    def test_existing_published_directory_is_read_and_not_edited(self):
        result = self._extracted()
        destination = self.root / "published" / "cra-baseline" / "0.1.0"
        shutil.copytree(result["copy"], destination)
        before = _snapshot(destination)
        self.assertEqual(list_published_versions(self.root, "cra-baseline"), ["0.1.0"])
        self.assertEqual(select_published_pack(self.root, "cra-baseline", "0.1.0"), destination)
        released_pack, released = load_pack_directory(destination)
        point3 = next(item for item in released if item["id"] == "CRA-ANNEX-VII-RISK")
        changed = apply_edits(point3, {"remediation_hint": "must not write into the release"})
        with self.assertRaises(ModelError) as caught:
            save_working_requirement(
                destination, changed, expected_digest=version_digest(point3)
            )
        self.assertEqual(caught.exception.field, "path")
        with self.assertRaises(ModelError):
            apply_consolidation(
                destination,
                ["CRA-ANNEX-VII-RISK", "FIXTURE-VII-1A"],
                "CRA-ANNEX-VII-RISK",
                {},
                [
                    {
                        "locator": point3["references"][0]["locator"],
                        "law_text": point3["references"][0]["law_text"],
                    }
                ],
                digests={item["id"]: version_digest(item) for item in released},
            )
        self.assertEqual(_snapshot(destination), before)
        claim = build_claim(
            claim_id="risk-assessment-exists",
            requirement={"id": point3["id"], "namespace": "RISE/Example", "pack_id": "example"},
            source="documents",
            args={"path": "docs/annex-vii/risk_assessment.md"},
            checks=[{"check": "exist", "args": {"paths": ["docs/annex-vii/risk_assessment.md"]}}],
            description="The risk assessment file is the reviewed evidence.",
        )
        self.assertEqual(claim["requirement_id"], "CRA-ANNEX-VII-RISK")
        self.assertEqual(released_pack["id"], "cra-baseline")
        self.assertEqual(_snapshot(destination), before)


class WorkspaceBackendTest(unittest.TestCase):
    def test_workspace_lives_in_the_pack_backend(self):
        import inspect

        from requirements.workspace import list_published_versions as kept
        from studio.pack.impl.workspace import list_published_versions as backend

        self.assertIs(backend, kept)
        self.assertIn(
            "studio/pack/impl/workspace.py",
            inspect.getsourcefile(backend).replace("\\", "/"),
        )
