"""Start the command recorded for a Check id.

The registry command is the executable. This module does not import a Check
implementation, so a new tool is a new executable plus a registry row.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory

from checks.schema import registered_commands


_WINDOWS_PROGRAM = {".exe", ".bat", ".cmd", ".com"}


def _windows_script(command: str, bin_dir: Path) -> Path | None:
    """An extensionless tool script. Windows will not start that file itself."""
    # Never start a script from the current directory through the interpreter.
    candidate = bin_dir / command
    if not candidate.is_file() or candidate.suffix.lower() in _WINDOWS_PROGRAM:
        return None
    return candidate


def _tool_argv(command: str, tail: list[str], script: Path | None) -> list[str]:
    """Windows starts an extensionless script with this interpreter. The script still receives the check id, repo, and args."""
    if script is None:
        return [command, *tail]
    return [sys.executable, str(script), *tail]


def run_check_tool(
    repo: Path, command: str, check: str, args: dict, *, remediation_hint: str | None = None, listed: bool = False
) -> dict:
    """argv: <command> <check-id> --repo <path> --args <json>. stdout is one result object."""
    if listed:
        repo = repo.resolve()
    tail = [check, "--repo", str(repo), "--args", json.dumps(args)]
    kwargs = {"capture_output": True, "text": True}
    script = None
    frozen = getattr(sys, "frozen", False)
    if frozen and (not listed or command in registered_commands()):
        kwargs["executable"] = sys.executable
    elif not frozen:
        root = Path(__file__).resolve().parents[1]
        bin_dir = Path(__file__).resolve().parent / "bin"
        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join(part for part in (str(root), env.get("PYTHONPATH", "")) if part)
        env["PATH"] = os.pathsep.join(part for part in (str(bin_dir), env.get("PATH", "")) if part)
        kwargs["env"] = env
        if os.name == "nt":
            script = _windows_script(command, bin_dir)
    argv = _tool_argv(command, tail, script)
    try:
        if listed and script is None and "executable" not in kwargs:
            env = kwargs.get("env", os.environ)
            program = shutil.which(command, path=env.get("PATH"))
            if not program:
                raise FileNotFoundError(command)
            executable = Path(program).absolute()
            if repo in executable.resolve().parents and (frozen or executable.parent != bin_dir):
                raise FileNotFoundError(command)
            kwargs["executable"] = str(executable)
        # A listed command may be an interpreter. Never let it read the id as a local script.
        with TemporaryDirectory() if listed else nullcontext() as cwd:
            completed = subprocess.run(argv, cwd=cwd, **kwargs)
    except OSError:
        result = {"status": "fail", "detail": f"check tool {command!r} is unavailable"}
        if remediation_hint:
            result["remediation_hint"] = remediation_hint
        return result
    return _result(command, completed)


def _result(command: str, completed: subprocess.CompletedProcess) -> dict:
    text = completed.stdout.strip()
    parsed = None
    if text:
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            parsed = None
    if isinstance(parsed, dict) and parsed.get("status") == "pass" and completed.returncode == 0:
        return {"status": "pass"}
    if isinstance(parsed, dict) and parsed.get("status") == "fail":
        detail = parsed.get("detail")
        if isinstance(detail, str) and detail.strip():
            result = {"status": "fail", "detail": detail}
            hint = parsed.get("remediation_hint")
            if isinstance(hint, str) and hint.strip():
                result["remediation_hint"] = hint
            return result
    return {"status": "fail", "detail": f"check tool {command!r} failed"}
