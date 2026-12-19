"""REL-02: the update dialog offers [UPDATE] and [Skip]."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from app.server import serve
from checks.defaults import created_curbpack
from common.jsonio import read_json, write_json
from discovery.studio import user_studio_file

_ROOT = Path(__file__).resolve().parents[1]
_USER = {
    "bind": {"host": "127.0.0.1", "port": 8770},
    "model": {
        "endpoint": "http://127.0.0.1:11434",
        "api_key": "",
        "name": "qwen3-coder:30b",
        "temperature": 0.2,
    },
    "prompts": {"interpret": None, "discovery_hints": None},
    "paths": {
        "temp_dir": ".curbpack/tmp",
        "extract_work_dir": ".curbpack/extract",
        "keys_file": None,
    },
    "researcher_mode": False,
}

_TAG = "installed-T"
_PUBLISHED = "2026-12-18T12:00:00Z"
_NEWER_TAG = "newer-U"
_NEWER_PUBLISHED = "2026-12-19T12:00:00Z"
_ORDINARY_TAG = "ordinary-V"
_ORDINARY_PUBLISHED = "2026-12-19T18:00:00Z"
_OLDER_ORDINARY_TAG = "ordinary-S"
_OLDER_ORDINARY_PUBLISHED = "2026-12-17T12:00:00Z"
_LOOK = "Look for new releases when Studio starts"
_PRE = "Include pre-releases"
_STOP = (
    "Studio will stop looking for new releases. To look again later, open "
    "~/.curbpack/curbpack-studio.json and set check_for_updates to true."
)


class _ReleaseFixture(BaseHTTPRequestHandler):
    releases: list[dict] = []
    latest: dict | None = None
    requests: list[str] = []
    answered = threading.Event()
    refuse = False

    def log_message(self, format, *args):
        return

    def do_GET(self):
        type(self).requests.append(self.path)
        if type(self).refuse:
            self.send_response(503)
            self.end_headers()
            type(self).answered.set()
            return
        if self.path == "/repos/RI-SE/curbpack/releases":
            body = json.dumps(type(self).releases).encode("utf-8")
        elif self.path == "/repos/RI-SE/curbpack/releases/latest":
            body = json.dumps(type(self).latest or {}).encode("utf-8")
        else:
            self.send_response(404)
            self.end_headers()
            type(self).answered.set()
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        type(self).answered.set()


class _DialogParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.seen_dialog = False
        self.in_dialog = 0
        self.dialog_text: list[str] = []
        self.forms: list[dict] = []
        self._form: dict | None = None
        self._label_for: str | None = None
        self._label_text: list[str] | None = None
        self._pending_check: dict | None = None
        self._button: dict | None = None
        self.labels: list[str] = []
        self.buttons: list[str] = []
        self.checks_by_label: dict[str, dict] = {}

    def handle_starttag(self, tag, attrs):
        names = dict(attrs)
        if tag == "dialog":
            self.seen_dialog = True
            self.in_dialog += 1
        if not self.in_dialog:
            return
        if tag == "form":
            self._form = {
                "action": names.get("action", ""),
                "fields": {},
                "checks": {},
                "buttons": [],
            }
        if tag == "input" and self._form is not None:
            name = names.get("name")
            if not name:
                return
            kind = names.get("type", "text")
            if kind == "checkbox":
                item = {
                    "name": name,
                    "checked": "checked" in names,
                    "id": names.get("id", ""),
                    "value": names.get("value", "on"),
                }
                self._form["checks"][name] = item
                self._pending_check = item
            elif kind in {"hidden", "submit"}:
                self._form["fields"][name] = names.get("value", "")
                if kind == "submit":
                    label = names.get("value", "")
                    self._form["buttons"].append({"name": name, "value": label, "text": label})
                    self.buttons.append(label)
        if tag == "label":
            self._label_for = names.get("for")
            self._label_text = []
        if tag == "button":
            self._button = {
                "name": names.get("name", ""),
                "value": names.get("value", ""),
                "text": "",
            }

    def handle_endtag(self, tag):
        if tag == "label" and self._label_text is not None:
            text = "".join(self._label_text).strip()
            if text:
                self.labels.append(text)
            item = None
            if self._pending_check is not None:
                item = self._pending_check
            elif self._label_for and self._form is not None:
                for check in self._form["checks"].values():
                    if check["id"] == self._label_for:
                        item = check
                        break
            if item is not None and text:
                self.checks_by_label[text] = item
            self._label_for = None
            self._label_text = None
            self._pending_check = None
        if tag == "button" and self._button is not None:
            text = self._button["text"].strip()
            self._button["text"] = text
            if text:
                self.buttons.append(text)
            if self._form is not None:
                self._form["buttons"].append(self._button)
            self._button = None
        if tag == "form" and self._form is not None:
            self.forms.append(self._form)
            self._form = None
        if tag == "dialog" and self.in_dialog:
            self.in_dialog -= 1

    def handle_data(self, data):
        if self.in_dialog:
            self.dialog_text.append(data)
        if self._label_text is not None:
            self._label_text.append(data)
        if self._button is not None:
            self._button["text"] += data


class Rel02UpdateDialogTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name) / "home"
        self.home.mkdir()
        self.workspace = Path(self.tmp.name) / "workspace"
        self.workspace.mkdir()
        self.product = self.workspace / "product"
        self.product.mkdir()
        write_json(self.product / "curbpack.json", created_curbpack())
        pack = self.product / "curbpack" / "packs" / "house-policy" / "1"
        pack.mkdir(parents=True)
        (pack / "pack.json").write_text('{"id":"house-policy","version":"1"}\n', encoding="utf-8")
        # GET /project already writes these files on a fresh workspace. R1 and R5
        # still snapshot the whole workspace after they exist.
        write_json(
            self.workspace / "product_repos.json",
            {
                "repos": [
                    {
                        "id": "product",
                        "name": "product",
                        "path": str(self.product.resolve()),
                        "last_status": "idle",
                    }
                ]
            },
        )
        write_json(self.workspace / "registered_sources.json", {"documents": [], "sources": []})
        self.install_dir = Path(self.tmp.name) / "bin"
        self.install_dir.mkdir()
        self.executable = self.install_dir / "curbpack-studio"
        self.executable.write_text("", encoding="utf-8")
        self._home = patch.dict(os.environ, {"HOME": str(self.home)})
        self._home.start()
        self.addCleanup(self._home.stop)
        _ReleaseFixture.releases = []
        _ReleaseFixture.latest = None
        _ReleaseFixture.requests = []
        _ReleaseFixture.answered = threading.Event()
        _ReleaseFixture.refuse = False
        self.fixture = ThreadingHTTPServer(("127.0.0.1", 0), _ReleaseFixture)
        self.fixture_thread = threading.Thread(target=self.fixture.serve_forever, daemon=True)
        self.fixture_thread.start()
        self.addCleanup(self.fixture.shutdown)
        self.addCleanup(self.fixture.server_close)
        self.api_base = f"http://127.0.0.1:{self.fixture.server_address[1]}"
        self.fetched: list[str] = []
        real_urlopen = urllib.request.urlopen

        def record(request, *args, **kwargs):
            url = request.full_url if hasattr(request, "full_url") else str(request)
            self.fetched.append(url)
            return real_urlopen(request, *args, **kwargs)

        self._urlopen = patch("urllib.request.urlopen", side_effect=record)
        self._urlopen.start()
        self.addCleanup(self._urlopen.stop)

    def _write_user(self, **overrides) -> Path:
        document = json.loads(json.dumps(_USER))
        document.update(overrides)
        path = user_studio_file(self.home)
        write_json(path, document)
        return path

    def _installation(self, **overrides) -> dict:
        block = {
            "tag": _TAG,
            "published_at": _PUBLISHED,
            "directory": str(self.install_dir),
            "programs": ["curbpack-studio", "curbcheck"],
        }
        block.update(overrides)
        return block

    def _release(self, tag: str, published_at: str, body: str = "notes", prerelease: bool = False) -> dict:
        return {
            "tag_name": tag,
            "published_at": published_at,
            "body": body,
            "prerelease": prerelease,
            "draft": False,
        }

    def _packaged(self, executable: Path | None = None):
        path = self.executable if executable is None else executable
        return patch("common.paths.running_program", return_value=(True, path.resolve()))

    def _api(self):
        return patch("common.releases.API_BASE", self.api_base)

    def _printed_url(self, printed: list[str]) -> str:
        for _ in range(100):
            for line in printed:
                if "Curbpack Studio at http://" in line:
                    return line.split("Curbpack Studio at ", 1)[1].strip()
            time.sleep(0.01)
        self.fail("Studio did not print the local URL")

    def _start_studio(self) -> str:
        printed: list[str] = []

        def capture(text="", **_kwargs):
            printed.append(str(text))

        patcher = patch("builtins.print", side_effect=capture)
        patcher.start()
        self.addCleanup(patcher.stop)
        thread = threading.Thread(
            target=serve, args=(self.workspace, "127.0.0.1", 0), daemon=True
        )
        thread.start()
        return self._printed_url(printed)

    def _start_studio_process(self) -> str:
        script = (
            "import os, sys\n"
            "from pathlib import Path\n"
            "from unittest.mock import patch\n"
            f"sys.path.insert(0, {str(_ROOT)!r})\n"
            "from app.server import serve\n"
            f"exe = Path({str(self.executable.resolve())!r})\n"
            "with patch('common.paths.running_program', return_value=(True, exe)), "
            f"patch('common.releases.API_BASE', {self.api_base!r}):\n"
            f"    serve(Path({str(self.workspace)!r}), '127.0.0.1', 0)\n"
        )
        env = os.environ.copy()
        env["HOME"] = str(self.home)
        proc = subprocess.Popen(
            [sys.executable, "-c", script],
            cwd=str(_ROOT),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        self.addCleanup(proc.kill)
        printed: list[str] = []
        deadline = time.time() + 5
        while time.time() < deadline:
            line = proc.stdout.readline() if proc.stdout is not None else ""
            if line:
                printed.append(line)
                if "Curbpack Studio at http://" in line:
                    return line.split("Curbpack Studio at ", 1)[1].strip()
            elif proc.poll() is not None:
                break
        self.fail("later Studio process did not print the local URL")

    def _get_project(self, url: str) -> str:
        with urllib.request.urlopen(url.rstrip("/") + "/project") as response:
            return response.read().decode("utf-8")

    def _started_page(self, *, expect_request: bool = True) -> tuple[str, str]:
        url = self._start_studio()
        page = self._get_project(url)
        if expect_request:
            self.assertTrue(_ReleaseFixture.answered.wait(2))
            page = self._get_project(url)
        return url, page

    def _parse(self, page: str) -> _DialogParser:
        parser = _DialogParser()
        parser.feed(page)
        return parser

    def _require_dialog(self, page: str) -> _DialogParser:
        parsed = self._parse(page)
        self.assertTrue(parsed.seen_dialog, "the page has no update dialog")
        return parsed

    def _dialog_blob(self, page: str) -> str:
        parsed = self._require_dialog(page)
        return " ".join(parsed.dialog_text + parsed.labels + parsed.buttons)

    def _post_dialog(
        self,
        url: str,
        page: str,
        button: str | None = None,
        *,
        look: bool | None = None,
        pre: bool | None = None,
        wait_for_check: bool = False,
    ) -> str:
        parsed = self._require_dialog(page)
        self.assertTrue(parsed.forms, "the dialog has no form")
        form = parsed.forms[0]
        fields = dict(form["fields"])
        wanted = {_LOOK: look, _PRE: pre}
        self.assertIn(_LOOK, parsed.checks_by_label)
        self.assertIn(_PRE, parsed.checks_by_label)
        for label, item in parsed.checks_by_label.items():
            checked = item["checked"] if wanted.get(label) is None else wanted[label]
            if checked:
                fields[item["name"]] = item["value"]
        if button:
            match = None
            for item in form["buttons"]:
                text = (item.get("text") or item.get("value") or "").strip()
                if text == button:
                    match = item
                    break
            self.assertIsNotNone(match, f"the dialog has no {button} control")
            self.assertTrue(match["name"], f"{button} has no form name")
            fields[match["name"]] = match["value"] or match["text"]
        body = urllib.parse.urlencode(fields).encode("utf-8")
        action = form["action"] or "/project"
        target = urllib.parse.urljoin(url.rstrip("/") + "/", action.lstrip("/"))
        request = urllib.request.Request(target, data=body, method="POST")
        with urllib.request.urlopen(request) as response:
            response.read()
        if wait_for_check:
            self.assertTrue(_ReleaseFixture.answered.wait(2))
        return self._get_project(url)

    def _workspace_snapshot(self) -> dict[str, str]:
        files = {}
        for path in sorted(self.workspace.rglob("*")):
            if path.is_file():
                files[str(path.relative_to(self.workspace))] = path.read_text(encoding="utf-8")
        return files

    def _assert_no_asset_download(self) -> None:
        joined = " ".join(self.fetched + _ReleaseFixture.requests)
        self.assertNotIn("SHA256SUMS", joined)
        self.assertNotIn("/releases/download/", joined)

    def _installed_newer(
        self,
        body: str = "Fix A & B <script> and >",
        *,
        include_prerelease: bool = True,
        ordinary_tag: str = _ORDINARY_TAG,
        ordinary_published: str = _ORDINARY_PUBLISHED,
        ordinary_body: str = "ordinary notes",
        prerelease_tag: str = _NEWER_TAG,
        prerelease_published: str = _NEWER_PUBLISHED,
    ) -> Path:
        path = self._write_user(
            format_version=1,
            installation=self._installation(),
            releases={
                "check_for_updates": True,
                "include_prerelease": include_prerelease,
            },
        )
        _ReleaseFixture.releases = [
            self._release(prerelease_tag, prerelease_published, body, prerelease=True)
        ]
        _ReleaseFixture.latest = self._release(ordinary_tag, ordinary_published, ordinary_body)
        return path

    def test_rel02_r1_newer_release_shows_the_update_dialog(self):
        """REL-02 R1: a newer release shows the dialog, notes, checkboxes, [UPDATE] and [Skip]."""
        before = self._workspace_snapshot()
        self._installed_newer()
        with self._packaged(), self._api():
            _url, page = self._started_page()
        parsed = self._require_dialog(page)
        text = " ".join(parsed.dialog_text)
        blob = self._dialog_blob(page)
        self.assertIn("an update is available", text.lower())
        self.assertIn("Fix A & B <script> and >", text)
        self.assertIn("Fix A &amp; B &lt;script&gt; and &gt;", page)
        self.assertNotIn("<script>", page)
        self.assertIn(_LOOK, parsed.checks_by_label)
        self.assertIn(_PRE, parsed.checks_by_label)
        self.assertIn("[UPDATE]", blob)
        self.assertIn("[Skip]", blob)
        self.assertEqual(self._workspace_snapshot(), before)
        self._assert_no_asset_download()

    def test_rel02_r3_source_start_shows_no_update(self):
        """REL-02 R3: a source start shows no [UPDATE], download, restart, or updater copy."""
        self._write_user(
            format_version=1,
            installation=self._installation(),
            releases={"check_for_updates": True, "include_prerelease": True},
        )
        _ReleaseFixture.releases = [self._release(_NEWER_TAG, _NEWER_PUBLISHED)]
        with self._api():
            _url, page = self._started_page(expect_request=False)
        self.assertNotIn("[UPDATE]", page)
        self.assertEqual(_ReleaseFixture.requests, [])
        self._assert_no_asset_download()
        self.assertIn("source checkout", self._get_project(_url).lower())

    def test_rel02_r3_path_mismatch_shows_no_update(self):
        """REL-02 R3: a packaged start whose directory does not match shows no [UPDATE]."""
        other = Path(self.tmp.name) / "other"
        other.mkdir()
        executable = other / "curbpack-studio"
        executable.write_text("", encoding="utf-8")
        self._write_user(
            format_version=1,
            installation=self._installation(),
            releases={"check_for_updates": True, "include_prerelease": True},
        )
        _ReleaseFixture.releases = [self._release(_NEWER_TAG, _NEWER_PUBLISHED)]
        with self._packaged(executable), self._api():
            _url, page = self._started_page(expect_request=False)
        self.assertNotIn("[UPDATE]", page)
        self.assertEqual(_ReleaseFixture.requests, [])
        self._assert_no_asset_download()
        self.assertIn("not an installed release", page.lower())
        self.assertIn("not an installed release", self._get_project(_url).lower())

    def test_rel02_r4_notes_do_not_fetch_sha256sums(self):
        """REL-02 R4: the notes are shown, and Studio does not fetch SHA256SUMS to decide."""
        self._installed_newer("published notes")
        with self._packaged(), self._api():
            _url, page = self._started_page()
        self.assertIn("published notes", self._dialog_blob(page))
        self._assert_no_asset_download()
        self.assertTrue(_ReleaseFixture.requests)
        self.assertTrue(
            all(path.startswith("/repos/RI-SE/curbpack/releases") for path in _ReleaseFixture.requests)
        )

    def test_rel02_r5_skip_hides_the_update_action_for_this_process(self):
        """REL-02 R5: [Skip] hides the update action and writes nothing."""
        user = self._installed_newer("keep these notes")
        before_user = user.read_text(encoding="utf-8")
        before_workspace = self._workspace_snapshot()
        with self._packaged(), self._api():
            url, page = self._started_page()
            self.assertIn("[Skip]", self._dialog_blob(page))
            before_requests = list(_ReleaseFixture.requests)
            after = self._post_dialog(url, page, "[Skip]")
        self.assertNotIn("[UPDATE]", after)
        self.assertIn(_TAG, after)
        self.assertIn("keep these notes", after)
        self.assertEqual(user.read_text(encoding="utf-8"), before_user)
        self.assertEqual(self._workspace_snapshot(), before_workspace)
        self.assertEqual(_ReleaseFixture.requests, before_requests)
        self._assert_no_asset_download()
        document = read_json(user)
        self.assertTrue(document["releases"]["check_for_updates"])
        self.assertTrue(document["releases"]["include_prerelease"])

    def test_rel02_r5_later_process_shows_the_dialog_again(self):
        """REL-02 R5: a later process shows the dialog again when a newer release is still offered."""
        self._installed_newer()
        with self._packaged(), self._api():
            url, page = self._started_page()
            skipped = self._post_dialog(url, page, "[Skip]")
        self.assertNotIn("[UPDATE]", skipped)
        _ReleaseFixture.answered = threading.Event()
        later_url = self._start_studio_process()
        self.assertTrue(_ReleaseFixture.answered.wait(2))
        later = self._get_project(later_url)
        blob = self._dialog_blob(later)
        self.assertIn("[UPDATE]", blob)
        self.assertIn("[Skip]", blob)
        self.assertIn("an update is available", blob.lower())

    def test_rel02_r6_uncheck_look_for_updates_keeps_the_dialog_choices(self):
        """REL-02 R6: unchecking look-for-updates writes false, shows the sentence, and keeps [UPDATE] and [Skip]."""
        user = self._installed_newer()
        with self._packaged(), self._api():
            url, page = self._started_page()
            after = self._post_dialog(url, page, look=False, pre=True)
        document = read_json(user)
        self.assertFalse(document["releases"]["check_for_updates"])
        blob = self._dialog_blob(after)
        self.assertIn(_STOP, blob)
        self.assertIn("[UPDATE]", blob)
        self.assertIn("[Skip]", blob)

    def test_rel02_r6_recheck_look_for_updates_writes_true(self):
        """REL-02 R6: checking look-for-updates again writes true and removes the sentence."""
        user = self._installed_newer()
        with self._packaged(), self._api():
            url, page = self._started_page()
            mid = self._post_dialog(url, page, look=False, pre=True)
            after = self._post_dialog(url, mid, look=True, pre=True)
        document = read_json(user)
        self.assertTrue(document["releases"]["check_for_updates"])
        blob = self._dialog_blob(after)
        self.assertNotIn(_STOP, blob)
        self.assertIn("[UPDATE]", blob)
        self.assertIn("[Skip]", blob)

    def test_rel02_r6_uncheck_prereleases_offers_the_ordinary_newer_release(self):
        """REL-02 R6: unchecking Include pre-releases writes false and shows a newer ordinary release."""
        user = self._installed_newer("prerelease notes")
        with self._packaged(), self._api():
            url, page = self._started_page()
            _ReleaseFixture.answered = threading.Event()
            after = self._post_dialog(url, page, look=True, pre=False, wait_for_check=True)
        document = read_json(user)
        self.assertFalse(document["releases"]["include_prerelease"])
        self.assertIn("/repos/RI-SE/curbpack/releases/latest", _ReleaseFixture.requests)
        blob = self._dialog_blob(after)
        self.assertIn(_ORDINARY_TAG, blob)
        self.assertIn("ordinary notes", blob)
        self.assertIn("[UPDATE]", blob)
        self.assertIn("[Skip]", blob)
        self.assertNotIn(_NEWER_TAG, blob)
        self.assertNotIn("prerelease notes", blob)

    def test_rel02_r6_uncheck_prereleases_with_no_newer_ordinary_offers_ok(self):
        """REL-02 R6: when no newer ordinary release exists, the dialog offers [OK] and not [UPDATE]."""
        user = self._installed_newer(
            ordinary_tag=_OLDER_ORDINARY_TAG,
            ordinary_published=_OLDER_ORDINARY_PUBLISHED,
            ordinary_body="older ordinary",
        )
        with self._packaged(), self._api():
            url, page = self._started_page()
            _ReleaseFixture.answered = threading.Event()
            after = self._post_dialog(url, page, look=True, pre=False, wait_for_check=True)
        document = read_json(user)
        self.assertFalse(document["releases"]["include_prerelease"])
        blob = self._dialog_blob(after)
        self.assertIn("[OK]", blob)
        self.assertNotIn("[UPDATE]", blob)
        self.assertNotIn("[Skip]", blob)

    def test_rel02_r6_failed_prerelease_recheck_does_not_keep_the_old_offer(self):
        """REL-02 R6: a failed prerelease recheck says the check did not complete and does not keep U."""
        user = self._installed_newer("prerelease notes")
        with self._packaged(), self._api():
            url, page = self._started_page()
            _ReleaseFixture.refuse = True
            _ReleaseFixture.answered = threading.Event()
            before = list(_ReleaseFixture.requests)
            after = self._post_dialog(url, page, look=True, pre=False, wait_for_check=True)
        document = read_json(user)
        self.assertFalse(document["releases"]["include_prerelease"])
        self.assertGreater(len(_ReleaseFixture.requests), len(before))
        self.assertIn("the release check did not complete", self._dialog_blob(after).lower())
        self.assertNotIn(_NEWER_TAG, after)
        self.assertNotIn("[UPDATE]", after)

    def test_rel02_r6_recheck_prereleases_offers_the_newer_prerelease(self):
        """REL-02 R6: checking Include pre-releases again writes true and can offer the newer prerelease."""
        user = self._installed_newer("prerelease notes")
        with self._packaged(), self._api():
            url, page = self._started_page()
            _ReleaseFixture.answered = threading.Event()
            mid = self._post_dialog(url, page, look=True, pre=False, wait_for_check=True)
            before = list(_ReleaseFixture.requests)
            _ReleaseFixture.answered = threading.Event()
            after = self._post_dialog(url, mid, look=True, pre=True, wait_for_check=True)
        document = read_json(user)
        self.assertTrue(document["releases"]["include_prerelease"])
        self.assertIn("/repos/RI-SE/curbpack/releases", _ReleaseFixture.requests[len(before) :])
        blob = self._dialog_blob(after)
        self.assertIn(_NEWER_TAG, blob)
        self.assertIn("prerelease notes", blob)
        self.assertIn("[UPDATE]", blob)
        self.assertIn("[Skip]", blob)

    def test_rel02_r6_recheck_prereleases_with_no_newer_offers_ok(self):
        """REL-02 R6: checking Include pre-releases offers [OK] when no newer allowed release exists."""
        user = self._installed_newer(
            include_prerelease=False,
            prerelease_tag=_OLDER_ORDINARY_TAG,
            prerelease_published=_OLDER_ORDINARY_PUBLISHED,
            body="older prerelease list",
            ordinary_tag=_NEWER_TAG,
            ordinary_published=_NEWER_PUBLISHED,
            ordinary_body="ordinary notes",
        )
        with self._packaged(), self._api():
            url, page = self._started_page()
            self.assertIn("[UPDATE]", self._dialog_blob(page))
            _ReleaseFixture.answered = threading.Event()
            before = list(_ReleaseFixture.requests)
            after = self._post_dialog(url, page, look=True, pre=True, wait_for_check=True)
        document = read_json(user)
        self.assertTrue(document["releases"]["include_prerelease"])
        self.assertIn("/repos/RI-SE/curbpack/releases", _ReleaseFixture.requests[len(before) :])
        blob = self._dialog_blob(after)
        self.assertIn("[OK]", blob)
        self.assertNotIn("[UPDATE]", blob)
        self.assertNotIn("[Skip]", blob)

    def test_rel02_r6_failed_prerelease_recheck_on_recheck_does_not_keep_an_offer(self):
        """REL-02 R6: a failed recheck after Include pre-releases is turned back on does not keep a disallowed release."""
        user = self._installed_newer(
            ordinary_tag=_OLDER_ORDINARY_TAG,
            ordinary_published=_OLDER_ORDINARY_PUBLISHED,
            ordinary_body="older ordinary",
        )
        with self._packaged(), self._api():
            url, page = self._started_page()
            _ReleaseFixture.answered = threading.Event()
            mid = self._post_dialog(url, page, look=True, pre=False, wait_for_check=True)
            before = list(_ReleaseFixture.requests)
            _ReleaseFixture.refuse = True
            _ReleaseFixture.answered = threading.Event()
            after = self._post_dialog(url, mid, look=True, pre=True, wait_for_check=True)
        document = read_json(user)
        self.assertTrue(document["releases"]["include_prerelease"])
        self.assertGreater(len(_ReleaseFixture.requests), len(before))
        self.assertIn("the release check did not complete", self._dialog_blob(after).lower())
        self.assertNotIn(_NEWER_TAG, after)
        self.assertNotIn("[UPDATE]", after)
