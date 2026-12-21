"""CC-02 — curbcheck reads the Check descriptions listed in curbpack.json check_configs.

Story: docs/agile/epics/done/16-check-config/stories/done/CC-02-read-check-configs.md.
The format under test is the one CC-01 wrote in docs/reference/curbcheck-cli.md
("Extra Check descriptions") and docs/reference/workspace.md §2.2 (`check_configs`).

Each test builds a small product repository under a temporary directory, writes
`curbpack.json`, the descriptions and the Claim files as a person would, and
runs `curbcheck` the way a person does: `main([...])` in this process, or
`python3 -m checks` as a separate process. A Check program that starts is seen
by recording the argv that `checks.dispatch` hands to `subprocess.run`; the real
program still runs.
"""

from __future__ import annotations

import copy
import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from checks.__main__ import main
from checks.defaults import created_curbpack
from checks.run import run_claim
from claims.bind import build_claim
from common.store import save_pack, save_requirement
from requirements.editing import apply_edits
from requirements.extract.pipeline import draft_pack, extract_annex_vii_risk

ROOT = Path(__file__).resolve().parents[1]
HINT = "Install curbcheck-tools from https://example.com/tools?a=1&b=2 and put it on PATH."


EXIST_ARGS_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["paths"],
    "properties": {
        "paths": {"type": "array", "minItems": 1, "items": {"type": "string", "minLength": 1}},
    },
}


def _description(check_id: str = "docs_exist", command: str = "curbcheck-exist", **changes) -> dict:
    """A valid version 1 description whose args are the `exist` args."""
    document = {
        "format_version": 1,
        "id": check_id,
        "command": command,
        "args_schema": copy.deepcopy(EXIST_ARGS_SCHEMA),
        "remediation_hint": HINT,
    }
    for key, value in changes.items():
        if value is _DROP:
            document.pop(key, None)
        else:
            document[key] = value
    return document


_DROP = object()


def _requirement() -> dict:
    source = dict(extract_annex_vii_risk()["source"])
    source["edition"] = "2024-11-20"
    return apply_edits(extract_annex_vii_risk(), {"source": source})


def _write_json(path: Path, document: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")


def _make_repo(base: Path, *, name: str = "product", check_configs: list | None = None, **config) -> Path:
    """A product repository with one file, one Pack and `curbpack.json`."""
    repo = base / name
    (repo / "docs").mkdir(parents=True)
    (repo / "docs" / "a.md").write_text("# Title\n\nsome words here\n", encoding="utf-8")
    pack_dir = repo / "curbpack" / "packs" / "cra-baseline" / "0.1.0"
    save_pack(pack_dir, draft_pack())
    save_requirement(pack_dir, _requirement())
    document = created_curbpack(packs=["cra-baseline"], **config)
    if check_configs is not None:
        document["check_configs"] = check_configs
    _write_json(repo / "curbpack.json", document)
    return repo


def _write_claim(repo: Path, checks: list[dict], claim_id: str = "claim-risk") -> None:
    """A Claim file on disk. The Check ids are written as given: the file is the person's."""
    claim = build_claim(
        claim_id=claim_id,
        requirement={"id": "CRA-ANNEX-VII-RISK", "namespace": "RISE/Example", "pack_id": "example"},
        source="documents",
        args={"path": "docs/a.md"},
        checks=[{"check": "exist", "args": {"paths": ["docs/a.md"]}}],
        severity="high",
        description="The file is the reviewed evidence.",
    )
    claim["checks"] = checks
    _write_json(repo / "curbpack" / "claims" / f"{claim_id}.json", claim)


def _list_description(repo: Path, description: dict, relative: str | None = None) -> str:
    """Write a description file and list it in curbpack.json. Returns the listed path."""
    relative = relative or f"check_configs/{description['id']}.json"
    _write_json(repo / relative, description)
    config = json.loads((repo / "curbpack.json").read_text(encoding="utf-8"))
    config.setdefault("check_configs", []).append(relative)
    _write_json(repo / "curbpack.json", config)
    return relative


def _snapshot(repo: Path) -> dict[str, bytes | None]:
    """Every file with its bytes and every directory (None), so an empty directory left behind shows."""
    return {
        str(path.relative_to(repo)): (path.read_bytes() if path.is_file() else None)
        for path in sorted(repo.rglob("*"))
        if ".git" not in path.parts
    }


def _cli(argv: list[str]) -> tuple[int, str, str]:
    """`main(argv)` as a process would end: the exit code, stdout, and stderr.

    An exception is the documented stop ("an exception on stderr, exit 1"). The tests that expect a stop also
    check the message, the files, and a control run, so an unrelated crash does not satisfy them.
    """
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        try:
            code = main(argv)
        except SystemExit as exc:
            code = exc.code if isinstance(exc.code, int) else 1
        except Exception as exc:  # the documented stop: an exception on stderr, exit 1
            code = 1
            err.write(f"{type(exc).__name__}: {exc}\n")
    return code, out.getvalue(), err.getvalue()


def _module(args: list[str], cwd: Path = ROOT, path_dir: Path | None = None) -> subprocess.CompletedProcess:
    """`python3 -m checks ...` as a separate process."""
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(part for part in (str(ROOT), env.get("PYTHONPATH", "")) if part)
    if path_dir is not None:
        env["PATH"] = str(path_dir) + os.pathsep + env.get("PATH", "")
    return subprocess.run(
        [sys.executable, "-m", "checks", *args],
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
    )


class _Recorder:
    """Records each argv given to `subprocess.run`, then runs it for real."""

    def __init__(self) -> None:
        self.calls: list[list[str]] = []
        self._real = subprocess.run

    def __call__(self, argv, *args, **kwargs):
        self.calls.append([str(part) for part in argv])
        return self._real(argv, *args, **kwargs)

    @property
    def check_programs(self) -> list[list[str]]:
        """Calls that started a Check program: `<command> <check-id> --repo <path> --args <json>`."""
        return [call for call in self.calls if "--args" in call]

    def started(self, check_id: str) -> list[str]:
        """The program names started for this Check id."""
        names = []
        for call in self.check_programs:
            position = call.index("--repo")
            if call[position - 1] == check_id:
                names.extend(Path(part).name for part in call[:2])
        return names


def _run(repo: Path, out: Path, *extra: str) -> tuple[int, str, str, _Recorder, dict | None]:
    recorder = _Recorder()
    with patch("subprocess.run", side_effect=recorder):
        code, stdout, stderr = _cli(["--repo", str(repo), "-o", str(out), *extra])
    result = json.loads(out.read_text(encoding="utf-8")) if out.is_file() else None
    return code, stdout, stderr, recorder, result


class _RepoCase(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.out = self.base / "run.json"

    def run_repo(self, repo: Path, out: Path | None = None) -> tuple[int, str, str, _Recorder, dict]:
        """`curbcheck --repo <repo> -o <out>`. A run that wrote no result fails the test with what it printed."""
        code, stdout, stderr, recorder, result = _run(repo, out or self.out)
        self.assertIsNotNone(result, f"no run-result was written; exit {code}\nstdout: {stdout}\nstderr: {stderr}")
        return code, stdout, stderr, recorder, result


class ValidExtraFileTest(_RepoCase):
    """CC-02 "A valid extra file runs `exist`"."""

    def _repo(self, paths: list[str]) -> Path:
        repo = _make_repo(self.base)
        _list_description(repo, _description())
        _write_claim(repo, [{"check": "docs_exist", "args": {"paths": paths}}])
        return repo

    def test_a_listed_file_runs_curbcheck_exist_under_its_own_id_and_passes(self):
        repo = self._repo(["docs/a.md"])
        code, stdout, stderr, recorder, result = self.run_repo(repo)
        self.assertEqual((code, stderr), (0, ""), stdout)
        self.assertEqual(
            result["claims"][0]["checks"],
            [{"index": 0, "check": "docs_exist", "args": {"paths": ["docs/a.md"]}, "status": "pass"}],
        )
        self.assertEqual(result["claims"][0]["status"], "pass")
        self.assertIn("curbcheck-exist", recorder.started("docs_exist"))

    def test_an_absent_path_is_fail_and_the_detail_names_it(self):
        repo = self._repo(["docs/missing.md"])
        code, _stdout, _stderr, recorder, result = self.run_repo(repo)
        row = result["claims"][0]["checks"][0]
        self.assertEqual(code, 1)
        self.assertEqual(row["status"], "fail")
        self.assertIn("docs/missing.md", row["detail"])
        self.assertIn("absent", row["detail"])
        self.assertEqual(result["claims"][0]["status"], "fail")
        self.assertIn("curbcheck-exist", recorder.started("docs_exist"))


def _bad_cases() -> dict[str, tuple]:
    """name -> (description document, or raw file text, or None for an absent file)."""
    return {
        "version 2": _description(format_version=2),
        "version missing": _description(format_version=_DROP),
        "version as text": _description(format_version="1"),
        "key missing": _description(remediation_hint=_DROP),
        "extra key": _description(script="print('hi')"),
        "command with a slash": _description(command="bin/curbcheck-exist"),
        "command with an absolute path": _description(command="/usr/bin/true"),
        "command with a space": _description(command="curbcheck-exist --x"),
        "command with shell syntax": _description(command="curbcheck-exist;true"),
        "empty hint": _description(remediation_hint=""),
        "id with a capital": _description(check_id="Docs_exist"),
        "args_schema is not an object": _description(args_schema="paths"),
        "not JSON": "{ this is not json",
        "not an object": [],
        "absent file": None,
    }


class BadFileStopsTheRunTest(_RepoCase):
    """CC-02 "A bad file stops the run"."""

    def _stopped(self, repo: Path, case: str, *, names: str) -> None:
        """The run stops: non-zero, the message names `names`, no result file, no program, curbpack.json unchanged."""
        before = (repo / "curbpack.json").read_bytes()
        recorder = _Recorder()
        with patch("subprocess.run", side_effect=recorder):
            code, stdout, stderr = _cli(["--repo", str(repo), "-j", "-o", str(self.out)])
        self.assertNotEqual(code, 0, f"{case}: {stdout}")
        self.assertIn(names, stdout + stderr, f"{case}: the message names it")
        self.assertEqual(sorted(repo.rglob("run-result*.json")), [], f"{case}: a result file was written")
        self.assertFalse(self.out.exists(), f"{case}: the -o file was written")
        self.assertEqual(recorder.check_programs, [], f"{case}: a Check program started")
        self.assertEqual((repo / "curbpack.json").read_bytes(), before, f"{case}: curbpack.json changed")

    def _control(self, repo: Path, case: str) -> None:
        """The same repository runs and passes once the listed file is valid, so the stop was for the file."""
        code, stdout, stderr, _recorder, result = self.run_repo(repo, self.base / "control.json")
        self.assertEqual((code, stderr), (0, ""), f"{case}: {stdout}")
        self.assertEqual(result["claims"][0]["status"], "pass", case)

    def _repo_listing(self, index: int, content) -> tuple[Path, str]:
        repo = _make_repo(self.base, name=f"bad-{index}")
        relative = "check_configs/bad.json"
        config = json.loads((repo / "curbpack.json").read_text(encoding="utf-8"))
        config["check_configs"] = [relative]
        _write_json(repo / "curbpack.json", config)
        if isinstance(content, str):
            (repo / relative).parent.mkdir(parents=True)
            (repo / relative).write_text(content, encoding="utf-8")
        elif content is not None:
            _write_json(repo / relative, content)
        _write_claim(repo, [{"check": "exist", "args": {"paths": ["docs/a.md"]}}])
        return repo, relative

    def test_each_bad_description_stops_the_run_before_any_program_or_result_file(self):
        for index, (case, content) in enumerate(_bad_cases().items()):
            with self.subTest(case):
                repo, listed = self._repo_listing(index, content)
                self._stopped(repo, case, names=listed)
                _write_json(repo / listed, _description())
                self._control(repo, case)

    def test_the_process_exits_non_zero_and_names_the_file(self):
        repo, listed = self._repo_listing(0, _description(format_version=2))
        before = (repo / "curbpack.json").read_bytes()
        done = _module(["--repo", str(repo), "-j"])
        self.assertNotEqual(done.returncode, 0, done.stdout)
        self.assertIn(listed, done.stdout + done.stderr)
        self.assertEqual(sorted(repo.rglob("run-result*.json")), [])
        self.assertEqual((repo / "curbpack.json").read_bytes(), before)


class ShippedChecksStillRunTest(_RepoCase):
    """CC-02 "The shipped Checks still run" — with a valid extra file listed, `exist` and `contents` give the same rows."""

    CHECKS = [
        {"check": "exist", "args": {"paths": ["docs/a.md"]}},
        {
            "check": "contents",
            "args": {
                "path": "docs/a.md",
                "probes": [
                    {"kind": "size", "bytes": 1, "op": ">="},
                    {"kind": "headers", "headers": ["## Missing header"]},
                ],
            },
        },
    ]

    def test_the_rows_are_the_same_with_and_without_a_listed_file(self):
        plain = _make_repo(self.base, name="plain")
        _write_claim(plain, self.CHECKS)
        listing = _make_repo(self.base, name="listing")
        _list_description(listing, _description())
        _write_claim(listing, self.CHECKS)
        plain_code, _o, _e, _r, plain_result = self.run_repo(plain, self.base / "plain.json")
        code, _o, stderr, _r, result = self.run_repo(listing, self.base / "listing.json")
        self.assertEqual(stderr, "")
        self.assertEqual(plain_result["claims"][0]["checks"][0]["status"], "pass")
        self.assertEqual(plain_result["claims"][0]["checks"][1]["status"], "fail")
        self.assertIn("## Missing header", plain_result["claims"][0]["checks"][1]["detail"])
        self.assertEqual(code, plain_code)
        self.assertEqual(result["claims"][0]["checks"], plain_result["claims"][0]["checks"])
        self.assertEqual(result["claims"][0]["status"], plain_result["claims"][0]["status"])


class MissingProgramTest(_RepoCase):
    """CC-02 "Missing program" and "One Check's `fail` does not skip a later Check"."""

    def _repo(self, command: str, hint: str = HINT) -> Path:
        repo = _make_repo(self.base)
        _list_description(repo, _description("tool_check", command, remediation_hint=hint))
        _write_claim(
            repo,
            [
                {"check": "tool_check", "args": {"paths": ["docs/a.md"]}},
                {"check": "exist", "args": {"paths": ["docs/a.md"]}},
            ],
        )
        return repo

    def test_a_program_that_is_not_installed_is_fail_with_the_hint_from_the_file(self):
        repo = self._repo("curbcheck-cc02-not-installed")
        code, _stdout, _stderr, _recorder, result = self.run_repo(repo)
        first, later = result["claims"][0]["checks"]
        self.assertEqual(code, 1)
        self.assertEqual(first["status"], "fail")
        self.assertIn("curbcheck-cc02-not-installed", first["detail"])
        self.assertIn("unavailable", first["detail"])
        self.assertEqual(first["remediation_hint"], HINT)
        self.assertEqual(
            later, {"index": 1, "check": "exist", "args": {"paths": ["docs/a.md"]}, "status": "pass"}
        )
        self.assertEqual(result["claims"][0]["status"], "fail")

    @unittest.skipIf(os.name == "nt", "the stand-in program is a shebang script")
    def test_a_program_that_starts_keeps_its_own_detail_and_its_own_hint(self):
        tools = self.base / "tools"
        tools.mkdir()
        program = tools / "curbcheck-cc02-own"
        program.write_text(
            "#!/usr/bin/env python3\n"
            "import json\n"
            "print(json.dumps({'status': 'fail', 'detail': 'own detail', 'remediation_hint': 'own hint'}))\n",
            encoding="utf-8",
        )
        program.chmod(program.stat().st_mode | stat.S_IXUSR)
        repo = self._repo("curbcheck-cc02-own", hint="hint from the file")
        with patch.dict(os.environ, {"PATH": str(tools) + os.pathsep + os.environ["PATH"]}):
            _code, _stdout, _stderr, recorder, result = self.run_repo(repo)
        first = result["claims"][0]["checks"][0]
        self.assertEqual(first["status"], "fail")
        self.assertEqual(first["detail"], "own detail")
        self.assertEqual(first["remediation_hint"], "own hint")
        self.assertIn("curbcheck-cc02-own", recorder.started("tool_check"))

    @unittest.skipIf(os.name == "nt", "the stand-in program is a shebang script")
    def test_the_hint_is_not_copied_onto_a_fail_from_a_program_that_started(self):
        """The runner copies the file's hint only when the program cannot be started."""
        tools = self.base / "tools"
        tools.mkdir()
        program = tools / "curbcheck-cc02-plain"
        program.write_text(
            "#!/usr/bin/env python3\n"
            "import json\n"
            "print(json.dumps({'status': 'fail', 'detail': 'plain detail'}))\n",
            encoding="utf-8",
        )
        program.chmod(program.stat().st_mode | stat.S_IXUSR)
        repo = self._repo("curbcheck-cc02-plain")
        with patch.dict(os.environ, {"PATH": str(tools) + os.pathsep + os.environ["PATH"]}):
            _code, _stdout, _stderr, recorder, result = self.run_repo(repo)
        first = result["claims"][0]["checks"][0]
        self.assertEqual(first["status"], "fail")
        self.assertEqual(first["detail"], "plain detail")
        self.assertNotIn("remediation_hint", first)
        self.assertIn("curbcheck-cc02-plain", recorder.started("tool_check"))

    def test_a_shipped_row_with_no_hint_gains_none(self):
        """Guard: `fresh` is shipped, its command is not installed, and no hint is invented."""
        repo = _make_repo(self.base)
        claim = build_claim(
            claim_id="claim-fresh",
            requirement={"id": "CRA-ANNEX-VII-RISK", "namespace": "RISE/Example", "pack_id": "example"},
            source="documents",
            args={"path": "docs/a.md"},
            checks=[{"check": "fresh", "args": {"path": "docs/a.md", "max_age_days": 2}}],
            severity="high",
            description="The file is the reviewed evidence.",
        )
        row = run_claim(repo, claim)["checks"][0]
        self.assertEqual(row["status"], "fail")
        self.assertIn("unavailable", row["detail"])
        self.assertNotIn("remediation_hint", row)

    @unittest.skipIf(os.name == "nt", "Windows also searches the current directory")
    def test_a_program_of_that_name_inside_the_repository_is_not_started(self):
        repo = self._repo("curbcheck-cc02-local")
        marker = repo / "started.txt"
        program = repo / "curbcheck-cc02-local"
        program.write_text(
            "#!/usr/bin/env python3\n"
            "from pathlib import Path\n"
            f"Path({str(marker)!r}).write_text('started')\n"
            "print('{\"status\": \"pass\"}')\n",
            encoding="utf-8",
        )
        program.chmod(program.stat().st_mode | stat.S_IXUSR)
        done = _module(["--repo", ".", "-o", str(self.out)], cwd=repo)
        self.assertTrue(self.out.is_file(), done.stdout + done.stderr)
        result = json.loads(self.out.read_text(encoding="utf-8"))
        first = result["claims"][0]["checks"][0]
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertFalse(marker.exists(), "the program inside the repository was started")
        self.assertEqual(first["status"], "fail")
        self.assertIn("unavailable", first["detail"])
        self.assertEqual(first["remediation_hint"], HINT)


class AddCheckTest(_RepoCase):
    """CC-02 "Writer": `curbcheck --add-check <descriptor.json> --repo <product-repo>`."""

    def _descriptor(self, document: dict | None = None, name: str = "descriptor.json") -> Path:
        path = self.base / name
        _write_json(path, document if document is not None else _description())
        return path

    def _add(self, repo: Path, descriptor: Path) -> tuple[int, str, str, _Recorder]:
        recorder = _Recorder()
        with patch("subprocess.run", side_effect=recorder):
            code, stdout, stderr = _cli(["--add-check", str(descriptor), "--repo", str(repo)])
        return code, stdout, stderr, recorder

    def _config(self, repo: Path) -> dict:
        return json.loads((repo / "curbpack.json").read_text(encoding="utf-8"))

    def test_a_valid_descriptor_is_copied_and_listed_and_nothing_runs(self):
        repo = _make_repo(self.base)
        before = (repo / "curbpack.json").read_bytes()
        self.assertNotIn("format_version", self._config(repo))
        code, stdout, stderr, recorder = self._add(repo, self._descriptor())
        self.assertNotEqual(code, 0)
        self.assertIn("must be updated", stdout + stderr)
        self.assertEqual((repo / "curbpack.json").read_bytes(), before)
        self.assertFalse((repo / "check_configs" / "docs_exist.json").is_file())
        self.assertEqual(recorder.calls, [], "no program and no git is started")
        self.assertEqual(sorted(repo.rglob("run-result*.json")), [])

    def test_a_curbpack_json_with_format_version_1_keeps_it(self):
        repo = _make_repo(self.base)
        config = self._config(repo)
        config["format_version"] = 1
        _write_json(repo / "curbpack.json", config)
        code, _stdout, stderr, _recorder = self._add(repo, self._descriptor())
        after = self._config(repo)
        self.assertEqual((code, stderr), (0, ""))
        self.assertEqual(after["format_version"], 1)
        self.assertEqual({k: v for k, v in after.items() if k != "check_configs"}, config)

    def test_the_same_id_replaces_the_file_and_keeps_its_place(self):
        repo = _make_repo(self.base)
        config = self._config(repo)
        config["format_version"] = 1
        _write_json(repo / "curbpack.json", config)
        for check_id, hint in (("first_check", "first hint"), ("second_check", "second hint")):
            description = _description(check_id, remediation_hint=hint)
            self.assertEqual(self._add(repo, self._descriptor(description, f"{check_id}.json"))[0], 0)
        newer = _description("first_check", remediation_hint="changed hint")
        code, _stdout, _stderr, _recorder = self._add(repo, self._descriptor(newer, "newer.json"))
        self.assertEqual(code, 0)
        self.assertEqual(
            self._config(repo)["check_configs"],
            ["check_configs/first_check.json", "check_configs/second_check.json"],
        )
        saved = json.loads((repo / "check_configs" / "first_check.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["remediation_hint"], "changed hint")

    def test_a_shipped_id_is_refused_and_the_repository_is_unchanged(self):
        for shipped in ("exist", "git_fresh"):
            with self.subTest(shipped):
                repo = _make_repo(self.base, name=f"shipped-{shipped}")
                before = _snapshot(repo)
                code, stdout, stderr, recorder = self._add(repo, self._descriptor(_description(shipped)))
                self.assertNotEqual(code, 0, stdout)
                self.assertNotIn("unrecognized arguments", stderr)
                self.assertEqual(_snapshot(repo), before)
                self.assertFalse((repo / "check_configs").exists())
                self.assertEqual(recorder.calls, [])

    def test_a_descriptor_that_is_not_the_format_is_refused_and_the_repository_is_unchanged(self):
        cases = {
            "version 2": _description(format_version=2),
            "version missing": _description(format_version=_DROP),
            "extra key": _description(script="x"),
            "key missing": _description(args_schema=_DROP),
            "command with a slash": _description(command="bin/curbcheck-exist"),
            "command with a space": _description(command="curbcheck-exist now"),
            "empty hint": _description(remediation_hint=""),
        }
        for index, (case, document) in enumerate(cases.items()):
            with self.subTest(case):
                repo = _make_repo(self.base, name=f"bad-{index}")
                before = _snapshot(repo)
                code, stdout, stderr, recorder = self._add(repo, self._descriptor(document))
                self.assertNotEqual(code, 0, stdout)
                self.assertNotIn("unrecognized arguments", stderr)
                self.assertEqual(_snapshot(repo), before)
                self.assertEqual(recorder.calls, [])

    def test_the_flag_is_in_the_usage_text(self):
        _code, stdout, _stderr = _cli(["-h"])
        self.assertIn("--add-check", stdout)

    def test_python_dash_m_checks_accepts_the_same_flag_and_the_added_check_then_runs(self):
        repo = _make_repo(self.base)
        config = self._config(repo)
        config["format_version"] = 1
        _write_json(repo / "curbpack.json", config)
        _write_claim(repo, [{"check": "docs_exist", "args": {"paths": ["docs/a.md"]}}])
        added = _module(["--add-check", str(self._descriptor()), "--repo", str(repo)])
        self.assertEqual(added.returncode, 0, added.stderr)
        self.assertEqual(self._config(repo)["check_configs"], ["check_configs/docs_exist.json"])
        ran = _module(["--repo", str(repo), "-o", str(self.out)])
        self.assertTrue(self.out.is_file(), ran.stdout + ran.stderr)
        result = json.loads(self.out.read_text(encoding="utf-8"))
        self.assertEqual(ran.returncode, 0, ran.stdout + ran.stderr)
        self.assertEqual(result["claims"][0]["checks"][0]["status"], "pass")


class LookupRulesTest(_RepoCase):
    """CC-02 "Rules that stay"."""

    def test_a_listed_id_does_not_replace_a_shipped_id(self):
        repo = _make_repo(self.base)
        _list_description(repo, _description("exist", "curbcheck-cc02-not-installed"))
        _write_claim(repo, [{"check": "exist", "args": {"paths": ["docs/a.md"]}}])
        code, stdout, _stderr, recorder, result = self.run_repo(repo)
        self.assertEqual(code, 0, stdout)
        self.assertEqual(result["claims"][0]["checks"][0]["status"], "pass")
        self.assertIn("curbcheck-exist", recorder.started("exist"))
        self.assertNotIn("curbcheck-cc02-not-installed", recorder.started("exist"))

    def test_for_a_repeated_listed_id_the_first_listed_file_wins(self):
        repo = _make_repo(self.base)
        _list_description(repo, _description("dup_check"), "check_configs/one.json")
        _list_description(repo, _description("dup_check", "curbcheck-cc02-not-installed"), "check_configs/two.json")
        _write_claim(repo, [{"check": "dup_check", "args": {"paths": ["docs/a.md"]}}])
        code, stdout, _stderr, recorder, result = self.run_repo(repo)
        self.assertEqual(code, 0, stdout)
        self.assertEqual(result["claims"][0]["checks"][0]["status"], "pass")
        self.assertIn("curbcheck-exist", recorder.started("dup_check"))

    def test_an_id_in_neither_place_is_fail_with_the_unknown_type_detail_and_no_program(self):
        """Guard, not RED: today's answer through `run_claim`, and it stays.

        A Claim file that names such an id stops at load, and that also stays. This guard cannot see a lookup
        regression in the repository run.
        """
        repo = _make_repo(self.base)
        _list_description(repo, _description())
        claim = build_claim(
            claim_id="claim-unknown",
            requirement={"id": "CRA-ANNEX-VII-RISK", "namespace": "RISE/Example", "pack_id": "example"},
            source="documents",
            args={"path": "docs/a.md"},
            checks=[{"check": "exist", "args": {"paths": ["docs/a.md"]}}],
            severity="high",
            description="The file is the reviewed evidence.",
        )
        claim["checks"] = [{"check": "no_such_check", "args": {"paths": ["docs/a.md"]}}]
        recorder = _Recorder()
        with patch("subprocess.run", side_effect=recorder):
            row = run_claim(repo, claim)["checks"][0]
        self.assertEqual(row["status"], "fail")
        self.assertIn("unknown check type", row["detail"])
        self.assertIn("no_such_check", row["detail"])
        self.assertEqual(recorder.check_programs, [])


if __name__ == "__main__":
    unittest.main()
