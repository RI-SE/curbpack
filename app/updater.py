"""Temporary Studio copy that installs a newer release after ordinary Studio exits."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from urllib.parse import quote

from common import paths

FAILURE_TEXT = (
    "Update failed\n"
    "\n"
    "Curbpack could not complete the update. Some program files may have been replaced.\n"
    "\n"
    "To restore a working installation, reinstall Curbpack using the installation instructions at https://github.com/RI-SE/curbpack.\n"
    "\n"
    "Your workspace and project files have not been modified."
)
_DOWNLOAD = "https://github.com/RI-SE/curbpack/releases/download"
_TAG = re.compile(r"[A-Za-z0-9._-]+")
_copied: Path | None = None
_fetched: Path | None = None
_directory: Path | None = None


def installer_name(programs: list[str] | tuple[str, ...]) -> str:
    studio = "curbpack-studio" in tuple(programs)
    if sys.platform == "win32":
        return "install-studio.ps1" if studio else "install-curbcheck.ps1"
    return "install-studio.sh" if studio else "install-curbcheck.sh"


def copy_running_studio() -> Path:
    global _copied
    _packaged, executable = paths.running_program()
    folder = Path(tempfile.mkdtemp(prefix="curbpack-updater-"))
    destination = folder / executable.name
    shutil.copy2(executable, destination)
    destination.chmod(destination.stat().st_mode | 0o111)
    _copied = destination
    return destination


def fetch_sys05_installer(tag: str, programs: list[str] | tuple[str, ...]) -> Path:
    global _fetched
    if _TAG.fullmatch(tag) is None:
        raise ValueError("invalid release tag")
    name = installer_name(programs)
    folder = Path(tempfile.mkdtemp(prefix="curbpack-sys05-"))
    destination = folder / name
    url = f"{_DOWNLOAD}/{quote(tag, safe='')}/{name}"
    with urllib.request.urlopen(url, timeout=60) as response:
        destination.write_bytes(response.read())
    destination.chmod(destination.stat().st_mode | 0o111)
    _fetched = destination
    return destination


def start_updater_copy(tag: str, directory: str | Path, programs: list[str] | tuple[str, ...]):
    global _directory
    if _copied is None or _fetched is None:
        raise RuntimeError("updater copy is not ready")
    _directory = Path(directory)
    command = [
        str(_copied),
        "--updater",
        tag,
        str(directory),
        str(_fetched),
        str(os.getpid()),
        *[str(item) for item in programs],
    ]
    if sys.platform == "win32":
        detached = getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
        group = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
        return subprocess.Popen(command, creationflags=detached | group)
    return subprocess.Popen(command, start_new_session=True)


def _unix_process_mark(pid: int) -> tuple[str | None, bool]:
    try:
        completed = subprocess.run(
            ["ps", "-p", str(pid), "-o", "state=,lstart="],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return None, False
    line = completed.stdout.strip()
    if not line:
        return None, False
    if line.startswith("Z"):
        return None, True
    parts = line.split(None, 1)
    started = parts[1].strip() if len(parts) == 2 else line
    return started, False


def wait_for_studio_exit(pid: int) -> None:
    pid = int(pid)
    if pid <= 1:
        return
    if sys.platform == "win32":
        import ctypes

        kernel32 = ctypes.windll.kernel32
        kernel32.OpenProcess.restype = ctypes.c_void_p
        kernel32.OpenProcess.argtypes = [ctypes.c_uint32, ctypes.c_int, ctypes.c_uint32]
        kernel32.WaitForSingleObject.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
        synchronize = 0x00100000
        while True:
            handle = kernel32.OpenProcess(synchronize, False, pid)
            if handle:
                kernel32.WaitForSingleObject(handle, 0xFFFFFFFF)
                kernel32.CloseHandle(handle)
                return
            error = kernel32.GetLastError()
            if error in {87, 1168}:
                return
            time.sleep(0.05)
    started, _zombie = _unix_process_mark(pid)
    while True:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return
        except PermissionError:
            pass
        except OSError:
            return
        mark, zombie = _unix_process_mark(pid)
        if zombie:
            return
        if mark is None:
            time.sleep(0.05)
            continue
        if started is None:
            started = mark
        elif mark != started:
            return
        time.sleep(0.05)


def run_sys05_install(tag: str, directory: str | Path, programs: list[str] | tuple[str, ...]) -> bool:
    if _fetched is None or not _fetched.is_file():
        return False
    environment = os.environ.copy()
    environment["CURBPACK_VERSION"] = tag
    environment["CURBPACK_INSTALL_DIR"] = str(directory)
    if sys.platform == "win32":
        command = [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(_fetched),
            *[str(item) for item in programs],
        ]
    else:
        command = [str(_fetched), *[str(item) for item in programs]]
    try:
        completed = subprocess.run(command, env=environment, check=False)
    except OSError:
        return False
    return completed.returncode == 0


def show_update_failure(text: str) -> None:
    if sys.platform == "win32":
        try:
            import ctypes

            if ctypes.windll.user32.MessageBoxW(None, text, "Curbpack", 0x10):
                return
        except Exception:
            pass
    elif sys.platform == "darwin":
        try:
            quoted = text.replace("\\", "\\\\").replace('"', '\\"')
            subprocess.run(
                ["osascript", "-e", f'display dialog "{quoted}" with title "Curbpack" buttons {{"OK"}}'],
                check=False,
            )
        except OSError:
            pass
    print(text, flush=True)


def restart_studio() -> None:
    directory = _directory
    if directory is None:
        return
    name = "curbpack-studio.exe" if sys.platform == "win32" else "curbpack-studio"
    executable = directory / name
    if not executable.is_file():
        show_update_failure(FAILURE_TEXT)
        return
    try:
        if sys.platform == "win32":
            detached = getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
            group = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
            subprocess.Popen([str(executable)], creationflags=detached | group)
        else:
            subprocess.Popen([str(executable)], start_new_session=True)
    except OSError:
        show_update_failure(FAILURE_TEXT)


def run_updater_mode(tag: str, directory: str, script: str, pid: str, programs: list[str]) -> int:
    global _fetched, _directory
    _fetched = Path(script)
    _directory = Path(directory)
    wait_for_studio_exit(int(pid))
    from app.server import wait_until_studio_stopped

    wait_until_studio_stopped()
    if run_sys05_install(tag, directory, programs):
        restart_studio()
        return 0
    show_update_failure(FAILURE_TEXT)
    return 1


def begin_update(tag: str, directory: str | Path, programs: list[str] | tuple[str, ...]) -> None:
    global _fetched
    copy_running_studio()
    _fetched = Path(fetch_sys05_installer(tag, programs))
    start_updater_copy(tag, directory, programs)
