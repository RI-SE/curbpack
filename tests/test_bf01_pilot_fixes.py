"""BF-01. Discovery uses the same requirement selection as Check."""

from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.server import Workspace, _copy_claim_counts
from claims.ui.http import _pack_context
from common.jsonio import write_json
from common.store import save_requirement
from discovery.door import created_curbpack, repo_pack_requirements
from discovery.repos import add_repo, find_repo, load_repos, save_repos
from requirements.extract.pipeline import draft_pack, extract_annex_vii_risk
from requirements.workspace import create_extraction_copy
from studio.claim.discover_model import _discover_pack_rows, _start_pack_discover


def _requirement(requirement_id: str, pack_id: str) -> dict:
    requirement = extract_annex_vii_risk()
    requirement["id"] = requirement_id
    requirement["pack_id"] = pack_id
    return requirement


def _product(root: Path, **selection) -> tuple[Workspace, Path, dict]:
    repo = root / "product"
    repo.mkdir()
    pack = draft_pack()
    pack["id"] = "house"
    pack["name"] = "House"
    copy = create_extraction_copy(root, "house", pack, at="2026-12-10T120000Z")
    for requirement_id in ("REQ-KEEP", "REQ-SKIP"):
        save_requirement(copy, _requirement(requirement_id, "house"), published=False)
    shutil.copytree(copy, repo / "curbpack" / "packs" / "house" / pack["version"])
    write_json(repo / "curbpack.json", created_curbpack(packs=["house"], **selection))
    data = load_repos(root)
    add_repo(root, data, name="Fixture product", path=str(repo))
    save_repos(root, data)
    row = find_repo(load_repos(root), "fixture-product")
    return Workspace(root), repo, row


def _ids(requirements: list[dict]) -> list[str]:
    return [item["id"] for item in requirements]


class DiscoverySelectionTest(unittest.TestCase):
    def test_exclude_drops_the_id_from_the_count_and_the_job(self):
        """BF-R01. exclude_requirements removes that id from Discovery only."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ws, repo, row = _product(root, exclude_requirements=["REQ-SKIP"])
            self.assertEqual(
                _ids(repo_pack_requirements(repo, "house")),
                ["REQ-KEEP", "REQ-SKIP"],
            )
            self.assertEqual(_discover_pack_rows(ws, row)[0]["requirements"], 1)
            self.assertEqual(_copy_claim_counts(root, repo, "house", "")[0], 1)
            self.assertEqual(_ids(_pack_context(root, "fixture-product", "house")["requirements"]), ["REQ-KEEP"])
            with patch("studio.claim.discover_model.start_discover_job") as started:
                _start_pack_discover(ws, "fixture-product", "house", {})
            self.assertEqual(_ids(started.call_args.kwargs["requirements"]), ["REQ-KEEP"])

    def test_requirements_keeps_only_the_named_id(self):
        """BF-R01. The requirements list is the selection when that key is present."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ws, repo, row = _product(root, requirements=["REQ-KEEP"])
            self.assertEqual(_discover_pack_rows(ws, row)[0]["requirements"], 1)
            self.assertEqual(_copy_claim_counts(root, repo, "house", "")[0], 1)
            with patch("studio.claim.discover_model.start_discover_job") as started:
                _start_pack_discover(ws, "fixture-product", "house", {})
            self.assertEqual(_ids(started.call_args.kwargs["requirements"]), ["REQ-KEEP"])

    def test_an_id_from_another_pack_does_not_drop_this_pack(self):
        """BF-R01. An exclude id that is not in this pack is ignored."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ws, _repo, row = _product(root, exclude_requirements=["OTHER-PACK-REQ"])
            self.assertEqual(_discover_pack_rows(ws, row)[0]["requirements"], 2)
            with patch("studio.claim.discover_model.start_discover_job") as started:
                _start_pack_discover(ws, "fixture-product", "house", {})
            self.assertEqual(
                _ids(started.call_args.kwargs["requirements"]),
                ["REQ-KEEP", "REQ-SKIP"],
            )
