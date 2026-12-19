"""Read the published Curbpack release. Tests replace API_BASE with a fixture."""

from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

from common import paths
from common.jsonio import read_json

API_BASE = "https://api.github.com"
_RELEASES = "/repos/RI-SE/curbpack/releases"
_LATEST = "/repos/RI-SE/curbpack/releases/latest"
_INSTALLATION_KEYS = ("tag", "published_at", "directory", "programs")
_USER_FILE = Path(".curbpack") / "curbpack-studio.json"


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
    path = (Path.home() if home is None else Path(home)) / _USER_FILE
    if not path.is_file():
        return None
    try:
        document = read_json(path)
    except Exception:
        return None
    return document if isinstance(document, dict) else None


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

    def _run(self) -> None:
        try:
            self.result = self._evaluate()
        except Exception:
            identity = installed_identity()
            tag = str(identity["tag"]) if identity is not None else ""
            self.result = {"kind": "failed", "tag": tag} if tag else {"kind": "failed"}
        finally:
            self._done.set()

    def _evaluate(self) -> dict:
        packaged, _executable = paths.running_program()
        if not packaged:
            return {"kind": "source"}
        installation = installed_identity()
        if installation is None:
            return {"kind": "unregistered"}
        tag = str(installation["tag"])
        settings = release_settings()
        if not settings["check_for_updates"]:
            return {"kind": "installed", "tag": tag, "newer": None}
        try:
            release = fetch_release(settings["include_prerelease"])
        except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError, OSError):
            return {"kind": "failed", "tag": tag}
        return {"kind": "installed", "tag": tag, "newer": newer_release(installation, release)}
