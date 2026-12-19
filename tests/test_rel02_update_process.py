"""REL-02: [UPDATE] starts a temporary Studio copy in updater mode."""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
import threading
import time
import unittest
import urllib.error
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
_FAILURE = (
    "Update failed\n"
    "\n"
    "Curbpack could not complete the update. Some program files may have been replaced.\n"
    "\n"
    "To restore a working installation, reinstall Curbpack using the installation instructions at https://github.com/RI-SE/curbpack.\n"
    "\n"
    "Your workspace and project files have not been modified."
)


class _ReleaseFixture(BaseHTTPRequestHandler):
    releases: list[dict] = []
    requests: list[str] = []

    def log_message(self, format, *args):
        return

    def do_GET(self):
        type(self).requests.append(self.path)
        if self.path == "/repos/RI-SE/curbpack/releases":
            body = json.dumps(type(self).releases).encode("utf-8")
        elif self.path == "/repos/RI-SE/curbpack/releases/latest":
            latest = type(self).releases[0] if type(self).releases else {}
            body = json.dumps(latest).encode("utf-8")
        else:
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class _DialogParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.seen_dialog = False
        self.in_dialog = 0
        self.forms: list[dict] = []
        self._form: dict | None = None
        self._button: dict | None = None

    def handle_starttag(self, tag, attrs):
        names = dict(attrs)
        if tag == "dialog":
            self.seen_dialog = True
            self.in_dialog += 1
        if not self.in_dialog:
            return
        if tag == "form":
            self._form = {"action": names.get("action", ""), "fields": {}, "checks": {}, "buttons": []}
        if tag == "input" and self._form is not None:
            name = names.get("name")
            if not name:
                return
            kind = names.get("type", "text")
            if kind == "checkbox":
                self._form["checks"][name] = names.get("value", "on")
            elif kind in {"hidden", "submit"}:
                self._form["fields"][name] = names.get("value", "")
                if kind == "submit":
                    self._form["buttons"].append(names.get("value", ""))
        if tag == "button":
            self._button = ""

    def handle_endtag(self, tag):
        if tag == "button" and self._button is not None and self._form is not None:
            self._form["buttons"].append(self._button.strip())
            self._button = None
        if tag == "form" and self._form is not None:
            self.forms.append(self._form)
            self._form = None
        if tag == "dialog" and self.in_dialog:
            self.in_dialog -= 1

    def handle_data(self, data):
        if self._button is not None:
            self._button += data


class _StartedCopy:
    pid = 0

    def wait(self, timeout=None):
        return 0

    def poll(self):
        return 0


class Rel02UpdateProcessTest(unittest.TestCase):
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
        self.executable.write_text("studio-bytes\n", encoding="utf-8")
        self.checker = self.install_dir / "curbcheck"
        self.checker.write_text("curbcheck-bytes\n", encoding="utf-8")
        self._home = patch.dict(os.environ, {"HOME": str(self.home)})
        self._home.start()
        self.addCleanup(self._home.stop)
        _ReleaseFixture.releases = [
            {
                "tag_name": _NEWER_TAG,
                "published_at": _NEWER_PUBLISHED,
                "body": "update notes",
                "prerelease": False,
                "draft": False,
            }
        ]
        _ReleaseFixture.requests = []
        self.fixture = ThreadingHTTPServer(("127.0.0.1", 0), _ReleaseFixture)
        self.fixture_thread = threading.Thread(target=self.fixture.serve_forever, daemon=True)
        self.fixture_thread.start()
        self.addCleanup(self.fixture.shutdown)
        self.addCleanup(self.fixture.server_close)
        self.api_base = f"http://127.0.0.1:{self.fixture.server_address[1]}"
        self.calls: list[tuple] = []
        self.fetched_script: Path | None = None
        self.copied: Path | None = None
        self.allow_studio_exit = threading.Event()
        self.addCleanup(self.allow_studio_exit.set)
        self.failures: list[str] = []
        self.restarted = False
        self.installer_outcome = "success"
        self.studio_url: str | None = None
        self.wait_pids: list[object] = []
        self.studio_answered_when_sys05_ran: bool | None = None
        self.studio_restarts: list[str] = []
        self.copy_thread: threading.Thread | None = None
        self.copy_actor_calls: list[str] = []
        self.tag_when_sys05_ran: str | None = None
        self.published_when_sys05_ran: str | None = None
        self.install_when_sys05_ran: dict[str, str] | None = None
        self.exe_existed_when_sys05_ran: bool | None = None
        self.sys05_version: str | None = None
        self.sys05_install_dir: str | None = None
        self.sys05_run_finished = False

    def _updater(self):
        try:
            from app import updater
        except ImportError:
            return None
        names = (
            "copy_running_studio",
            "fetch_sys05_installer",
            "start_updater_copy",
            "wait_for_studio_exit",
            "run_sys05_install",
            "show_update_failure",
            "restart_studio",
        )
        if not all(hasattr(updater, name) for name in names):
            return None
        return updater

    def _write_user(self) -> Path:
        document = json.loads(json.dumps(_USER))
        document.update(
            format_version=1,
            installation={
                "tag": _TAG,
                "published_at": _PUBLISHED,
                "directory": str(self.install_dir),
                "programs": ["curbpack-studio", "curbcheck"],
            },
            releases={"check_for_updates": True, "include_prerelease": True},
        )
        path = user_studio_file(self.home)
        write_json(path, document)
        return path

    def _packaged(self):
        return patch("common.paths.running_program", return_value=(True, self.executable.resolve()))

    def _api(self):
        return patch("common.releases.API_BASE", self.api_base)

    def _start_studio(self) -> str:
        printed: list[str] = []

        def capture(*args, **_kwargs):
            if args:
                printed.append(str(args[0]))

        patcher = patch("builtins.print", side_effect=capture)
        patcher.start()
        self.addCleanup(patcher.stop)
        thread = threading.Thread(
            target=serve, args=(self.workspace, "127.0.0.1", 0), daemon=True
        )
        thread.start()
        for _ in range(200):
            for line in printed:
                if "Curbpack Studio at http://" in line:
                    self.studio_url = line.split("Curbpack Studio at ", 1)[1].strip()
                    return self.studio_url
            time.sleep(0.01)
        self.fail("Studio did not print the local URL")

    def _get_project(self, url: str) -> str:
        with urllib.request.urlopen(url.rstrip("/") + "/project") as response:
            return response.read().decode("utf-8")

    def _started_page(self) -> tuple[str, str]:
        url = self._start_studio()
        page = self._get_project(url)
        self.assertIn("[UPDATE]", page)
        self.assertIsNone(self.copied, "the page starts an update before [UPDATE]")
        self.assertEqual(self.calls, [], "the page starts an update before [UPDATE]")
        return url, page

    def _post_update(self, url: str, page: str) -> None:
        parser = _DialogParser()
        parser.feed(page)
        self.assertTrue(parser.seen_dialog, "the page has no update dialog")
        self.assertTrue(parser.forms, "the dialog has no form")
        form = parser.forms[0]
        fields = dict(form["fields"])
        fields.update(form["checks"])
        self.assertIn("[UPDATE]", form["buttons"], "the dialog has no [UPDATE] control")
        fields["choice"] = "[UPDATE]"
        body = urllib.parse.urlencode(fields).encode("utf-8")
        action = form["action"] or "/project"
        target = urllib.parse.urljoin(url.rstrip("/") + "/", action.lstrip("/"))
        request = urllib.request.Request(target, data=body, method="POST")
        try:
            with urllib.request.urlopen(request) as response:
                response.read()
        except urllib.error.HTTPError:
            raise
        except (ConnectionError, urllib.error.URLError):
            return

    def _workspace_snapshot(self) -> dict[str, str]:
        files = {}
        for path in sorted(self.workspace.rglob("*")):
            if path.is_file():
                files[str(path.relative_to(self.workspace))] = path.read_text(encoding="utf-8")
        return files

    def _install_snapshot(self) -> dict[str, str]:
        files = {}
        for path in sorted(self.install_dir.rglob("*")):
            if path.is_file():
                files[str(path.relative_to(self.install_dir))] = path.read_text(encoding="utf-8")
        return files

    def _installer_script(self) -> str:
        record = (
            'printf "%s\\n" "$CURBPACK_VERSION" > "$HOME/sys05-version"\n'
            'printf "%s\\n" "$CURBPACK_INSTALL_DIR" > "$HOME/sys05-install-dir"\n'
        )
        if self.installer_outcome == "checksum":
            return (
                "#!/bin/sh\n"
                + record
                + 'printf "checksum-mismatch\\n" > "$CURBPACK_INSTALL_DIR/.checksum-failed"\n'
                + "exit 1\n"
            )
        if self.installer_outcome == "replace-then-fail":
            return (
                "#!/bin/sh\n"
                + record
                + 'printf "replaced\\n" > "$CURBPACK_INSTALL_DIR/curbpack-studio"\n'
                + "exit 1\n"
            )
        if self.installer_outcome == "fail":
            return "#!/bin/sh\n" + record + "exit 1\n"
        return (
            "#!/bin/sh\n"
            + record
            + 'printf "checksum-ok\\n" > "$CURBPACK_INSTALL_DIR/.checksum-verified"\n'
            + 'test -f "$CURBPACK_INSTALL_DIR/.checksum-verified" || exit 1\n'
            + 'printf "updated-studio\\n" > "$CURBPACK_INSTALL_DIR/curbpack-studio"\n'
            + 'printf "updated-curbcheck\\n" > "$CURBPACK_INSTALL_DIR/curbcheck"\n'
            + "python3 - <<'PY'\n"
            + "import json, os\n"
            + "from pathlib import Path\n"
            + "path = Path(os.environ['HOME']) / '.curbpack' / 'curbpack-studio.json'\n"
            + "document = json.loads(path.read_text(encoding='utf-8'))\n"
            + "document['installation']['tag'] = os.environ['CURBPACK_VERSION']\n"
            + f"document['installation']['published_at'] = '{_NEWER_PUBLISHED}'\n"
            + "path.write_text(json.dumps(document), encoding='utf-8')\n"
            + "PY\n"
        )

    def _install_seams(self, updater, *, wait=None):
        original_copy = updater.copy_running_studio
        original_start = updater.start_updater_copy
        original_run = updater.run_sys05_install
        original_restart = updater.restart_studio
        real_popen = subprocess.Popen
        real_run = subprocess.run

        def copy_running_studio():
            copied = original_copy()
            self.calls.append(("copy_running_studio",))
            self.copied = Path(copied)
            return copied

        def fetch_sys05_installer(tag, programs):
            self.calls.append(("fetch_sys05_installer", tag, tuple(programs)))
            name = (
                "install-studio.sh"
                if "curbpack-studio" in tuple(programs)
                else "install-curbcheck.sh"
            )
            script = Path(self.tmp.name) / name
            script.write_text(self._installer_script(), encoding="utf-8")
            script.chmod(0o755)
            self.fetched_script = script
            return script

        def start_updater_copy(tag, directory, programs):
            self.calls.append(("start_updater_copy", tag, str(directory), tuple(programs)))
            return original_start(tag, directory, programs)

        def from_copy() -> bool:
            return self.copy_thread is not None and threading.current_thread() is self.copy_thread

        def wait_for_studio_exit(pid):
            self.calls.append(("wait_for_studio_exit", pid))
            if from_copy():
                self.copy_actor_calls.append("wait_for_studio_exit")
            self.wait_pids.append(pid)
            if wait is not None:
                return wait(pid)
            self.allow_studio_exit.wait()

        def run_sys05_install(tag, directory, programs):
            self.calls.append(("run_sys05_install", tag, str(directory), tuple(programs)))
            if from_copy():
                self.copy_actor_calls.append("run_sys05_install")
            document = read_json(user_studio_file(self.home))
            self.tag_when_sys05_ran = document["installation"]["tag"]
            self.published_when_sys05_ran = document["installation"]["published_at"]
            self.install_when_sys05_ran = self._install_snapshot()
            self.exe_existed_when_sys05_ran = self.executable.exists()
            if self.studio_url is not None:
                self.studio_answered_when_sys05_ran = self._studio_answers(self.studio_url)
            result = original_run(tag, directory, programs)
            version_file = self.home / "sys05-version"
            directory_file = self.home / "sys05-install-dir"
            if version_file.is_file():
                self.sys05_version = version_file.read_text(encoding="utf-8").strip()
            if directory_file.is_file():
                self.sys05_install_dir = directory_file.read_text(encoding="utf-8").strip()
            self.sys05_run_finished = True
            return result

        def show_update_failure(text):
            self.calls.append(("show_update_failure", text))
            if from_copy():
                self.copy_actor_calls.append("show_update_failure")
            self.failures.append(text)

        def restart_studio():
            self.calls.append(("restart_studio",))
            if from_copy():
                self.copy_actor_calls.append("restart_studio")
            self.restarted = True
            return original_restart()

        def start_copy_in_process(argv):
            from app.__main__ import main as studio_main

            thread = threading.Thread(target=studio_main, args=(list(argv),), daemon=True)
            self.copy_thread = thread
            thread.start()
            self.addCleanup(thread.join, 2)
            return _StartedCopy()

        def argv_of(args):
            if isinstance(args, (str, bytes, os.PathLike)):
                return [os.fspath(args)]
            return [os.fspath(item) for item in args]

        def started_path(args):
            argv = argv_of(args)
            if not argv:
                return None
            try:
                return Path(argv[0]).resolve()
            except OSError:
                return None

        def is_copied_start(args) -> bool:
            started = started_path(args)
            return self.copied is not None and started == self.copied.resolve()

        def is_installed_studio_start(args) -> bool:
            started = started_path(args)
            return started == self.executable.resolve()

        def popen(args, *pargs, **kwargs):
            if is_copied_start(args):
                return start_copy_in_process(argv_of(args))
            if is_installed_studio_start(args):
                self.studio_restarts.append(str(started_path(args)))
                return _StartedCopy()
            return real_popen(args, *pargs, **kwargs)

        def run(args, *pargs, **kwargs):
            if is_copied_start(args):
                start_copy_in_process(argv_of(args))
                return subprocess.CompletedProcess(argv_of(args), 0)
            if is_installed_studio_start(args):
                self.studio_restarts.append(str(started_path(args)))
                return subprocess.CompletedProcess(argv_of(args), 0)
            return real_run(args, *pargs, **kwargs)

        patches = [
            patch.object(updater, "copy_running_studio", side_effect=copy_running_studio),
            patch.object(updater, "fetch_sys05_installer", side_effect=fetch_sys05_installer),
            patch.object(updater, "start_updater_copy", side_effect=start_updater_copy),
            patch.object(updater, "wait_for_studio_exit", side_effect=wait_for_studio_exit),
            patch.object(updater, "run_sys05_install", side_effect=run_sys05_install),
            patch.object(updater, "show_update_failure", side_effect=show_update_failure),
            patch.object(updater, "restart_studio", side_effect=restart_studio),
            patch("subprocess.Popen", side_effect=popen),
            patch("subprocess.run", side_effect=run),
        ]
        for item in patches:
            item.start()
            self.addCleanup(item.stop)

    def _studio_answers(self, url: str) -> bool:
        try:
            self._get_project(url)
            return True
        except Exception:
            return False

    def test_rel02_r2_update_starts_a_temporary_studio_copy(self):
        """REL-02 R2: [UPDATE] copies Studio, fetches the SYS-05 installer, and starts the updater copy."""
        self._write_user()
        before_workspace = self._workspace_snapshot()
        running_bytes = self.executable.read_text(encoding="utf-8")
        updater = self._updater()
        self.allow_studio_exit.set()
        if updater is not None:
            self._install_seams(updater)
        with self._packaged(), self._api():
            url, page = self._started_page()
            self._post_update(url, page)
            deadline = time.time() + 2
            while time.time() < deadline and (
                self.copied is None
                or self.fetched_script is None
                or not any(call[0] == "start_updater_copy" for call in self.calls)
            ):
                time.sleep(0.01)
        self.assertIsNotNone(self.copied, "[UPDATE] does not start a temporary Studio copy")
        self.assertTrue(self.copied.is_file(), "[UPDATE] does not start a temporary Studio copy")
        self.assertNotEqual(self.copied.resolve(), self.executable.resolve())
        self.assertFalse(str(self.copied.resolve()).startswith(str(self.install_dir.resolve()) + os.sep))
        self.assertEqual(self.copied.read_text(encoding="utf-8"), running_bytes)
        names = [call[0] for call in self.calls]
        self.assertIn("copy_running_studio", names, "[UPDATE] does not start a temporary Studio copy")
        self.assertIn("fetch_sys05_installer", names, "the SYS-05 installer script for U is not fetched")
        self.assertIn("start_updater_copy", names, "[UPDATE] does not start a temporary Studio copy")
        started = next(call for call in self.calls if call[0] == "start_updater_copy")
        self.assertEqual(started[1], _NEWER_TAG)
        self.assertEqual(Path(started[2]).resolve(), self.install_dir.resolve())
        self.assertEqual(started[3], ("curbpack-studio", "curbcheck"))
        fetched = next(call for call in self.calls if call[0] == "fetch_sys05_installer")
        self.assertEqual(fetched[1], _NEWER_TAG)
        self.assertEqual(fetched[2], ("curbpack-studio", "curbcheck"))
        self.assertEqual(self._workspace_snapshot(), before_workspace)

    def test_rel02_r2_installer_is_fetched_before_studio_exits(self):
        """REL-02 R2: the SYS-05 installer for U is available before ordinary Studio exits."""
        self._write_user()
        updater = self._updater()

        def wait_until_released(pid):
            self.allow_studio_exit.wait()

        if updater is not None:
            self._install_seams(updater, wait=wait_until_released)
        with self._packaged(), self._api():
            url, page = self._started_page()
            self._post_update(url, page)
            deadline = time.time() + 2
            while time.time() < deadline and self.fetched_script is None:
                time.sleep(0.01)
            self.assertIsNotNone(
                self.fetched_script,
                "the SYS-05 installer script for U is not fetched and available before ordinary Studio exits",
            )
            self.assertTrue(self.fetched_script.is_file())
            fetched_call = next(call for call in self.calls if call[0] == "fetch_sys05_installer")
            self.assertEqual(fetched_call[1], _NEWER_TAG)
            self.assertEqual(fetched_call[2], ("curbpack-studio", "curbcheck"))
            self.assertTrue(
                self._studio_answers(url),
                "ordinary Studio exited before the SYS-05 installer was observed",
            )
            self.assertEqual(self._install_snapshot()["curbpack-studio"], "studio-bytes\n")
            self.assertEqual(self._install_snapshot()["curbcheck"], "curbcheck-bytes\n")
            self.assertFalse(
                any(call[0] == "run_sys05_install" for call in self.calls),
                "the copy runs SYS-05 before the simulated Studio process has exited",
            )
            fetched = self.fetched_script
            self.allow_studio_exit.set()
            deadline = time.time() + 2
            while time.time() < deadline and not any(call[0] == "run_sys05_install" for call in self.calls):
                time.sleep(0.01)
            deadline = time.time() + 2
            while time.time() < deadline and self._studio_answers(url):
                time.sleep(0.01)
            self.assertFalse(self._studio_answers(url), "ordinary Studio does not exit")
            deadline = time.time() + 2
            while time.time() < deadline and not self.sys05_run_finished:
                time.sleep(0.01)
            self.assertTrue(
                self.sys05_run_finished,
                "the already fetched script run does not finish after Studio exits",
            )
        run = next((call for call in self.calls if call[0] == "run_sys05_install"), None)
        self.assertIsNotNone(run, "the already fetched script is not run after Studio exits")
        self.assertEqual(run[1], _NEWER_TAG, "SYS-05 receives latest instead of U")
        self.assertEqual(self.fetched_script, fetched)
        self.assertTrue(fetched.is_file())
        self.assertTrue(self.wait_pids, "the copy does not wait until ordinary Studio has exited")
        self.assertFalse(
            self.studio_answered_when_sys05_ran,
            "the copy runs SYS-05 before the simulated Studio process has exited",
        )
        self.assertEqual(self.sys05_version, _NEWER_TAG, "the already fetched script is not run after Studio exits")
        self.assertIn("wait_for_studio_exit", self.copy_actor_calls)
        self.assertIn("run_sys05_install", self.copy_actor_calls)

    def test_rel02_r2_success_installs_explicit_tag_and_restarts(self):
        """REL-02 R2: a successful update uses tag U, writes installation fields, and restarts Studio."""
        user = self._write_user()
        before_workspace = self._workspace_snapshot()
        before_install = self._install_snapshot()
        updater = self._updater()
        self.allow_studio_exit.set()
        if updater is not None:
            self._install_seams(updater)
        with self._packaged(), self._api():
            url, page = self._started_page()
            self._post_update(url, page)
            deadline = time.time() + 2
            while time.time() < deadline and not self.restarted:
                time.sleep(0.01)
            self.assertFalse(self._studio_answers(url), "ordinary Studio does not exit")
        run = next((call for call in self.calls if call[0] == "run_sys05_install"), None)
        self.assertIsNotNone(run, "SYS-05 is not run")
        self.assertEqual(run[1], _NEWER_TAG, "SYS-05 receives latest instead of U")
        self.assertNotEqual(run[1], "latest")
        self.assertEqual(Path(run[2]).resolve(), self.install_dir.resolve())
        self.assertEqual(run[3], ("curbpack-studio", "curbcheck"))
        self.assertEqual(self.sys05_version, _NEWER_TAG, "SYS-05 receives latest instead of U")
        self.assertNotEqual(self.sys05_version, "latest")
        self.assertEqual(Path(self.sys05_install_dir).resolve(), self.install_dir.resolve())
        self.assertEqual(self.tag_when_sys05_ran, _TAG)
        self.assertEqual(self.published_when_sys05_ran, _PUBLISHED)
        self.assertEqual(self.install_when_sys05_ran, before_install)
        document = read_json(user)
        self.assertEqual(document["installation"]["tag"], _NEWER_TAG)
        self.assertEqual(document["installation"]["published_at"], _NEWER_PUBLISHED)
        self.assertTrue(self.restarted, "the copy does not start the new Studio")
        self.assertTrue(self.studio_restarts, "the copy does not start the new Studio")
        self.assertIn("wait_for_studio_exit", self.copy_actor_calls)
        self.assertIn("run_sys05_install", self.copy_actor_calls)
        self.assertIn("restart_studio", self.copy_actor_calls)
        self.assertEqual(self.executable.read_text(encoding="utf-8"), "updated-studio\n")
        self.assertEqual(self.checker.read_text(encoding="utf-8"), "updated-curbcheck\n")
        self.assertEqual(
            sorted(path.name for path in self.install_dir.iterdir() if path.is_file()),
            [".checksum-verified", "curbcheck", "curbpack-studio"],
            "an extra permanent updater is installed",
        )
        self.assertEqual(self._workspace_snapshot(), before_workspace)
        self.assertFalse(self.failures)

    def test_rel02_r8_failed_install_keeps_the_old_tag(self):
        """REL-02 R8: a failed install leaves the previous tag and shows the locked failure text."""
        user = self._write_user()
        before_workspace = self._workspace_snapshot()
        before_install = self._install_snapshot()
        updater = self._updater()
        self.installer_outcome = "fail"
        self.allow_studio_exit.set()
        if updater is not None:
            self._install_seams(updater)
        with self._packaged(), self._api():
            url, page = self._started_page()
            self._post_update(url, page)
            deadline = time.time() + 2
            while time.time() < deadline and not self.failures:
                time.sleep(0.01)
        document = read_json(user)
        self.assertEqual(document["installation"]["tag"], _TAG, "a failed install writes the new tag")
        self.assertEqual(document["installation"]["published_at"], _PUBLISHED)
        self.assertTrue(any(call[0] == "run_sys05_install" for call in self.calls), "SYS-05 is not run")
        self.assertEqual(self.sys05_version, _NEWER_TAG)
        self.assertEqual(Path(self.sys05_install_dir).resolve(), self.install_dir.resolve())
        self.assertEqual(self.failures, [_FAILURE])
        self.assertIn("show_update_failure", self.copy_actor_calls)
        self.assertFalse(self.restarted)
        self.assertEqual(self._install_snapshot(), before_install)
        self.assertEqual(self._workspace_snapshot(), before_workspace)

    def test_rel02_r8_checksum_failure_replaces_no_program(self):
        """REL-02 R8: a missing asset or bad checksum replaces no installed program."""
        user = self._write_user()
        before = self._install_snapshot()
        before_workspace = self._workspace_snapshot()
        updater = self._updater()
        self.installer_outcome = "checksum"
        self.allow_studio_exit.set()
        if updater is not None:
            self._install_seams(updater)
        with self._packaged(), self._api():
            url, page = self._started_page()
            self._post_update(url, page)
            deadline = time.time() + 2
            while time.time() < deadline and not self.failures:
                time.sleep(0.01)
        self.assertTrue(any(call[0] == "run_sys05_install" for call in self.calls), "SYS-05 is not run")
        after = self._install_snapshot()
        self.assertEqual(after.get("curbpack-studio"), before.get("curbpack-studio"), "a checksum failure replaces an installed program")
        self.assertEqual(after.get("curbcheck"), before.get("curbcheck"), "a checksum failure replaces an installed program")
        self.assertTrue(
            (self.install_dir / ".checksum-failed").is_file(),
            "a missing asset or bad checksum replaces an installed program",
        )
        document = read_json(user)
        self.assertEqual(document["installation"]["tag"], _TAG)
        self.assertEqual(document["installation"]["published_at"], _PUBLISHED)
        self.assertEqual(self.sys05_version, _NEWER_TAG)
        self.assertEqual(Path(self.sys05_install_dir).resolve(), self.install_dir.resolve())
        self.assertEqual(self.failures, [_FAILURE])
        self.assertIn("wait_for_studio_exit", self.copy_actor_calls)
        self.assertIn("run_sys05_install", self.copy_actor_calls)
        self.assertIn("show_update_failure", self.copy_actor_calls)
        self.assertEqual(self._workspace_snapshot(), before_workspace)

    def test_rel02_r8_failure_after_replace_does_not_write_the_new_tag(self):
        """REL-02 R8: a failure after a file was replaced still does not write the new tag."""
        user = self._write_user()
        before_workspace = self._workspace_snapshot()
        updater = self._updater()
        self.installer_outcome = "replace-then-fail"
        self.allow_studio_exit.set()
        if updater is not None:
            self._install_seams(updater)
        with self._packaged(), self._api():
            url, page = self._started_page()
            self._post_update(url, page)
            deadline = time.time() + 2
            while time.time() < deadline and not self.failures:
                time.sleep(0.01)
        document = read_json(user)
        self.assertEqual(document["installation"]["tag"], _TAG)
        self.assertEqual(document["installation"]["published_at"], _PUBLISHED)
        self.assertTrue(any(call[0] == "run_sys05_install" for call in self.calls), "SYS-05 is not run")
        self.assertEqual(self.sys05_version, _NEWER_TAG)
        self.assertEqual(Path(self.sys05_install_dir).resolve(), self.install_dir.resolve())
        self.assertEqual(self.executable.read_text(encoding="utf-8"), "replaced\n")
        self.assertEqual(self.checker.read_text(encoding="utf-8"), "curbcheck-bytes\n")
        self.assertEqual(self.failures, [_FAILURE])
        self.assertIn("wait_for_studio_exit", self.copy_actor_calls)
        self.assertIn("run_sys05_install", self.copy_actor_calls)
        self.assertIn("show_update_failure", self.copy_actor_calls)
        self.assertEqual(self._workspace_snapshot(), before_workspace)

    def test_rel02_r8_unstartable_studio_still_runs_the_fetched_script(self):
        """REL-02 R8: the updater starts the fetched script and shows the failure text when Studio cannot start."""
        user = self._write_user()
        before_workspace = self._workspace_snapshot()
        updater = self._updater()
        self.installer_outcome = "fail"

        def wait_until_released(pid):
            self.allow_studio_exit.wait()

        if updater is not None:
            self._install_seams(updater, wait=wait_until_released)
        with self._packaged(), self._api():
            url, page = self._started_page()
            self._post_update(url, page)
            deadline = time.time() + 2
            while time.time() < deadline and self.fetched_script is None:
                time.sleep(0.01)
            self.assertIsNotNone(
                self.fetched_script,
                "the updater cannot start the already fetched script when the installed Studio executable can no longer start",
            )
            self.assertTrue(self.executable.exists())
            self.executable.unlink()
            self.assertFalse(self.executable.exists())
            self.assertFalse(
                any(call[0] == "run_sys05_install" for call in self.calls),
                "the copy runs SYS-05 before the installed Studio executable is unstartable",
            )
            self.assertEqual(self.checker.read_text(encoding="utf-8"), "curbcheck-bytes\n")
            self.allow_studio_exit.set()
            deadline = time.time() + 2
            while time.time() < deadline and not self.failures:
                time.sleep(0.01)
            self.assertFalse(self._studio_answers(url), "ordinary Studio does not exit")
        self.assertTrue(
            any(call[0] == "run_sys05_install" for call in self.calls),
            "the updater cannot start the already fetched script when the installed Studio executable can no longer start",
        )
        self.assertFalse(self.exe_existed_when_sys05_ran)
        self.assertEqual(
            self.failures,
            [_FAILURE],
            "show_update_failure is not called with this exact text when Studio can no longer start",
        )
        self.assertIn("run_sys05_install", self.copy_actor_calls)
        self.assertIn("show_update_failure", self.copy_actor_calls)
        document = read_json(user)
        self.assertEqual(document["installation"]["tag"], _TAG)
        self.assertEqual(document["installation"]["published_at"], _PUBLISHED)
        self.assertFalse(self.executable.exists())
        self.assertEqual(self._workspace_snapshot(), before_workspace)
