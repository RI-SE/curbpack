"""SYS-03: product I/O follows curbpack.json path fields (workspace.md §2)."""

from __future__ import annotations

import copy
import json
import re
import shutil
import tempfile
import time
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from app.server import Workspace, _write_curbpack, make_handler
from claims.bind import build_claim, write_claim
from checks.run import claims_dir, packs_dir, reports_dir, results_dir, run_and_write, run_repository
from common.errors import ModelError
from common.jsonio import read_json, write_json
from common.store import load_requirement, save_pack, save_requirement
from common.validate import validate_curbpack_config, validate_requirement
from tests.config_dialog import button_has_hidden, config_all_markup, directory_input, save_button
from discovery.door import created_curbpack, open_paths, open_repo_id, save_directory_fields, set_open_repo
from discovery.repos import add_repo, load_repos, save_repos
from requirements.extract.pipeline import draft_pack
from requirements.workspace import create_extraction_copy, mark_selected


CREATED_SEARCH_HINTS = {
    "sources": [{"source": "documents"}, {"source": "git"}],
    "exclude_path_globs": [
        "**/node_modules/**",
        "**/.git/**",
        "**/dist/**",
        "**/build/**",
    ],
    "prefer_path_globs": ["**/docs/**", "**/SECURITY*", "**/README*"],
}

ALLOWED_CURBPACK_KEYS = [
    "claims_dir",
    "exclude_requirements",
    "format_version",
    "namespace_base",
    "packs",
    "packs_dir",
    "reports_dir",
    "requirements",
    "results_dir",
    "search_hints",
]


def _config(**overrides) -> dict:
    document = {
        "packs": ["cra-baseline"],
        "search_hints": copy.deepcopy(CREATED_SEARCH_HINTS),
        "packs_dir": "curbpack/packs",
        "claims_dir": "curbpack/claims",
        "results_dir": ".curbpack",
        "reports_dir": "curbpack/reports",
        "namespace_base": "RISE",
    }
    document.update(overrides)
    return document


def _requirement(requirement_id: str, pack_id: str = "cra-baseline") -> dict:
    return {
        "id": requirement_id,
        "pack_id": pack_id,
        "namespace": "RISE/CRA baseline",
        "source": {
            "framework": "EU",
            "instrument": "CRA",
            "identifier": "CELEX:32024R2847",
            "language": "en",
            "url": "https://example.invalid/cra",
        },
        "references": [{"nr": 1, "locator": "VII.1(a)", "law_text": "its intended purpose"}],
    }


def _exist_claim(claim_id: str, requirement_id: str, path: str) -> dict:
    return build_claim(
        claim_id=claim_id,
        requirement={"id": requirement_id, "namespace": "RISE/Example", "pack_id": "example"},
        source="documents",
        args={"path": path},
        checks=[{"check": "exist", "args": {"paths": [path]}}],
        description="The file is the reviewed evidence.",
    )


class CurbpackPathFieldsTest(unittest.TestCase):
    def test_four_directory_fields_resolve_independently(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            config = validate_curbpack_config(
                _config(
                    packs_dir="tree/packs",
                    claims_dir="kept/claims",
                    results_dir="runs/out",
                    reports_dir="signed/reports",
                )
            )
            self.assertEqual(packs_dir(repo, config), repo / "tree/packs")
            self.assertEqual(claims_dir(repo, config), repo / "kept/claims")
            self.assertEqual(results_dir(repo, config), repo / "runs/out")
            self.assertEqual(reports_dir(repo, config), repo / "signed/reports")

    def test_old_curbpack_key_is_rejected(self):
        document = _config()
        document["curbpack"] = "curbpack"
        with self.assertRaises(ModelError) as caught:
            validate_curbpack_config(document)
        self.assertEqual(
            str(caught.exception),
            "curbpack.json: field curbpack: expected one of " + str(ALLOWED_CURBPACK_KEYS),
        )

    def test_missing_required_keys_are_rejected(self):
        cases = {
            "packs_dir": "a relative directory",
            "claims_dir": "a relative directory",
            "results_dir": "a relative directory",
            "reports_dir": "a relative directory",
            "namespace_base": "non-empty string",
            "search_hints": "object",
            "packs": "non-empty list of strings",
        }
        for field, expected in cases.items():
            with self.subTest(field=field):
                document = _config()
                del document[field]
                with self.assertRaises(ModelError) as caught:
                    validate_curbpack_config(document)
                self.assertEqual(
                    str(caught.exception),
                    f"curbpack.json: field {field}: expected {expected}",
                )

    def test_both_selection_lists_are_rejected(self):
        document = _config(requirements=["CRA-PURPOSE"], exclude_requirements=["OTHER-REQ"])
        with self.assertRaises(ModelError) as caught:
            validate_curbpack_config(document)
        self.assertEqual(
            str(caught.exception),
            "curbpack.json: field requirements: expected absent when exclude_requirements is set",
        )

    def test_absolute_or_parent_directory_fields_are_rejected(self):
        for field, value in (
            ("packs_dir", "/tmp/packs"),
            ("claims_dir", "claims/../outside"),
        ):
            with self.subTest(field=field, value=value):
                document = _config(**{field: value})
                with self.assertRaises(ModelError) as caught:
                    validate_curbpack_config(document)
                self.assertEqual(
                    str(caught.exception),
                    f"curbpack.json: field {field}: expected a relative directory",
                )

    def test_run_repository_loads_versioned_pack_and_claims_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            pack_dir = repo / "tree" / "packs" / "cra-baseline" / "0.1.0"
            save_pack(pack_dir, draft_pack())
            save_requirement(pack_dir, _requirement("CRA-PURPOSE"))
            save_requirement(pack_dir, _requirement("OTHER-REQ"))
            (repo / "README.md").write_text("hello\n", encoding="utf-8")
            claims = repo / "kept" / "claims"
            write_claim(claims, _exist_claim("claim-readme", "CRA-PURPOSE", "README.md"))
            write_claim(claims, _exist_claim("claim-other", "OTHER-REQ", "README.md"))
            (repo / "runs" / "out").mkdir(parents=True)
            sentinel = repo / "runs" / "out" / "untouched.json"
            sentinel.write_text("{}\n", encoding="utf-8")
            write_json(
                repo / "curbpack.json",
                _config(
                    packs_dir="tree/packs",
                    claims_dir="kept/claims",
                    results_dir="runs/out",
                    reports_dir="signed/reports",
                    exclude_requirements=["OTHER-REQ"],
                ),
            )
            # Old layout must not be consulted.
            old_pack = repo / "curbpack" / "packs" / "cra-baseline"
            save_pack(old_pack, {"id": "cra-baseline", "name": "old", "version": "9.9.9", "namespace": "RISE/old"})
            write_claim(
                repo / "curbpack" / "claims",
                _exist_claim("claim-old-root", "CRA-PURPOSE", "README.md"),
            )

            result, code = run_repository(repo)

            self.assertEqual(code, 0)
            self.assertEqual(result["packs"][0]["id"], "cra-baseline")
            self.assertEqual(result["packs"][0]["version"], "0.1.0")
            self.assertEqual([row["id"] for row in result["claims"]], ["claim-readme"])
            self.assertEqual(result["claims"][0]["status"], "pass")
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "{}\n")
            self.assertFalse((repo / "curbpack" / "run-result.json").exists())
            self.assertEqual(
                json.loads((repo / "curbpack.json").read_text(encoding="utf-8"))["claims_dir"],
                "kept/claims",
            )

    def test_invalid_config_stops_before_a_run_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            write_json(repo / "curbpack.json", {"packs": ["cra-baseline"], "curbpack": "curbpack"})
            results = repo / "runs" / "out" / "run-result.json"
            results.parent.mkdir(parents=True)
            results.write_text("{}\n", encoding="utf-8")
            with self.assertRaises(ModelError) as caught:
                run_and_write(repo, None, results)
            self.assertEqual(
                str(caught.exception),
                "curbpack.json: field curbpack: expected one of " + str(ALLOWED_CURBPACK_KEYS),
            )
            self.assertEqual(results.read_text(encoding="utf-8"), "{}\n")

    def test_write_curbpack_keeps_path_fields_and_drops_curbpack(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            original = _config(
                packs_dir="tree/packs",
                claims_dir="kept/claims",
                results_dir="runs/out",
                reports_dir="signed/reports",
                exclude_requirements=["OTHER-REQ"],
            )
            (repo / "curbpack.json").write_text(json.dumps(original) + "\n", encoding="utf-8")
            from models.pydantic import base as document_base

            document_base._ASK = lambda dialog: {"upgrade": True, "stop_asking": False, "revert": False}
            try:
                _write_curbpack(repo, ["cra-baseline", "house-policy"])
            finally:
                document_base._ASK = None
            written = json.loads((repo / "curbpack.json").read_text(encoding="utf-8"))
            self.assertEqual(written["packs"], ["cra-baseline", "house-policy"])
            self.assertEqual(written["packs_dir"], "tree/packs")
            self.assertEqual(written["claims_dir"], "kept/claims")
            self.assertEqual(written["results_dir"], "runs/out")
            self.assertEqual(written["reports_dir"], "signed/reports")
            self.assertEqual(written["exclude_requirements"], ["OTHER-REQ"])
            self.assertEqual(written["format_version"], 1)
            validate_curbpack_config(written)


class OpenRepoMemoryTest(unittest.TestCase):
    def test_open_repo_json_stores_only_a_known_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            repo_a = workspace / "alpha"
            repo_b = workspace / "beta"
            repo_a.mkdir()
            repo_b.mkdir()
            write_json(repo_a / "curbpack.json", _config(packs_dir="a-packs", claims_dir="a-claims"))
            write_json(repo_b / "curbpack.json", _config(packs_dir="b-packs", claims_dir="b-claims"))
            before_a = (repo_a / "curbpack.json").read_bytes()
            before_b = (repo_b / "curbpack.json").read_bytes()
            save_repos(
                workspace,
                add_repo(
                    workspace,
                    add_repo(workspace, load_repos(workspace), name="Alpha", path=str(repo_a)),
                    name="Beta",
                    path=str(repo_b),
                ),
            )

            self.assertIsNone(open_paths(workspace))
            self.assertIsNone(open_repo_id(workspace))
            with self.assertRaises(ModelError) as caught:
                set_open_repo(workspace, "")
            self.assertEqual(
                str(caught.exception),
                "open-repo.json: field id: expected an id already in product_repos.json",
            )
            self.assertFalse((workspace / "open-repo.json").exists())
            with self.assertRaises(ModelError) as caught:
                set_open_repo(workspace, "nope")
            self.assertEqual(
                str(caught.exception),
                "open-repo.json: field id: expected an id already in product_repos.json",
            )
            self.assertFalse((workspace / "open-repo.json").exists())
            set_open_repo(workspace, "alpha")
            set_open_repo(workspace, "beta")

            stored = read_json(workspace / "open-repo.json")
            self.assertEqual(stored, {"id": "beta"})
            self.assertEqual(open_repo_id(workspace), "beta")
            self.assertFalse((repo_a / "open-repo.json").exists())
            self.assertFalse((repo_b / "open-repo.json").exists())
            self.assertFalse((workspace / "selection.json").exists())
            self.assertFalse((repo_a / "selection.json").exists())
            self.assertEqual((repo_a / "curbpack.json").read_bytes(), before_a)
            self.assertEqual((repo_b / "curbpack.json").read_bytes(), before_b)

            resolved = open_paths(workspace)
            opened = repo_b.resolve()
            self.assertEqual(resolved["id"], "beta")
            self.assertEqual(resolved["path"], opened)
            self.assertEqual(resolved["packs_dir"], opened / "b-packs")
            self.assertEqual(resolved["claims_dir"], opened / "b-claims")
            self.assertEqual(resolved["results_dir"], opened / ".curbpack")
            self.assertEqual(resolved["reports_dir"], opened / "curbpack/reports")

            (workspace / "open-repo.json").write_text("{}\n", encoding="utf-8")
            self.assertIsNone(open_paths(workspace))
            write_json(workspace / "open-repo.json", {"id": ""})
            self.assertIsNone(open_paths(workspace))
            write_json(workspace / "open-repo.json", {"id": "nope"})
            self.assertIsNone(open_paths(workspace))
            write_json(workspace / "open-repo.json", {"id": "beta", "packs_dir": "sneak"})
            self.assertIsNone(open_paths(workspace))

            empty = workspace / "gamma"
            empty.mkdir()
            save_repos(
                workspace,
                add_repo(workspace, load_repos(workspace), name="Gamma", path=str(empty)),
            )
            set_open_repo(workspace, "gamma")
            self.assertEqual(open_repo_id(workspace), "gamma")
            bare = open_paths(workspace)
            self.assertEqual(bare["id"], "gamma")
            self.assertEqual(bare["path"], empty.resolve())
            self.assertIsNone(bare["packs_dir"])
            self.assertIsNone(bare["claims_dir"])
            self.assertIsNone(bare["results_dir"])
            self.assertIsNone(bare["reports_dir"])

    def test_saving_one_repo_path_field_leaves_the_other_file_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            repo_a = workspace / "alpha"
            repo_b = workspace / "beta"
            repo_a.mkdir()
            repo_b.mkdir()
            write_json(repo_a / "curbpack.json", _config(packs_dir="a-packs"))
            write_json(repo_b / "curbpack.json", _config(packs_dir="b-packs"))
            before_b = (repo_b / "curbpack.json").read_bytes()
            save_repos(
                workspace,
                add_repo(
                    workspace,
                    add_repo(workspace, load_repos(workspace), name="Alpha", path=str(repo_a)),
                    name="Beta",
                    path=str(repo_b),
                ),
            )
            set_open_repo(workspace, "alpha")
            from models.pydantic import base as document_base

            document_base._ASK = lambda dialog: {"upgrade": True, "stop_asking": False, "revert": False}
            try:
                save_directory_fields(repo_a, packs_dir="other/packs")
            finally:
                document_base._ASK = None
            self.assertEqual(read_json(repo_a / "curbpack.json")["packs_dir"], "other/packs")
            self.assertEqual((repo_b / "curbpack.json").read_bytes(), before_b)
            after_ok = (repo_a / "curbpack.json").read_bytes()
            with self.assertRaises(ModelError):
                save_directory_fields(repo_a, packs_dir="/tmp/packs")
            with self.assertRaises(ModelError):
                save_directory_fields(repo_a, claims_dir="claims/../out")
            self.assertEqual((repo_a / "curbpack.json").read_bytes(), after_ok)


def _register(workspace: Path, name: str, repo: Path) -> str:
    repo.mkdir(parents=True, exist_ok=True)
    save_repos(workspace, add_repo(workspace, load_repos(workspace), name=name, path=str(repo)))
    return name.strip().lower().replace(" ", "-")


def _pack_json(pack_id: str, name: str, **source) -> dict:
    pack = {"id": pack_id, "name": name, "version": draft_pack()["version"]}
    if source:
        pack["source"] = source
    return pack


def _get(url: str) -> str:
    with urllib.request.urlopen(url) as response:
        return response.read().decode("utf-8")


def _post(url: str, fields: dict) -> str:
    data = urllib.parse.urlencode(fields).encode("utf-8")
    request = urllib.request.Request(url, data=data, method="POST")
    with urllib.request.urlopen(request) as response:
        return response.read().decode("utf-8")


class DoorUiTest(unittest.TestCase):
    def test_start_empty_then_save_lists_bundled_adapters(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            product = workspace / "product"
            product.mkdir()
            _register(workspace, "Product", product)
            set_open_repo(workspace, "product")
            httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Workspace(workspace)))
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            base = f"http://127.0.0.1:{httpd.server_address[1]}"
            try:
                empty = _get(base + "/requirements")
                self.assertNotIn("cra-xml", empty)
                self.assertFalse((product / "curbpack.json").exists())
                fields = created_curbpack()
                saved = _post(
                    base + "/requirements/curbpack",
                    {
                        "repo": "product",
                        "action": "save",
                        "packs": "",
                        "packs_dir": fields["packs_dir"],
                        "claims_dir": fields["claims_dir"],
                        "results_dir": fields["results_dir"],
                        "reports_dir": fields["reports_dir"],
                        "namespace_base": fields["namespace_base"],
                        "search_hints": json.dumps(fields["search_hints"]),
                    },
                )
                self.assertIn("cra-xml", saved)
                self.assertIn('id="add-open"', saved)
            finally:
                httpd.shutdown()
                httpd.server_close()

    def test_product_views_are_empty_until_a_repository_is_open(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            product = workspace / "product"
            product.mkdir()
            write_json(product / "curbpack.json", created_curbpack(packs=["hidden-pack"]))
            write_json(
                product / "curbpack" / "packs" / "hidden-pack" / "0.1.0" / "pack.json",
                _pack_json("hidden-pack", "Hidden Pack"),
            )
            write_json(
                product / ".curbpack" / "run-result.json",
                {"claims": [{"id": "hidden-claim", "status": "pass"}]},
            )
            write_json(
                workspace / "registered_sources.json",
                {
                    "documents": [
                        {
                            "id": "catalog-only",
                            "name": "Catalog Only",
                            "official_name": "Not a door pack",
                            "url": "https://example.test/catalog",
                            "adapter_id": "cra-xml",
                        }
                    ],
                    "sources": [],
                },
            )
            httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Workspace(workspace)))
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            base = f"http://127.0.0.1:{httpd.server_address[1]}"
            try:
                sources = _get(base + "/requirements")
                self.assertIn("Registered projects", sources)
                self.assertNotIn("Hidden Pack", sources)
                self.assertNotIn("Catalog Only", sources)
                self.assertNotIn('id="add-open"', sources)
                editor = _get(base + "/requirements?document=hidden-pack")
                self.assertIn("Registered projects", editor)
                self.assertNotIn("Hidden Pack", editor)
                discover = _get(base + "/discover")
                self.assertIn("Registered projects", discover)
                self.assertNotIn("Catalog Only", discover)
                self.assertNotIn("Hidden Pack", discover)
                check = _get(base + "/check")
                self.assertIn("Registered projects", check)
                self.assertNotIn("hidden-claim", check)
                self.assertNotIn("Hidden Pack", check)
                review = _get(base + "/review")
                self.assertIn("Registered projects", review)
                self.assertNotIn("hidden-claim", review)
                studio = _get(base + "/studio")
                self.assertIn("Registered projects", studio)
                self.assertNotIn("hidden-claim", studio)
            finally:
                httpd.shutdown()
                httpd.server_close()

    def test_curbpack_dialog_save_and_cancel_and_versioned_add(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            repo_a = workspace / "alpha"
            repo_b = workspace / "beta"
            _register(workspace, "Alpha", repo_a)
            _register(workspace, "Beta", repo_b)
            write_json(repo_b / "curbpack.json", created_curbpack(packs_dir="b-packs"))
            before_b = (repo_b / "curbpack.json").read_bytes()
            httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Workspace(workspace)))
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            base = f"http://127.0.0.1:{httpd.server_address[1]}"
            try:
                empty = _get(base + "/requirements?repo=alpha")
                self.assertIn("curbpack.json", empty)
                self.assertIn('id="curbpack-dialog"', empty)
                self.assertIn('name="packs_dir"', empty)
                self.assertIn('name="claims_dir"', empty)
                self.assertIn('name="results_dir"', empty)
                self.assertIn('name="reports_dir"', empty)
                self.assertNotIn('name="unsigned_requirements"', empty)
                self.assertIn('name="search_hints"', empty)
                self.assertIn("Save", empty)
                self.assertIn("Cancel", empty)
                self.assertIn('<div class="head">', empty)
                self.assertIn('<div class="body">', empty)
                self.assertNotIn('id="add-open"', empty)
                self.assertFalse((repo_a / "curbpack.json").exists())
                fields = created_curbpack()
                saved = _post(
                    base + "/requirements/curbpack",
                    {
                        "repo": "alpha",
                        "action": "save",
                        "packs": "",
                        "packs_dir": fields["packs_dir"],
                        "claims_dir": fields["claims_dir"],
                        "results_dir": fields["results_dir"],
                        "reports_dir": fields["reports_dir"],
                        "namespace_base": fields["namespace_base"],
                        "search_hints": json.dumps(fields["search_hints"]),
                    },
                )
                written = read_json(repo_a / "curbpack.json")
                validate_curbpack_config(written)
                self.assertEqual(written["packs"], [])
                self.assertEqual(written["packs_dir"], "curbpack/packs")
                self.assertEqual(written["claims_dir"], "curbpack/claims")
                self.assertEqual(written["results_dir"], ".curbpack")
                self.assertEqual(written["reports_dir"], "curbpack/reports")
                self.assertNotIn("unsigned_requirements", written)
                self.assertIn("No Claims", saved)
                self.assertIn("No packs yet", saved)
                self.assertNotIn("Current Pack Dir", saved)
                self.assertIn('id="config-all-open"', saved)
                self.assertNotIn("Show Configuration", saved)
                compact, _, dialog = saved.partition('<dialog id="config-all"')
                self.assertNotIn("Current Configuration", compact)
                self.assertNotIn("Claims directory", compact)
                self.assertIn("Current Configuration", dialog)
                self.assertIn("Claims directory", dialog)
                self.assertNotIn("Baselines", saved)
                self.assertIn('class="config-panel"', saved)
                saved_dialog = config_all_markup(saved)
                for directory_name in ("packs_dir", "claims_dir", "results_dir", "reports_dir"):
                    field = directory_input(saved_dialog, directory_name)
                    self.assertTrue(field, f"Current Project dialog has no {directory_name} input")
                    self.assertNotRegex(field, r"(?:^|\s)readonly(?:\s|=|>|/)")
                self.assertTrue(button_has_hidden(save_button(saved_dialog)))
                self.assertNotIn("Edit configuration", saved)
                self.assertNotIn(">Change</a>", saved)
                self.assertIn('id="curbpack-dialog"', saved)
                listed_missing = _post(
                    base + "/requirements/curbpack",
                    {
                        "repo": "alpha",
                        "action": "save",
                        "packs": "present-pack,ghost-pack",
                        "packs_dir": "tree/packs",
                        "claims_dir": "kept/claims",
                        "results_dir": fields["results_dir"],
                        "reports_dir": fields["reports_dir"],
                        "namespace_base": fields["namespace_base"],
                        "search_hints": json.dumps(fields["search_hints"]),
                    },
                )
                self.assertEqual((repo_b / "curbpack.json").read_bytes(), before_b)
                self.assertEqual(
                    read_json(repo_a / "curbpack.json")["packs"],
                    ["present-pack", "ghost-pack"],
                )
                self.assertIn("ghost-pack", listed_missing)
                self.assertIn("present-pack", listed_missing)
                self.assertIn("missing", listed_missing)
                self.assertNotIn("Manual Content", listed_missing)
                self.assertNotIn(">Edit Pack Source</button>", listed_missing)
                self.assertNotIn(">Edit Sections</button>", listed_missing)
                with self.assertRaises(urllib.error.HTTPError) as rejected:
                    _post(
                        base + "/requirements/documents",
                        {
                            "repo": "alpha",
                            "adapter_id": "cra-xml",
                            "name": "Bad Adapter",
                            "official_name": "House",
                            "url": "https://example.test/present",
                        },
                    )
                self.assertEqual(rejected.exception.code, 400)
                self.assertIn("matches this URL", rejected.exception.read().decode("utf-8"))
                added = _post(
                    base + "/requirements/documents",
                    {
                        "repo": "alpha",
                        "name": "Present Pack",
                        "official_name": "House",
                        "url": "https://example.test/present",
                    },
                )
                pack_file = repo_a / "tree" / "packs" / "present-pack" / draft_pack()["version"] / "pack.json"
                self.assertTrue(pack_file.is_file())
                pack = read_json(pack_file)
                self.assertEqual(pack["id"], "present-pack")
                self.assertEqual(pack["version"], draft_pack()["version"])
                self.assertNotEqual(pack["id"], draft_pack()["id"])
                self.assertEqual(read_json(repo_a / "curbpack.json")["packs"], ["present-pack", "ghost-pack"])
                self.assertIn("Present Pack", added)
                self.assertIn("House", added)
                self.assertIn('data-document="present-pack"', added)
                self.assertIn("ghost-pack", added)
                edit = _get(base + "/requirements?curbpack=edit")
                self.assertIn('value="tree/packs"', edit)
                self.assertIn('value="kept/claims"', edit)
                before_edit = (repo_a / "curbpack.json").read_bytes()
                _get(base + "/requirements?curbpack=edit")
                self.assertEqual((repo_a / "curbpack.json").read_bytes(), before_edit)
                self.assertEqual((repo_b / "curbpack.json").read_bytes(), before_b)
            finally:
                httpd.shutdown()
                httpd.server_close()


class CheckIoTest(unittest.TestCase):
    def test_check_runs_the_open_repository_and_keeps_dated_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            product = workspace / "product"
            repo = workspace / "widget"
            product.mkdir()
            write_json(product / "curbpack.json", created_curbpack(packs=["hidden-pack"]))
            write_json(
                product / "curbpack" / "packs" / "hidden-pack" / draft_pack()["version"] / "pack.json",
                _pack_json("hidden-pack", "Hidden Pack"),
            )
            _register(workspace, "Widget", repo)
            pack_dir = repo / "tree" / "packs" / "cra-baseline" / draft_pack()["version"]
            save_pack(pack_dir, draft_pack())
            save_requirement(pack_dir, _requirement("CRA-PURPOSE"))
            save_requirement(pack_dir, _requirement("OTHER-REQ"))
            (repo / "README.md").write_text("hello from widget\n", encoding="utf-8")
            write_claim(
                repo / "kept" / "claims",
                _exist_claim("claim-readme", "CRA-PURPOSE", "README.md"),
            )
            write_claim(
                repo / "kept" / "claims",
                _exist_claim("claim-other", "OTHER-REQ", "README.md"),
            )
            write_json(
                repo / "curbpack.json",
                created_curbpack(
                    packs=["cra-baseline"],
                    packs_dir="tree/packs",
                    claims_dir="kept/claims",
                    results_dir="runs/out",
                    reports_dir="signed/reports",
                    exclude_requirements=["OTHER-REQ"],
                ),
            )
            httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Workspace(workspace)))
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            base = f"http://127.0.0.1:{httpd.server_address[1]}"
            try:
                empty = _get(base + "/check")
                self.assertIn("Registered projects", empty)
                self.assertNotIn("hidden-pack", empty)
                self.assertNotIn("Read it and tick the packs it names?", empty)
                _post(base + "/project", {"repo_id": "widget", "action": "select"})
                self.assertEqual(open_repo_id(workspace), "widget")
                page = _get(base + "/")
                self.assertIn("Pack-Editor", page)
                sources = _get(base + "/requirements")
                self.assertIn("widget", sources.lower())
                project = _get(base + "/project")
                self.assertIn(str((repo / "curbpack.json").resolve()), project)
                self.assertIn("tree/packs", project)
                self.assertIn("kept/claims", project)
                self.assertIn("runs/out", project)
                self.assertIn("signed/reports", project)
                check_page = _get(base + "/check")
                self.assertIn("Checks performed", check_page)
                self.assertIn("Sign locks them", check_page)
                self.assertIn("CRA baseline", check_page)
                self.assertIn(">Claims</th>", check_page)
                self.assertNotIn("Read it", check_page)
                self.assertNotIn("Start empty", check_page)
                self.assertNotIn("hidden-pack", check_page)
                self.assertIn('name="packs_dir"', project)
                self.assertIn('name="packs_dir"', config_all_markup(check_page))
                self.assertEqual(check_page.count('name="packs_dir"'), 1)
                saved_paths = _post(
                    base + "/project",
                    {
                        "repo_id": "widget",
                        "action": "save",
                        "packs_dir": "tree/packs",
                        "claims_dir": "kept/claims",
                        "results_dir": "runs/out",
                        "reports_dir": "kept/reports",
                        "upgrade": "1",
                    },
                )
                self.assertEqual(read_json(repo / "curbpack.json")["reports_dir"], "kept/reports")
                self.assertEqual(read_json(repo / "curbpack.json")["packs"], ["cra-baseline"])
                self.assertIn("kept/reports", saved_paths)
                ran = _post(base + "/check", {"repo_id": "widget", "action": "check"})
                results = sorted((repo / "runs" / "out").glob("run-result_*/run-result.json"))
                self.assertEqual(len(results), 1)
                self.assertRegex(results[0].parent.name, r"^run-result_\d{8}T\d{6}Z$")
                self.assertIn(urllib.parse.quote(str(results[0].resolve()), safe=""), ran)
                first = results[0].read_bytes()
                result = json.loads(first.decode("utf-8"))
                self.assertEqual([row["id"] for row in result["claims"]], ["claim-readme"])
                self.assertNotIn("claim-other", json.dumps(result))
                ran_again = _post(base + "/check", {"repo_id": "widget", "action": "check"})
                results = sorted((repo / "runs" / "out").glob("run-result_*/run-result.json"))
                self.assertEqual(len(results), 2)
                self.assertEqual(results[0].read_bytes(), first)
                self.assertIn(urllib.parse.quote(str(results[1].resolve()), safe=""), ran_again)
                outsider = workspace / "run-result_20990101T000000Z.json"
                write_json(
                    outsider,
                    {
                        "tool": "curbcheck",
                        "tool_version": "0.0.1a",
                        "packs": [{"id": "sneak-pack", "version": "0.1.0", "digest": "aaa"}],
                        "claims": [
                            {
                                "id": "sneak-claim",
                                "digest": "bbb",
                                "status": "pass",
                                "checks": [
                                    {
                                        "index": 0,
                                        "check": "exist",
                                        "args": {"paths": ["README.md"]},
                                        "status": "pass",
                                    }
                                ],
                            }
                        ],
                    },
                )
                sneak = _get(base + "/check?result=" + urllib.parse.quote(str(outsider)))
                self.assertNotIn("sneak-claim", sneak)
                self.assertNotIn(str(outsider.resolve()), sneak)
                include = created_curbpack(
                    packs=["cra-baseline"],
                    packs_dir="tree/packs",
                    claims_dir="kept/claims",
                    results_dir="runs/out",
                    reports_dir="kept/reports",
                    requirements=["CRA-PURPOSE"],
                )
                write_json(repo / "curbpack.json", include)
                included = _post(base + "/check", {"repo_id": "widget", "action": "check"})
                self.assertIn("Checks performed", included)
                self.assertNotIn("exclude_requirements", included)
                newest = sorted((repo / "runs" / "out").glob("run-result_*/run-result.json"))[-1]
                listed = [row["id"] for row in read_json(newest)["claims"]]
                self.assertEqual(listed, ["claim-readme"])
                self.assertNotIn("claim-other", listed)
            finally:
                httpd.shutdown()
                httpd.server_close()


class DiscoverIoTest(unittest.TestCase):
    def test_discover_reads_and_saves_through_curbpack_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            product = workspace / "product"
            repo = workspace / "widget"
            product.mkdir()
            write_json(product / "curbpack.json", created_curbpack(packs=["hidden-pack"]))
            write_claim(
                product / "claims",
                _exist_claim("sneak-product", "SNEAK-REQ", "docs/risk-a.md"),
            )
            _register(workspace, "Widget", repo)
            pack = draft_pack()
            pack["id"] = "cra-xml-baseline"
            stamp = "2026-10-14T080000Z"
            copy = create_extraction_copy(workspace, pack["id"], pack, at=stamp)
            save_requirement(copy, _discover_requirement("REQ-A", "VII.3", "*risk-a*"), published=False)
            save_requirement(copy, _discover_requirement("REQ-COPY", "VII.9", "*copy-only*"), published=False)
            mark_selected(workspace, pack["id"], stamp)
            pack_dir = repo / "tree" / "packs" / pack["id"] / pack["version"]
            save_pack(pack_dir, pack)
            save_requirement(pack_dir, _discover_requirement("REQ-A", "VII.3", "*risk-a*"), published=False)
            (repo / "docs").mkdir()
            (repo / "docs" / "risk-a.md").write_text("# Risk A\nrisk assessment\n", encoding="utf-8")
            write_claim(
                repo / "claims",
                _exist_claim("sneak-repo", "SNEAK-REQ", "docs/risk-a.md"),
            )
            write_claim(
                repo / "kept" / "claims",
                _exist_claim("claim-kept", "REQ-A", "docs/risk-a.md"),
            )
            write_json(
                repo / "curbpack.json",
                created_curbpack(
                    packs=["cra-xml-baseline"],
                    packs_dir="tree/packs",
                    claims_dir="kept/claims",
                    results_dir="runs/out",
                    reports_dir="signed/reports",
                ),
            )
            workspace_obj = Workspace(workspace)
            workspace_obj.discover_complete = lambda _prompt, _settings: (
                '{"score": 0.9, "rank": "High", "why": "Names the risk.", "excerpt": "risk assessment"}'
            )
            httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(workspace_obj))
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            base = f"http://127.0.0.1:{httpd.server_address[1]}"
            query = "repo=widget&source=cra-xml-vii&timestamp=2026-10-14T080000Z"
            try:
                page = _get(base + "/discover?repo=widget")
                self.assertEqual(open_repo_id(workspace), "widget")
                self.assertIn('value="tree/packs"', page)
                self.assertIn('value="kept/claims"', page)
                self.assertNotIn("hidden-pack", page)
                self.assertNotIn("sneak-product", page)
                self.assertRegex(page, r'class="req-link"[^>]*>1</a>')
                self.assertRegex(page, r'class="claims-link"[^>]*>1</a>')
                overview = _get(base + "/discover/claims?" + query)
                self.assertIn("REQ-A", overview)
                self.assertNotIn("REQ-COPY", overview)
                self.assertNotIn("sneak-repo", overview)
                started = _post(
                    base + "/discover/run",
                    {
                        "repo_id": "widget",
                        "source_id": "cra-xml-vii",
                        "timestamp": "2026-10-14T080000Z",
                        "assess_limit": "5",
                    },
                )
                found = re.search(r'data-poll="/discover/jobs/([^"]+)"', started)
                self.assertIsNotNone(found)
                job = json.loads(_get(base + "/discover/jobs/" + found.group(1)))
                for _ in range(100):
                    if job.get("status") != "running":
                        break
                    job = json.loads(_get(base + "/discover/jobs/" + found.group(1)))
                    if job.get("status") == "running":
                        time.sleep(0.05)
                self.assertEqual(job["status"], "done")
                _post(
                    base + "/discover/feedback/checks",
                    {
                        "repo_id": "widget",
                        "source_id": "cra-xml-vii",
                        "timestamp": "2026-10-14T080000Z",
                        "requirement_id": "REQ-A",
                        "path": "docs/risk-a.md",
                        "check": "exist",
                        "overlap_confirm": "1",
                    },
                )
                saved = sorted((repo / "kept" / "claims").glob("*.json"))
                self.assertTrue(any(read_json(path)["id"] != "claim-kept" for path in saved))
                self.assertEqual(list((repo / "claims").glob("*.json")), [repo / "claims" / "sneak-repo.json"])
                self.assertFalse((product / "curbpack" / "claims").exists())
                with self.assertRaises(urllib.error.HTTPError):
                    _post(
                        base + "/claims",
                        {
                            "repo_id": "widget",
                            "id": "claim-copy",
                            "requirement_id": "REQ-COPY",
                            "source": "documents",
                            "description": "Working-copy only.",
                            "args": json.dumps({"path": "docs/risk-a.md"}),
                            "checks": json.dumps(
                                [{"check": "exist", "args": {"paths": ["docs/risk-a.md"]}}]
                            ),
                        },
                    )
                self.assertFalse((repo / "kept" / "claims" / "claim-copy.json").exists())
                shutil.rmtree(pack_dir)
                with self.assertRaises(urllib.error.HTTPError):
                    _get(base + "/discover/claims?" + query)
                (repo / "curbpack.json").unlink()
                with self.assertRaises(urllib.error.HTTPError):
                    _post(
                        base + "/discover/run",
                        {
                            "repo_id": "widget",
                            "source_id": "cra-xml-vii",
                            "timestamp": "2026-10-14T080000Z",
                        },
                    )
                with self.assertRaises(urllib.error.HTTPError):
                    _post(
                        base + "/discover/feedback/checks",
                        {
                            "repo_id": "widget",
                            "source_id": "cra-xml-vii",
                            "timestamp": "2026-10-14T080000Z",
                            "requirement_id": "REQ-A",
                            "path": "docs/risk-a.md",
                            "check": "exist",
                        },
                    )
                self.assertEqual(list((repo / "claims").glob("*.json")), [repo / "claims" / "sneak-repo.json"])
            finally:
                httpd.shutdown()
                httpd.server_close()


class ReviewIoTest(unittest.TestCase):
    def test_review_compiles_the_open_repository_run_into_dated_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            product = workspace / "product"
            repo = workspace / "widget"
            product.mkdir()
            write_json(product / "curbpack.json", created_curbpack(packs=["hidden-pack"]))
            write_json(
                product / ".curbpack" / "run-result.json",
                {
                    "tool": "curbcheck",
                    "tool_version": "0.0.1a",
                    "packs": [{"id": "hidden-pack", "version": "0.1.0", "digest": "aaa"}],
                    "claims": [
                        {
                            "id": "sneak-claim",
                            "digest": "bbb",
                            "status": "pass",
                            "checks": [
                                {
                                    "index": 0,
                                    "check": "exist",
                                    "args": {"paths": ["README.md"]},
                                    "status": "pass",
                                }
                            ],
                        }
                    ],
                },
            )
            write_claim(product / "claims", _exist_claim("sneak-claim", "CRA-PURPOSE", "README.md"))
            _register(workspace, "Widget", repo)
            pack_dir = repo / "tree" / "packs" / "cra-baseline" / draft_pack()["version"]
            save_pack(pack_dir, draft_pack())
            save_requirement(pack_dir, _requirement("CRA-PURPOSE"))
            (repo / "README.md").write_text("hello from widget\n", encoding="utf-8")
            write_claim(
                repo / "kept" / "claims",
                build_claim(
                    claim_id="claim-readme",
                    requirement=load_requirement(
                        pack_dir / "CRA-PURPOSE.json"
                    ),
                    source="documents",
                    args={"path": "README.md"},
                    checks=[{"check": "exist", "args": {"paths": ["README.md"]}}],
                    description="The file is the reviewed evidence.",
                ),
            )
            write_json(
                repo / "curbpack.json",
                created_curbpack(
                    packs=["cra-baseline"],
                    packs_dir="tree/packs",
                    claims_dir="kept/claims",
                    results_dir="runs/out",
                    reports_dir="signed/reports",
                ),
            )
            httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Workspace(workspace)))
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            base = f"http://127.0.0.1:{httpd.server_address[1]}"
            try:
                empty = _get(base + "/review")
                self.assertIn("Registered projects", empty)
                self.assertNotIn("sneak-claim", empty)
                page = _get(base + "/review?repo=widget")
                self.assertEqual(open_repo_id(workspace), "widget")
                self.assertIn("Current Configuration", page)
                self.assertIn('value="tree/packs"', page)
                self.assertIn('value="kept/claims"', page)
                self.assertIn('value="runs/out"', page)
                self.assertIn('value="signed/reports"', page)
                self.assertNotIn("sneak-claim", page)
                _post(base + "/check", {"repo_id": "widget", "action": "check"})
                run = next((repo / "runs" / "out").glob("run-result_*/run-result.json"))
                previewed = _get(base + "/review?repo=widget")
                self.assertNotIn("claim-readme", previewed)
                self.assertFalse(any((repo / "signed" / "reports").glob("review-report_*.json")))
                opened = _get(
                    base + "/review?repo=widget&result=" + urllib.parse.quote(str(run.resolve()), safe="")
                )
                self.assertIn("claim-readme", opened)
                self.assertIn("not saved", opened)
                self.assertNotIn("sneak-claim", opened)
                compiled = _post(
                    base + "/review/compile",
                    {"repo_id": "widget", "result": str(run.resolve()), "name": "Ada Reviewer"},
                )
                report_path = next(
                    path
                    for path in run.parent.glob("review-report_*.json")
                    if not path.name.endswith(".items.json")
                )
                self.assertFalse(any((repo / "signed" / "reports").glob("review-report_*.json")))
                self.assertIn("<h1>Check</h1>", compiled)
                self.assertNotIn('id="review-save"', compiled)
                first = report_path.read_bytes()
                report = json.loads(first.decode("utf-8"))
                self.assertEqual([row["id"] for row in report["claims"]], ["claim-readme"])
                self.assertNotIn("sneak-claim", json.dumps(report))
                self.assertFalse((product / "docs" / "reports").exists())
                self.assertFalse((product / ".curbpack" / "review-report.json").exists())
                outsider = workspace / "review-report_20990101T000000Z.json"
                outsider.write_bytes(first)
                sneak = _get(base + "/review?report=" + urllib.parse.quote(str(outsider.resolve())))
                self.assertIn(str(outsider.resolve()), sneak)
                self.assertIn("review report", sneak)
                self.assertNotIn("claim-readme", sneak)
                compiled_again = _post(
                    base + "/review/compile",
                    {"repo_id": "widget", "result": str(run.resolve())},
                )
                self.assertFalse(any((repo / "signed" / "reports").glob("review-report_*.json")))
                self.assertEqual(report_path.read_bytes(), first)
                self.assertIn("The signed decisions are read-only.", compiled_again)
                self.assertNotIn('id="review-save"', compiled_again)
                self.assertNotIn('id="sign-open"', compiled_again)
                self.assertNotIn('id="review-leave-save"', compiled_again)
                self.assertNotIn("Save did not write a review.", compiled_again)
                self.assertEqual(
                    len(
                        [
                            path
                            for path in run.parent.glob("review-report_*.json")
                            if not path.name.endswith(".items.json")
                        ]
                    ),
                    1,
                )
            finally:
                httpd.shutdown()
                httpd.server_close()


def _user_fields(**overrides) -> dict:
    fields = {
        "repo_id": "widget",
        "action": "save_user",
        "bind_host": "127.0.0.1",
        "bind_port": "8770",
        "model_endpoint": "http://127.0.0.1:11434",
        "model_api_key": "",
        "model_name": "qwen3-coder:30b",
        "model_temperature": "0.2",
        "prompt_interpret": "",
        "prompt_discovery_hints": "",
        "path_temp_dir": ".curbpack/tmp",
        "path_extract_work_dir": ".curbpack/extract",
        "path_keys_file": "",
    }
    fields.update(overrides)
    return fields


class StudioConfigTest(unittest.TestCase):
    def test_studio_page_creates_and_edits_curbpack_studio_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            repo = workspace / "widget"
            product = workspace / "product"
            product.mkdir()
            write_json(product / "curbpack.json", created_curbpack())
            _register(workspace, "Widget", repo)
            write_json(repo / "curbpack.json", created_curbpack())
            ws = Workspace(workspace)
            ws.studio_home = workspace / "home"
            httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(ws))
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            base = f"http://127.0.0.1:{httpd.server_address[1]}"
            studio_file = repo / "curbpack-studio.json"
            user_file = ws.studio_home / ".curbpack" / "curbpack-studio.json"
            try:
                empty = _get(base + "/studio")
                self.assertIn("Registered projects", empty)
                self.assertFalse(studio_file.exists())
                page = _get(base + "/studio?repo=widget")
                self.assertEqual(open_repo_id(workspace), "widget")
                self.assertIn("curbpack-studio.json", page)
                self.assertIn("Effective", page)
                self.assertIn("built-in", page)
                self.assertIn("Packs directory", page)
                self.assertIn("Claims directory", page)
                self.assertIn("Save user settings", page)
                self.assertIn("Save project overrides", page)
                self.assertIn("Cancel", page)
                self.assertIn('name="bind_host"', page)
                self.assertIn("127.0.0.1", page)
                self.assertIn("8770", page)
                self.assertIn("qwen3-coder:30b", page)
                self.assertIn(".curbpack/tmp", page)
                self.assertIn(".curbpack/extract", page)
                self.assertIn("The API key is not sent.", page)
                self.assertIn('name="researcher_mode"', page)
                self.assertFalse(studio_file.exists())
                self.assertFalse(user_file.exists())
                cancelled_create = _post(base + "/studio", {"repo_id": "widget", "action": "cancel"})
                self.assertIn("curbpack-studio.json", cancelled_create)
                self.assertFalse(studio_file.exists())
                self.assertFalse(user_file.exists())
                try:
                    _post(base + "/studio", _user_fields(path_temp_dir="/tmp/studio-out"))
                    self.fail("absolute studio paths must be rejected")
                except urllib.error.HTTPError as exc:
                    self.assertEqual(exc.code, 400)
                self.assertFalse(studio_file.exists())
                self.assertFalse(user_file.exists())
                saved = _post(base + "/studio", _user_fields(model_api_key="$CURBPACK_MODEL_API_KEY"))
                self.assertFalse(studio_file.exists())
                self.assertTrue(user_file.is_file())
                written = read_json(user_file)
                self.assertEqual(written["bind"], {"host": "127.0.0.1", "port": 8770})
                self.assertEqual(written["model"]["name"], "qwen3-coder:30b")
                self.assertEqual(written["model"]["api_key"], "$CURBPACK_MODEL_API_KEY")
                self.assertIsNone(written["prompts"]["interpret"])
                self.assertEqual(written["paths"]["temp_dir"], ".curbpack/tmp")
                self.assertIsNone(written["paths"]["keys_file"])
                self.assertIn("$CURBPACK_MODEL_API_KEY", saved)
                self.assertNotIn("secret-from-env", saved)
                self.assertIn("user", saved)
                (ws.studio_home / ".curbpack" / ".env").write_text(
                    "CURBPACK_MODEL_API_KEY=secret-from-env\n", encoding="utf-8"
                )
                with_key = _get(base + "/studio?repo=widget")
                self.assertIn("$CURBPACK_MODEL_API_KEY", with_key)
                self.assertNotIn("secret-from-env", with_key)
                self.assertIn("The API key is sent with the user endpoint.", with_key)
                before = user_file.read_bytes()
                cancelled = _post(base + "/studio", {"repo_id": "widget", "action": "cancel"})
                self.assertEqual(user_file.read_bytes(), before)
                self.assertIn("qwen3-coder:30b", cancelled)
                updated = _post(
                    base + "/studio",
                    {
                        "repo_id": "widget",
                        "action": "save_project",
                        "use_model_name": "true",
                        "project_model_name": "project-model",
                        "researcher_mode": "true",
                    },
                )
                self.assertEqual(user_file.read_bytes(), before)
                project = read_json(studio_file)
                self.assertEqual(project["model"], {"name": "project-model"})
                self.assertNotIn("bind", project)
                self.assertNotIn("api_key", project.get("model", {}))
                self.assertIs(project["researcher_mode"], True)
                self.assertIn("project", updated)
                self.assertIn("project-model", updated)
            finally:
                httpd.shutdown()
                httpd.server_close()
            self.assertFalse((product / "curbpack-studio.json").exists())

    def test_researcher_mode_is_an_optional_boolean(self):
        from discovery.studio import created_studio_config, validate_studio_config

        document = created_studio_config()
        self.assertIs(document["researcher_mode"], False)
        del document["researcher_mode"]
        self.assertIs(validate_studio_config(document)["researcher_mode"], False)
        document["researcher_mode"] = True
        self.assertIs(validate_studio_config(document)["researcher_mode"], True)
        document["researcher_mode"] = "true"
        with self.assertRaises(ModelError) as caught:
            validate_studio_config(document)
        self.assertIn("researcher_mode", str(caught.exception))
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            write_json(repo / "curbpack-studio.json", {"researcher_mode": True})
            from discovery.studio import effective_studio, researcher_mode, save_user_studio

            home = repo / "home"
            self.assertIs(researcher_mode(repo, home), True)
            self.assertIs(researcher_mode(repo / "missing", home), False)
            save_user_studio({**created_studio_config(), "researcher_mode": True}, home)
            self.assertEqual(effective_studio(repo / "missing", home)["researcher_mode"],
                             {"value": True, "source": "user"})
            self.assertIs(researcher_mode(repo / "missing", home), True)
            write_json(repo / "curbpack-studio.json", {"researcher_mode": False})
            self.assertIs(researcher_mode(repo, home), False)

    def test_a_product_file_names_fields_that_belong_in_the_user_file(self):
        from discovery.studio import created_studio_config, load_project_studio, user_studio_file

        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            repo = Path(tmp) / "repo"
            repo.mkdir()
            document = created_studio_config()
            document["model"]["api_key"] = "$CURBPACK_MODEL_API_KEY"
            write_json(repo / "curbpack-studio.json", document)
            before = (repo / "curbpack-studio.json").read_bytes()
            with self.assertRaises(ModelError) as caught:
                load_project_studio(repo)
            text = str(caught.exception)
            for name in ("bind", "model.api_key", "paths.temp_dir", "paths.keys_file", "user file"):
                self.assertIn(name, text)
            self.assertEqual((repo / "curbpack-studio.json").read_bytes(), before)
            self.assertFalse(user_studio_file(home).exists())

    def test_api_key_follows_only_the_user_endpoint(self):
        from discovery.studio import (
            created_studio_config,
            effective_studio,
            save_project_studio,
            save_user_studio,
            user_studio_dir,
        )

        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            repo = Path(tmp) / "repo"
            repo.mkdir()
            bare = effective_studio(repo, home)
            self.assertEqual(bare["model"]["endpoint"]["source"], "built-in")
            self.assertEqual(bare["api_key_for_call"], "")
            document = created_studio_config()
            document["model"]["api_key"] = "$CURBPACK_MODEL_API_KEY"
            save_user_studio(document, home)
            (user_studio_dir(home) / ".env").write_text(
                "CURBPACK_MODEL_API_KEY=secret-from-env\n", encoding="utf-8"
            )
            user = effective_studio(repo, home)
            self.assertEqual(user["model"]["endpoint"]["source"], "user")
            self.assertEqual(user["api_key_for_call"], "secret-from-env")
            save_project_studio(
                repo,
                {"model": {"endpoint": "http://127.0.0.1:11434"}, "researcher_mode": False},
            )
            project = effective_studio(repo, home)
            self.assertEqual(project["model"]["endpoint"]["source"], "project")
            self.assertEqual(project["api_key_for_call"], "")
            self.assertEqual(project["model"]["api_key"]["value"], "secret-from-env")

    def test_project_save_leaves_the_user_file_and_the_other_repo(self):
        from discovery.studio import created_studio_config, save_project_studio, save_user_studio, user_studio_file

        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            repo_a = Path(tmp) / "a"
            repo_b = Path(tmp) / "b"
            repo_a.mkdir()
            repo_b.mkdir()
            save_user_studio(created_studio_config(), home)
            before = user_studio_file(home).read_bytes()
            write_json(repo_b / "curbpack-studio.json", {"model": {"name": "kept"}})
            before_b = (repo_b / "curbpack-studio.json").read_bytes()
            save_project_studio(repo_a, {"model": {"name": "other-model"}, "researcher_mode": False})
            self.assertEqual(user_studio_file(home).read_bytes(), before)
            self.assertEqual((repo_b / "curbpack-studio.json").read_bytes(), before_b)
            self.assertEqual(read_json(repo_a / "curbpack-studio.json")["model"]["name"], "other-model")

    def test_literal_api_key_is_not_written(self):
        from discovery.studio import created_studio_config, save_user_studio, user_studio_file

        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            document = created_studio_config()
            document["model"]["api_key"] = "sk-live"
            with self.assertRaises(ModelError) as caught:
                save_user_studio(document, home)
            self.assertIn("model.api_key", str(caught.exception))
            self.assertFalse(user_studio_file(home).exists())

    def test_omitted_cli_bind_uses_the_user_file(self):
        from app.server import argument_parser
        from discovery.studio import created_studio_config, listen_bind, save_user_studio

        args = argument_parser().parse_args([])
        self.assertIsNone(args.host)
        self.assertIsNone(args.port)
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            document = created_studio_config()
            document["bind"]["port"] = 18771
            save_user_studio(document, home)
            self.assertEqual(listen_bind(None, None, home=home), ("127.0.0.1", 18771))
            self.assertEqual(listen_bind(None, 8770, home=home), ("127.0.0.1", 8770))

    def test_extract_work_dir_comes_from_the_project_file(self):
        from discovery.studio import created_studio_config, save_project_studio, save_user_studio
        from studio.pack.section_extract import extract_work_root

        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            repo = Path(tmp) / "repo"
            repo.mkdir()
            user = created_studio_config()
            user["paths"]["extract_work_dir"] = "user-extract"
            save_user_studio(user, home)
            self.assertEqual(extract_work_root(repo, home), (repo / "user-extract").resolve())
            save_project_studio(repo, {"paths": {"extract_work_dir": "scratch/extract"}})
            self.assertEqual(extract_work_root(repo, home), (repo / "scratch/extract").resolve())
            self.assertFalse((repo / ".env").exists())
            with self.assertRaises(ModelError):
                save_project_studio(repo, {"paths": {"extract_work_dir": "../outside"}})

    def test_prompts_and_extract_temperature_follow_the_effective_value(self):
        from requirements.extract.adapter import ADAPTERS
        from requirements.extract.produce import proposals_from_producers
        from discovery.studio import (
            created_studio_config,
            effective_studio,
            prompt_file,
            save_project_studio,
            save_user_studio,
        )

        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            repo = Path(tmp) / "repo"
            repo.mkdir()
            save_user_studio(created_studio_config(), home)
            save_project_studio(
                repo,
                {
                    "model": {"temperature": 0.4},
                    "prompts": {"interpret": None},
                    "researcher_mode": False,
                },
            )
            chosen = effective_studio(repo, home)
            self.assertEqual(chosen["model"]["temperature"], {"value": 0.4, "source": "project"})
            self.assertIsNone(chosen["prompts"]["interpret"]["value"])
            self.assertIsNone(prompt_file(repo, chosen["prompts"]["interpret"]["value"]))
            seen = {}

            def complete(prompt, settings):
                seen["prompt"] = prompt
                seen["temperature"] = settings["temperature"]
                seen["api_key"] = settings.get("api_key", "")
                raise ModelError("produce", "stop", "captured")

            with self.assertRaises(ModelError):
                proposals_from_producers(
                    [{"locus": "1", "law_text": "text"}],
                    adapter_dir=ADAPTERS / "cra",
                    complete=complete,
                    temperature=chosen["model"]["temperature"]["value"],
                    api_key=chosen["api_key_for_call"],
                    interpret_guidance=prompt_file(repo, chosen["prompts"]["interpret"]["value"]),
                )
            adapter = (ADAPTERS / "cra" / "prompts" / "interpret.txt").read_text(encoding="utf-8")
            self.assertIn(adapter[:40], seen["prompt"])
            self.assertEqual(seen["temperature"], 0.4)
            self.assertEqual(seen["api_key"], "")
            (repo / "local-prompt.txt").write_text("UNIQUE-PROMPT\n", encoding="utf-8")
            save_project_studio(
                repo,
                {
                    "model": {"temperature": 0.4},
                    "prompts": {"interpret": "local-prompt.txt"},
                    "researcher_mode": False,
                },
            )
            chosen = effective_studio(repo, home)
            guidance = prompt_file(repo, chosen["prompts"]["interpret"]["value"])
            self.assertEqual(guidance, (repo / "local-prompt.txt").resolve())
            seen.clear()
            with self.assertRaises(ModelError):
                proposals_from_producers(
                    [{"locus": "1", "law_text": "text"}],
                    adapter_dir=ADAPTERS / "cra",
                    complete=complete,
                    temperature=chosen["model"]["temperature"]["value"],
                    interpret_guidance=guidance,
                )
            self.assertIn("UNIQUE-PROMPT", seen["prompt"])
            self.assertEqual(seen["temperature"], 0.4)

    def test_assess_keeps_temperature_zero(self):
        from studio.claim.impl.assess import assess_candidates

        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "a.md").write_text("hello\n", encoding="utf-8")
            seen = {}

            def complete(_prompt, settings):
                seen.update(settings)
                return '{"score": 0.2, "rank": "Low", "why": "because", "excerpt": ""}'

            requirement = {"id": "R", "references": [{"law_text": "State the risk."}]}
            assess_candidates(
                repo,
                requirement,
                [{"path": "a.md"}],
                complete=complete,
                model="custom",
                endpoint="http://project.example",
                api_key="",
            )
            self.assertEqual(seen["temperature"], 0)
            self.assertNotIn("api_key", seen)
            assess_candidates(
                repo,
                requirement,
                [{"path": "a.md"}],
                complete=complete,
                model="custom",
                endpoint="http://127.0.0.1:11434",
                api_key="secret-from-env",
            )
            self.assertEqual(seen["temperature"], 0)
            self.assertEqual(seen["api_key"], "secret-from-env")

    def test_default_complete_sends_the_key_only_when_present(self):
        from unittest.mock import patch

        from studio.pack.impl.extract.call import _default_complete

        class _Response:
            def read(self):
                return b'{"message": {"content": "ok"}}'

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

        captured = {}

        def fake_urlopen(request, timeout=0):
            captured["header"] = request.get_header("Authorization")
            return _Response()

        with patch("studio.pack.impl.extract.call.urllib.request.urlopen", fake_urlopen):
            _default_complete("prompt", {"model": "m", "temperature": 0.2, "endpoint": "http://127.0.0.1:9"})
            self.assertIsNone(captured["header"])
            _default_complete(
                "prompt",
                {
                    "model": "m",
                    "temperature": 0.2,
                    "endpoint": "http://127.0.0.1:9",
                    "api_key": "secret-from-env",
                },
            )
            self.assertEqual(captured["header"], "Bearer secret-from-env")


def _discover_requirement(requirement_id: str, locator: str, hint: str) -> dict:
    return {
        "id": requirement_id,
        "pack_id": "cra-xml-baseline",
        "namespace": "RISE/CRA baseline",
        "source": {
            "framework": "EU",
            "instrument": "CRA",
            "identifier": "CELEX:32024R2847",
            "language": "en",
            "url": "https://example.invalid/cra",
        },
        "references": [{"nr": 1, "locator": locator, "law_text": f"law passage for {requirement_id}"}],
        "discovery_hints": {
            "concepts": ["risk"],
            "path_hints": [hint],
            "sources": [{"source": "documents"}],
            "expected_evidence": ["process description"],
        },
    }


if __name__ == "__main__":
    unittest.main()
