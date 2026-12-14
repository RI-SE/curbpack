#!/usr/bin/env python3
"""Check story-plan structure, and a declared test lock.

A plan that does not name locked tests is unchanged. Closed stories stay valid.
This does not judge test quality, security, or SSDF compliance.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

FIELDS = (
    "Plan status", "Approved by", "Current task", "Last completed task",
    "Last verified tests", "Last checkpoint commit", "Requirements",
    "Packs v2", "Blockers", "Exact next action",
)
LOCK_FIELDS = ("RED commit", "Locked tests", "Test model", "Code model", "Family waiver", "Planted fault")
VALID_STATES = {"DRAFT", "APPROVED", "BLOCKED", "DONE"}
UNLOCKED = {"none", "n/a", "already present", "manual"}


def validate_plan(text: str, phase: str) -> list[str]:
    errors: list[str] = []
    sections = ["Summary", "Current checkpoint", "Requirements and acceptance mapping", "Tasks", "Work log"]
    positions = []
    for section in sections:
        m = re.search(rf"^## {re.escape(section)}\s*$", text, flags=re.M)
        if not m:
            errors.append(f"Missing section: ## {section}")
        else:
            positions.append(m.start())
    if len(positions) == len(sections) and positions != sorted(positions):
        errors.append("Plan sections are out of order; Summary and Current checkpoint must be at the top")
    ck = re.search(r"^## Current checkpoint\s*$(.*?)(?=^## |\Z)", text, flags=re.M | re.S)
    fields: dict[str, str] = {}
    if ck:
        for line in ck.group(1).splitlines():
            line = line.strip()
            if not (line.startswith("|") and line.endswith("|")):
                continue
            pieces = [v.strip().replace("**", "") for v in line.strip("|").split("|")]
            if len(pieces) == 2 and pieces[0] in {*FIELDS, *LOCK_FIELDS}:
                if pieces[0] in fields:
                    errors.append(f"Duplicate checkpoint field: {pieces[0]}")
                fields[pieces[0]] = pieces[1]
        for field in FIELDS:
            if not fields.get(field):
                errors.append(f"Missing/empty checkpoint field: {field}")
    status = fields.get("Plan status", "").upper()
    if status and status not in VALID_STATES:
        errors.append("Plan status must be DRAFT, APPROVED, BLOCKED, or DONE")
    if not re.search(r"^### Task [0-9]+\b", text, flags=re.M):
        errors.append("Missing numbered steps (### Task N ...)")
    if not re.search(r"^\|\s*(?:REQ-|CHK-R|[A-Z][A-Z0-9]*-R)[^\n]+\|", text, flags=re.M):
        errors.append("Requirements/acceptance mapping lacks a real requirement row")

    if phase in {"ready", "checkpoint", "done"}:
        target_status = "DONE" if phase == "done" else "APPROVED"
        if status != target_status:
            errors.append(f"Phase {phase} requires Plan status = {target_status}")
        approved = fields.get("Approved by", "").lower()
        if not approved or any(x in approved for x in ("pending", "<", "not approved", "tbd")):
            errors.append("Record explicit maintainer approval of requirements and plan")
        for field in ("Requirements", "Packs v2", "Current task", "Exact next action"):
            v = fields.get(field, "")
            if not v or "<" in v or "tbd" in v.lower() or "to be" in v.lower():
                errors.append(f"Unresolved placeholder in checkpoint: {field}")
        blockers = fields.get("Blockers", "").strip().lower()
        if blockers not in {"none", "none.", "no blockers"}:
            errors.append("Cannot build/complete with blockers; set Blockers = None or stop")
        if not re.search(r"^\|\s*(?:REQ-|CHK-R|[A-Z][A-Z0-9]*-R)[^\n]+\|", text, flags=re.M):
            errors.append("No approved derived requirements")
    if phase in {"checkpoint", "done"}:
        last = fields.get("Last completed task", "").lower()
        tests = fields.get("Last verified tests", "").lower()
        if last in {"none", "n/a", "pending"} or "<" in last:
            errors.append("Last completed task must identify a completed step")
        if tests.startswith(("not run", "pending", "tbd")) or "<" in tests:
            errors.append("Last verified tests must report actual commands and outcome (including failures)")
        log = re.search(r"^## Work log\s*$(.*)", text, flags=re.M | re.S)
        if not log or not re.search(r"^[-*] \*\*.+Task \d+", log.group(1), flags=re.M):
            errors.append("Work log needs a dated task entry with actual evidence")
        errors.extend(lock_field_errors(fields))
    if phase == "done":
        if re.search(r"^- \[ \]", text, flags=re.M):
            errors.append("Unchecked task items remain; plan cannot be DONE")
        next_action = fields.get("Exact next action", "").lower()
        if "done" not in next_action and "complete" not in next_action and "no further" not in next_action:
            errors.append("DONE plan must explicitly state no implementation step remains")
    return errors


def _token(value: str) -> str:
    return value.strip().lower().rstrip(".")


def _placeholder(value: str) -> bool:
    lowered = value.lower()
    return (not value.strip()) or "<" in value or "tbd" in lowered or "to be" in lowered


def locked_test_paths(value: str) -> tuple[list[str], list[str]]:
    paths: list[str] = []
    errors: list[str] = []
    for raw in re.split(r"[\s,]+", value.strip()):
        if not raw:
            continue
        path = Path(raw)
        if path.is_absolute() or ".." in path.parts or not re.fullmatch(r"[A-Za-z0-9_./-]+", raw):
            errors.append(f"Locked test path must stay inside the repository: {raw}")
            continue
        paths.append(raw)
    return paths, errors


def lock_field_errors(fields: dict[str, str]) -> list[str]:
    """Apply only when the plan names locked tests.

    Closed stories that predate the lock have no such row. They stay valid.
    """
    if "Locked tests" not in fields:
        return []
    locked = fields.get("Locked tests", "")
    if _token(locked) in UNLOCKED:
        return []
    errors: list[str] = []
    if _placeholder(locked):
        errors.append("Unresolved placeholder in checkpoint: Locked tests")
        return errors
    _, path_errors = locked_test_paths(locked)
    errors.extend(path_errors)
    red = fields.get("RED commit", "")
    if not re.fullmatch(r"[0-9a-f]{40}", red.strip()):
        errors.append("RED commit must be the 40-character hash of the locked test commit")
    test_model = fields.get("Test model", "").strip()
    code_model = fields.get("Code model", "").strip()
    if (
        _placeholder(test_model)
        or _placeholder(code_model)
        or _token(test_model) in UNLOCKED
        or _token(code_model) in UNLOCKED
    ):
        errors.append("Record the test writer's model family and the code writer's model family")
    elif test_model.lower() == code_model.lower():
        waiver = fields.get("Family waiver", "")
        if _placeholder(waiver) or _token(waiver) in UNLOCKED:
            errors.append("Test model and Code model must be different families")
    planted = fields.get("Planted fault", "")
    if _placeholder(planted) or _token(planted) in UNLOCKED:
        errors.append("Planted fault must record the command and the locked-test failure")
    return errors


def git_lock_errors(root: Path, commit: str, paths: list[str]) -> list[str]:
    if not paths:
        return []
    errors: list[str] = []
    comparisons = (
        (["git", "diff", "--exit-code", commit, "--", *paths], "worktree"),
        (["git", "diff", "--exit-code", "--cached", commit, "--", *paths], "index"),
    )
    for args, label in comparisons:
        proc = subprocess.run(args, cwd=root, capture_output=True, text=True)
        if proc.returncode == 0:
            continue
        if proc.returncode == 1:
            errors.append(f"Locked tests differ from RED commit {commit} in the {label}")
            continue
        detail = (proc.stderr or proc.stdout).strip()
        errors.append(f"Cannot compare locked tests with RED commit {commit}: {detail}")
    return errors


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("story_id", help="e.g. CHK-05")
    ap.add_argument("--phase", choices=("draft", "ready", "checkpoint", "done"), default="draft")
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = ap.parse_args()
    if not re.fullmatch(r"[A-Z][A-Z0-9]*-[0-9]{2,3}", args.story_id):
        ap.error("story_id must be a canonical story ID such as CHK-05")
    if args.phase == "done":
        path = args.root / "impl" / (args.story_id + ".md")
        missing = (
            f"ERROR: DONE plan must be at {path}. "
            f"Move it from plan/{args.story_id}.md when the story is closed."
        )
    else:
        path = args.root / "plan" / (args.story_id + ".md")
        missing = f"ERROR: Missing canonical plan: {path}"
    if not path.is_file():
        print(missing, file=sys.stderr)
        return 1
    text = path.read_text(encoding="utf-8")
    problems = validate_plan(text, args.phase)
    locked_note = "structural contract only; actual test/security evidence is not verified"
    if args.phase in {"checkpoint", "done"} and not problems:
        fields: dict[str, str] = {}
        ck = re.search(r"^## Current checkpoint\s*$(.*?)(?=^## |\Z)", text, flags=re.M | re.S)
        if ck:
            for line in ck.group(1).splitlines():
                line = line.strip()
                if not (line.startswith("|") and line.endswith("|")):
                    continue
                pieces = [v.strip().replace("**", "") for v in line.strip("|").split("|")]
                if len(pieces) == 2 and pieces[0] in {*FIELDS, *LOCK_FIELDS}:
                    fields[pieces[0]] = pieces[1]
        locked = fields.get("Locked tests", "")
        if "Locked tests" in fields and _token(locked) not in UNLOCKED:
            paths, _ = locked_test_paths(locked)
            problems.extend(git_lock_errors(args.root, fields.get("RED commit", "").strip(), paths))
            locked_note = "locked test paths match the RED commit; test truth and security are not verified"
    for p in problems:
        print(f"ERROR: {p}", file=sys.stderr)
    if problems:
        print(f"FAIL: {path} ({len(problems)} structural issue(s))", file=sys.stderr)
        return 1
    print(f"OK: {path} ({args.phase}; {locked_note})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
