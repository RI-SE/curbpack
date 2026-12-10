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
from checks.labels import check_remediation
from studio.claim.discover_model import _discover_pack_rows, _start_pack_discover
from studio.review.impl.remedy_report import _history_lines
from review.view_html import render_review_board
from studio.review.review_page import review_page
from studio.review.technical_details import _check_time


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


class RemedyHistoryAndCheckTimeTest(unittest.TestCase):
    def test_a_repeated_transition_is_printed_once(self):
        """BF-R02. The history line does not repeat a transition already in the note."""
        same = _history_lines(
            {
                "remediation_history": [
                    {
                        "date": "2026-01-01",
                        "remediation": "must_fix -> pass",
                        "transition": "must_fix -> pass",
                    }
                ]
            }
        )
        self.assertEqual(same, ["2026-01-01 must_fix -> pass"])
        kept = _history_lines(
            {
                "remediation_history": [
                    {
                        "date": "2026-01-01",
                        "remediation": "Replaced the placeholder.",
                        "transition": "must_fix -> pass",
                    }
                ]
            }
        )
        self.assertEqual(kept, ["2026-01-01 Replaced the placeholder. must_fix -> pass"])

    def test_check_time_reads_the_run_directory_stamp(self):
        """BF-R02. A Studio run directory carries the stamp when the file is run-result.json."""
        directory = {"selected_result": "run-result_20260101T120000Z/run-result.json"}
        legacy = {"selected_result": "run-result_20260101T120000Z.json"}
        self.assertEqual(_check_time(directory), "2026-01-01 12:00:00 UTC")
        self.assertEqual(_check_time(legacy), "2026-01-01 12:00:00 UTC")
        self.assertEqual(_check_time({"selected_result": ""}), "")


class MissingFileRemedyTest(unittest.TestCase):
    def test_a_missing_file_says_restore_and_has_no_rediscover(self):
        """BF-R03. An absent file is restored. Re-Discover stays for other failures."""
        self.assertEqual(
            check_remediation({"check": "exist"}, "fail.md is absent"),
            "Restore the missing file.",
        )
        self.assertEqual(
            check_remediation(
                {"check": "contents", "args": {"probes": [{"kind": "pattern"}]}},
                "SECURITY.md matches forbidden pattern 'TODO'",
            ),
            "Remove the forbidden text.",
        )
        claim = {
            "id": "claim-a",
            "status": "fail",
            "checks": [
                {
                    "index": 0,
                    "check": "exist",
                    "status": "fail",
                    "detail": "fail.md is absent",
                    "args": {"paths": ["fail.md"]},
                    "paths": [{"path": "fail.md", "state": "missing"}],
                }
            ],
        }
        page = review_page(
            {"run_result": {"claims": []}, "claims": []},
            None,
            door={
                "repo_id": "alpha",
                "review_mode": "remediation",
                "selected_result": "/tmp/run-result_20260101T120000Z.json",
                "presentation": {"groups": [{"id": "REQ-A", "claims": [claim]}]},
            },
        ).decode()
        self.assertIn("Restore the missing file.", page)
        self.assertIn(">Find</button>", page)
        self.assertNotIn(">Re-Discover</button>", page)
        self.assertNotIn(">Re-Discover</a>", page)
        board = render_review_board(
            {
                "groups": [
                    {"id": "REQ-A", "open": True, "claims": [claim]},
                    {
                        "id": "REQ-B",
                        "open": True,
                        "claims": [
                            {
                                "id": "claim-b",
                                "status": "fail",
                                "checks": [
                                    {
                                        "index": 0,
                                        "check": "contents",
                                        "status": "fail",
                                        "detail": "SECURITY.md matches forbidden pattern 'TODO'",
                                    }
                                ],
                            }
                        ],
                    },
                ]
            },
            repo_id="alpha",
            selected_result="/tmp/run-result_20260101T120000Z.json",
        )
        absent_card, other_card = board.split('data-claim="claim-b"', 1)
        self.assertNotIn(">Re-Discover</button>", absent_card)
        self.assertIn(">Re-Discover</button>", other_card)


class CheckPageSentenceTest(unittest.TestCase):
    def test_the_check_page_does_not_say_reports_are_not_generated(self):
        """BF-R04. Delete the stale clause. The sentences before it stay."""
        from studio.check.check_page import check_page

        page = check_page(None, None, editor={"repo_id": "alpha"}).decode()
        self.assertNotIn("Reports are not generated yet.", page)
        self.assertIn(
            "Check writes a Result. Review saves decisions on that Result until Sign locks them. "
            "A signed review opens read-only. Remediation starts from that signed review, "
            "and Sign locks that work too.",
            page,
        )
