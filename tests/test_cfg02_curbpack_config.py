"""CFG-02. curbpack.json has one class.

CFG2-R01, CFG2-R02, CFG2-R03. Studio and curbcheck read packs, directory paths,
namespace, and requirement selection through CurbpackConfig. The file has no
user-home overlay. No product page reads selection.json in place of this file.
Saves write through CurbpackConfig. Load upgrades. Save writes the current
format. app/server.py, discovery/door.py, and the pack editor do not write the
file themselves. _claim_requirement_catalog is gone. A claim list for the open
repository comes from CurbpackConfig. The living pages still name that class.
"""

from __future__ import annotations

import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from app.server import Workspace, make_handler
from checks.defaults import created_curbpack
from checks.run import packs_dir, run_repository
from claims.bind import build_claim
from common.jsonio import dump_text, write_json
from common.store import save_requirement
from common.validate import load_curbpack, save_curbpack
from discovery.door import save_directory_fields, set_open_repo
from discovery.repos import add_repo, load_repos, save_repos
from models.pydantic.curbpack import CurbpackConfig
from requirements.extract.pipeline import draft_pack
from requirements.workspace import create_extraction_copy, mark_selected
from studio.upgrade import reset_upgrade_session


REQUIREMENT = {
    "id": "REQ-A",
    "pack_id": "cra-baseline",
    "namespace": "RISE/CRA baseline",
    "status": "draft",
    "source": {
        "framework": "EU",
        "instrument": "CRA",
        "identifier": "CELEX:32024R2847",
        "language": "en",
        "url": "https://example.invalid/cra",
    },
    "references": [{"nr": 1, "locator": "VII.1(a)", "law_text": "its intended purpose"}],
}

OTHER_REQUIREMENT = {
    "id": "REQ-OTHER",
    "pack_id": "other-pack",
    "namespace": "RISE/Other pack",
    "status": "draft",
    "source": {
        "framework": "EU",
        "instrument": "CRA",
        "identifier": "CELEX:32024R2847",
        "language": "en",
        "url": "https://example.invalid/cra",
    },
    "references": [{"nr": 1, "locator": "VII.1(b)", "law_text": "other pack text"}],
}


def _page(url: str) -> str:
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            return response.read().decode()
    except urllib.error.HTTPError as exc:
        return exc.read().decode()


def _post(url: str, form: dict) -> str:
    data = urllib.parse.urlencode(form).encode()
    request = urllib.request.Request(url, data=data, method="POST")
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode()


def _starts_with_format_version(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    stored = json.loads(text)
    stripped = text.lstrip()
    return list(stored)[:1] == ["format_version"] and (
        stripped.startswith('{"format_version"') or stripped.startswith('{\n  "format_version"')
    )


def _claim() -> dict:
    claim = build_claim(
        claim_id="claim-a",
        requirement=REQUIREMENT,
        source="documents",
        args={"path": "README.md"},
        checks=[{"check": "exist", "args": {"paths": ["README.md"]}}],
        description="The file is the evidence.",
    )
    claim.pop("format_version", None)
    return claim


def _other_pack() -> dict:
    pack = draft_pack()
    pack["id"] = "other-pack"
    pack["name"] = "Other pack"
    pack["namespace"] = "RISE/Other pack"
    pack.pop("format_version", None)
    return pack


class Cfg02WorkspaceFixture:
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        reset_upgrade_session()

    def _workspace(self, document: dict | None = None) -> Path:
        repo = self.root / "widget"
        repo.mkdir()
        (repo / "README.md").write_text("hello\n", encoding="utf-8")
        pack = draft_pack()
        pack.pop("format_version", None)
        pack_dir = repo / "tree" / "packs" / "cra-baseline" / pack["version"]
        pack_dir.mkdir(parents=True)
        write_json(pack_dir / "pack.json", pack)
        save_requirement(pack_dir, dict(REQUIREMENT), published=False)
        claims_dir = repo / "kept" / "claims"
        claims_dir.mkdir(parents=True)
        write_json(claims_dir / "claim-a.json", _claim())
        path = repo / "curbpack.json"
        path.write_text(
            dump_text(
                document
                or created_curbpack(
                    packs=["cra-baseline"],
                    packs_dir="tree/packs",
                    claims_dir="kept/claims",
                    results_dir="runs/out",
                    reports_dir="signed/reports",
                    namespace_base="RISE",
                )
            ),
            encoding="utf-8",
        )
        save_repos(self.root, add_repo(self.root, load_repos(self.root), name="Widget", path=str(repo)))
        set_open_repo(self.root, "widget")
        return repo

    def _serve(self) -> str:
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Workspace(self.root)))
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        return f"http://127.0.0.1:{httpd.server_address[1]}"

    def _point_selection_at_other_pack(self) -> Path:
        copy = create_extraction_copy(self.root, "other-pack", _other_pack(), at="2026-12-22T090000Z")
        save_requirement(copy, dict(OTHER_REQUIREMENT), published=False)
        mark_selected(self.root, "other-pack", copy.name)
        return copy


class Cfg02ReaderWriterTest(Cfg02WorkspaceFixture, unittest.TestCase):
    def test_studio_and_curbcheck_read_product_fields_through_curbpack_config(self):
        """CFG2-R01: Studio and curbcheck read packs, directories, namespace, and requirement selection through CurbpackConfig."""
        document = created_curbpack(
            packs=["cra-baseline"],
            packs_dir="tree/packs",
            claims_dir="kept/claims",
            results_dir="runs/out",
            reports_dir="signed/reports",
            namespace_base="ACME",
            requirements=["REQ-A"],
        )
        repo = self._workspace(document)
        path = repo / "curbpack.json"
        loaded = CurbpackConfig.from_file(path)
        self.assertEqual(loaded.packs, ["cra-baseline"])
        self.assertEqual(loaded.packs_dir, "tree/packs")
        self.assertEqual(loaded.claims_dir, "kept/claims")
        self.assertEqual(loaded.namespace_base, "ACME")
        self.assertEqual(loaded.requirements, ["REQ-A"])
        self.assertEqual(load_curbpack(path)["packs"], ["cra-baseline"])
        self.assertEqual(packs_dir(repo), repo / "tree" / "packs")
        result, _code = run_repository(repo)
        self.assertEqual([row["id"] for row in result.get("packs") or []], ["cra-baseline"])

        base = self._serve()
        check_page = _page(base + "/check?repo=widget")
        claims_page = _page(base + "/claims?repo=widget")
        project_page = _page(base + "/project")
        requirements_page = _page(base + "/requirements?repo=widget")
        self.assertIn("CRA baseline", check_page)
        self.assertIn("REQ-A", check_page)
        self.assertIn("tree/packs", check_page)
        self.assertIn("kept/claims", claims_page)
        self.assertIn("REQ-A", claims_page)
        self.assertIn('value="tree/packs"', project_page)
        self.assertIn("ACME", requirements_page)
        self.assertEqual(path.read_bytes(), dump_text(document).encode("utf-8"))

    def test_curbpack_json_has_no_user_home_overlay(self):
        """CFG2-R01: a home curbpack.json does not overlay the product file."""
        repo = self._workspace()
        path = repo / "curbpack.json"
        home = self.root / "home"
        overlay = home / ".curbpack" / "curbpack.json"
        overlay.parent.mkdir(parents=True)
        overlay.write_text(
            dump_text(
                created_curbpack(
                    packs=["home-pack"],
                    packs_dir="home/packs",
                    claims_dir="home/claims",
                    namespace_base="HOME",
                )
            ),
            encoding="utf-8",
        )
        with patch.dict(os.environ, {"HOME": str(home)}):
            loaded = CurbpackConfig.from_file(path)
            self.assertEqual(loaded.packs, ["cra-baseline"])
            self.assertEqual(loaded.packs_dir, "tree/packs")
            self.assertEqual(loaded.namespace_base, "RISE")
            self.assertEqual(packs_dir(repo), repo / "tree" / "packs")
            base = self._serve()
            check_page = _page(base + "/check?repo=widget")
            project_page = _page(base + "/project")
            self.assertIn("CRA baseline", check_page)
            self.assertNotIn("home-pack", check_page)
            self.assertIn('value="tree/packs"', project_page)
            self.assertNotIn("home/packs", project_page)
            self.assertNotIn("HOME", project_page)

    def test_product_pages_do_not_read_selection_json_in_place_of_curbpack_json(self):
        """CFG2-R01: no product page reads selection.json in place of curbpack.json."""
        repo = self._workspace()
        self._point_selection_at_other_pack()
        self.assertTrue((self.root / "selection.json").is_file())
        base = self._serve()
        check_page = _page(base + "/check?repo=widget")
        claims_page = _page(base + "/claims?repo=widget")
        discover_page = _page(base + "/discover?repo=widget")
        project_page = _page(base + "/project")
        self.assertIn("CRA baseline", check_page)
        self.assertNotIn("Other pack", check_page)
        self.assertIn("REQ-A", claims_page)
        self.assertNotIn("REQ-OTHER", claims_page)
        self.assertIn("cra-baseline", discover_page)
        self.assertNotIn("other-pack", discover_page)
        self.assertIn('value="tree/packs"', project_page)
        self.assertEqual(load_curbpack(repo / "curbpack.json")["packs"], ["cra-baseline"])

    def test_product_configuration_saves_write_through_curbpack_config(self):
        """CFG2-R02: a saved product configuration is written by CurbpackConfig in the current format."""
        document = created_curbpack(
            packs=["cra-baseline"],
            packs_dir="tree/packs",
            claims_dir="kept/claims",
            results_dir="runs/out",
            reports_dir="signed/reports",
        )
        repo = self._workspace(document)
        path = repo / "curbpack.json"
        loaded = CurbpackConfig.from_file(path)
        self.assertTrue(loaded.upgraded)
        self.assertEqual(path.read_bytes(), dump_text(document).encode("utf-8"))

        save_directory_fields(repo, packs_dir="other/packs", do_upgrade=True)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["packs_dir"], "other/packs")
        self.assertIsInstance(CurbpackConfig.from_file(path), CurbpackConfig)

        path.write_text(dump_text(document), encoding="utf-8")
        from app.server import _write_curbpack

        _write_curbpack(repo, ["cra-baseline", "other"], do_upgrade=True)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)

        path.write_text(dump_text(document), encoding="utf-8")
        form = {
            "repo": "widget",
            "action": "save",
            "packs": "cra-baseline",
            "exclude_requirements": "",
            "packs_dir": "tree/packs",
            "claims_dir": "kept/claims",
            "results_dir": "runs/out",
            "reports_dir": "signed/reports",
            "namespace_base": "CHANGED",
            "search_hints": json.dumps(document.get("search_hints") or {}),
            "upgrade": "1",
        }
        _post(self._serve() + "/requirements/curbpack", form)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertTrue(_starts_with_format_version(path))
        self.assertEqual(stored["format_version"], 1)
        self.assertEqual(stored["namespace_base"], "CHANGED")
        self.assertNotIn("dirty", stored)
        self.assertNotIn("upgraded", stored)

        current = dict(document)
        current["format_version"] = 1
        current["namespace_base"] = "SAVED"
        save_curbpack(path, current)
        stored = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(stored["namespace_base"], "SAVED")
        self.assertEqual(stored["format_version"], 1)


class Cfg02ClaimListTest(Cfg02WorkspaceFixture, unittest.TestCase):
    def test_unused_pointer_preference_is_gone_and_claim_list_comes_from_curbpack_config(self):
        """CFG2-R03: _claim_requirement_catalog is gone and the open-repository claim list comes from CurbpackConfig."""
        import app.server as server

        repo = self._workspace()
        self._point_selection_at_other_pack()
        self.assertFalse(hasattr(server, "_claim_requirement_catalog"))
        self.assertFalse(hasattr(server, "_selected_requirement_ids"))
        self.assertFalse(hasattr(server, "_requirement_lookup"))
        self.assertFalse(hasattr(server, "_selected_pack_requirements"))
        self.assertFalse(hasattr(server, "_curbpack_pack_requirements"))

        loaded = CurbpackConfig.from_file(repo / "curbpack.json")
        self.assertEqual(loaded.packs, ["cra-baseline"])
        lookup = server._claims_lookup(Workspace(self.root), {"repo": ["widget"]})
        self.assertIn("REQ-A", lookup)
        self.assertNotIn("REQ-OTHER", lookup)

        page = _page(self._serve() + "/claims?repo=widget")
        self.assertIn("REQ-A", page)
        self.assertNotIn("REQ-OTHER", page)
        self.assertIn("claim-a", page)

        root = Path(__file__).resolve().parents[1]
        ownership = "`CurbpackConfig` is the class for `curbpack.json`. That file has no user overlay."
        loads_and_saves = "One configuration is one Pydantic class, and that class loads and saves its own files."
        workspace_page = (root / "docs/reference/workspace.md").read_text(encoding="utf-8")
        configuration_page = (root / "docs/reference/configuration.md").read_text(encoding="utf-8")
        self.assertIn(loads_and_saves, workspace_page)
        self.assertIn(ownership, workspace_page)
        self.assertIn(loads_and_saves, configuration_page)
        self.assertIn(ownership, configuration_page)
