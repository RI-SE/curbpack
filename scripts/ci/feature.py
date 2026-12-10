#!/usr/bin/env python3
"""Start a feature branch from an updated local default branch.

Usage: make feature add_x_field

The tree must be clean. The command fetches origin, checks out the default
branch, rebases it onto origin, then creates <github-login>/add_x_field and
switches to that branch. An existing branch name is left untouched.
"""

from __future__ import annotations

import re
import subprocess
import sys

import pr


def run(command: list[str]) -> int:
    print("+ " + " ".join(command), flush=True)
    return subprocess.run(command, cwd=pr.ROOT).returncode


def github_login() -> str:
    result = subprocess.run(
        ["gh", "api", "user", "--jq", ".login"],
        cwd=pr.ROOT,
        text=True,
        capture_output=True,
    )
    login = result.stdout.strip()
    if result.returncode != 0 or not login:
        detail = (result.stderr or result.stdout).strip()
        pr.fail("Could not read the GitHub login.\n" + detail)
    return login


def feature_name(argv: list[str]) -> str:
    if len(argv) != 2 or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", argv[1]):
        pr.fail("Usage: make feature add_x_field")
    return argv[1]


def main() -> int:
    name = feature_name(sys.argv)
    pr.require_clean()
    base = pr.default_branch()
    login = github_login()
    branch = f"{login}/{name}"
    if branch == base or name == base:
        pr.fail(f"Refusing to use {branch} as a feature branch.")
    exists = pr.git("show-ref", "--verify", "--quiet", f"refs/heads/{branch}", check=False)
    if exists.returncode == 0:
        pr.fail(f"{branch} already exists.")

    if run(["git", "fetch", "origin"]) != 0:
        return 1
    if run(["git", "switch", base]) != 0:
        return 1
    if run(["git", "rebase", f"origin/{base}"]) != 0:
        print(f"Rebase onto origin/{base} stopped. The feature branch was not created.", flush=True)
        return 1
    return run(["git", "switch", "-c", branch])


if __name__ == "__main__":
    raise SystemExit(main())
