"""Read the published Curbpack release. Tests replace API_BASE with a fixture."""

from __future__ import annotations

import json
import subprocess
import sys
import threading
import urllib.error
import urllib.request
from datetime import date, datetime
from pathlib import Path

from common import paths

API_BASE = "https://api.github.com"
_RELEASES = "/repos/RI-SE/curbpack/releases"
_LATEST = "/repos/RI-SE/curbpack/releases/latest"
_INSTALLATION_KEYS = ("tag", "published_at", "directory", "programs")
_USER_FILE = Path(".curbpack") / "curbpack-studio.json"
_STAMP_FILE = Path(".curbpack") / "curbcheck-release-day"
_NOTICE_URL = "https://github.com/RI-SE/curbpack/releases/latest"


def parse_published_at(value: object) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed


def _load_user_file(home: Path | None = None) -> dict | None:
    from models.pydantic.studio import CurbpackStudioConfig

    path = (Path.home() if home is None else Path(home)) / _USER_FILE
    if not path.is_file():
        return None
    loaded = CurbpackStudioConfig.load(None, home)
    if loaded.user is None:
        return None
    document = loaded.user.model_dump()
    if loaded.user_read_version == 0:
        document["format_version"] = 0
    return document


def installed_identity(home: Path | None = None) -> dict | None:
    """Return the installation block when this packaged executable matches it."""
    packaged, executable = paths.running_program()
    if not packaged:
        return None
    document = _load_user_file(home)
    if not isinstance(document, dict):
        return None
    installation = document.get("installation")
    if not isinstance(installation, dict):
        return None
    if any(key not in installation for key in _INSTALLATION_KEYS):
        return None
    directory = Path(str(installation["directory"])).expanduser()
    try:
        if executable.resolve().parent != directory.resolve():
            return None
    except OSError:
        return None
    return installation


def installation_needs_reinstall(installation: dict) -> bool:
    """True when installation.status is present and is not OK."""
    if "status" not in installation:
        return False
    status = installation["status"]
    return not (isinstance(status, str) and status.strip() == "OK")


def release_settings(home: Path | None = None) -> dict:
    document = _load_user_file(home)
    releases = document.get("releases") if isinstance(document, dict) else None
    if not isinstance(releases, dict):
        return {"check_for_updates": True, "include_prerelease": True}
    return {
        "check_for_updates": bool(releases.get("check_for_updates", True)),
        "include_prerelease": bool(releases.get("include_prerelease", True)),
    }


def fetch_release(include_prerelease: bool) -> dict:
    path = _RELEASES if include_prerelease else _LATEST
    request = urllib.request.Request(
        API_BASE.rstrip("/") + path,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "curbpack-studio"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if include_prerelease:
        if not isinstance(payload, list):
            raise ValueError("releases list")
        for item in payload:
            if isinstance(item, dict) and not item.get("draft"):
                return item
        raise ValueError("no published release")
    if not isinstance(payload, dict):
        raise ValueError("latest release")
    return payload


def newer_release(installation: dict, release: dict) -> dict | None:
    installed_at = parse_published_at(installation.get("published_at"))
    offered_at = parse_published_at(release.get("published_at"))
    if installed_at is None or offered_at is None:
        return None
    if offered_at <= installed_at:
        return None
    tag = release.get("tag_name")
    if not isinstance(tag, str) or not tag.strip():
        return None
    body = release.get("body")
    return {
        "tag": tag.strip(),
        "body": "" if body is None else str(body),
        "published_at": str(release.get("published_at") or ""),
    }


class ReleaseCheck:
    """One release read per Studio start. The local URL does not wait on it."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._started = False
        self._done = threading.Event()
        self.result: dict = {"kind": "pending"}

    def begin(self) -> None:
        with self._lock:
            if self._started:
                return
            self._started = True
        thread = threading.Thread(target=self._run, daemon=True)
        thread.start()

    def snapshot(self) -> dict:
        self.begin()
        self._done.wait()
        return dict(self.result)

    def recheck(self) -> dict:
        """Run the release read again after a dialog setting change."""
        with self._lock:
            self._done.clear()
        self._run(dialog_recheck=True)
        return dict(self.result)

    def _run(self, dialog_recheck: bool = False) -> None:
        try:
            self.result = self._evaluate(dialog_recheck=dialog_recheck)
        except Exception:
            identity = installed_identity()
            tag = str(identity["tag"]) if identity is not None else ""
            self.result = {"kind": "failed", "tag": tag} if tag else {"kind": "failed"}
            if identity is not None and installation_needs_reinstall(identity):
                self.result["reinstall"] = True
        finally:
            self._done.set()

    def _evaluate(self, dialog_recheck: bool = False) -> dict:
        packaged, _executable = paths.running_program()
        if not packaged:
            return {"kind": "source", "commit": checkout_commit()}
        installation = installed_identity()
        if installation is None:
            return {"kind": "unregistered"}
        tag = str(installation["tag"])
        settings = release_settings()
        reinstall = installation_needs_reinstall(installation)
        if not dialog_recheck and not settings["check_for_updates"]:
            result = {"kind": "installed", "tag": tag, "newer": None}
            if reinstall:
                result["reinstall"] = True
            return result
        try:
            release = fetch_release(settings["include_prerelease"])
        except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError, OSError):
            result = {"kind": "failed", "tag": tag}
            if reinstall:
                result["reinstall"] = True
            return result
        newer = None if reinstall else newer_release(installation, release)
        result = {"kind": "installed", "tag": tag, "newer": newer}
        if reinstall:
            result["reinstall"] = True
        return result


def checkout_commit() -> str:
    root = paths.install_root()
    try:
        done = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return ""
    return done.stdout.strip()


def _stamp_path(home: Path | None = None) -> Path:
    return (Path.home() if home is None else Path(home)) / _STAMP_FILE


def _stamp_is_today(home: Path | None = None) -> bool:
    path = _stamp_path(home)
    try:
        return path.is_file() and path.read_text(encoding="utf-8").strip() == date.today().isoformat()
    except OSError:
        return False


def _write_stamp(home: Path | None = None) -> None:
    path = _stamp_path(home)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(date.today().isoformat() + "\n", encoding="utf-8")


def warn_standalone(home: Path | None = None, stream=None) -> None:
    """Print the epic notice for an installed standalone curbcheck. Never installs."""
    packaged, _executable = paths.running_program()
    if not packaged:
        return
    installation = installed_identity(home)
    if installation is None:
        return
    settings = release_settings(home)
    if not settings["check_for_updates"]:
        return
    if _stamp_is_today(home):
        return
    try:
        release = fetch_release(settings["include_prerelease"])
    except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError, OSError):
        return
    newer = newer_release(installation, release)
    try:
        _write_stamp(home)
    except OSError:
        pass
    if newer is None:
        return
    tag = str(installation["tag"])
    out = sys.stdout if stream is None else stream
    print(f"[notice] A new release of curbcheck is available: {tag} -> {newer['tag']}", file=out)
    print(f"[notice] Update as soon as possible at {_NOTICE_URL}", file=out)
    print("[notice] This notice will not be repeated until tomorrow.", file=out)
