#!/usr/bin/env python3
"""Run the local PR gate, then ask before pushing.

The tree must be clean. Origin is fetched first. The default branch must
still be the branch point; new commits there stop the command before the
tests. `make test` and `make quality-check` have to pass.
The quality comparison is the commits on this branch against the merge-base
of the remote default branch, so a clean tree still shows a regression.
A worsening is printed and does not block the question.
Push happens only after an explicit yes. A yes then checks out the local
default branch and ends by printing the GitHub compare URL. The command
does not call gh.

Native packaging stays on `make cicd`.
"""

from __future__ import annotations

import subprocess
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from report import status_token


ROOT = Path(__file__).resolve().parents[2]
WIDTH = 46


def git(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=check,
    )


def run_streaming(command: list[str]) -> tuple[int, str]:
    """Print the command as it runs. Keep the last Summary line."""
    print(f"+ {' '.join(command)}", flush=True)
    process = subprocess.Popen(
        command,
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    summary = ""
    assert process.stdout is not None
    for line in process.stdout:
        print(line, end="", flush=True)
        if line.startswith("Summary:"):
            summary = line.strip()
    return process.wait(), summary


def note_token() -> str:
    if sys.stdout.isatty():
        return "\033[33m[NOTE]\033[0m"
    return "[NOTE]"


def row(name: str, token: str, detail: str = "") -> str:
    dots = "." * max(3, WIDTH - len(name))
    suffix = f"  {detail}" if detail else ""
    return f"{name} {dots} {token}{suffix}"


def fail(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def require_clean() -> None:
    status = git("status", "--porcelain", check=False)
    if status.returncode != 0:
        fail(status.stderr.strip() or "git status failed")
    if status.stdout.strip():
        fail("Working tree is dirty. Commit or stash first.\n" + status.stdout.rstrip())


def branch_name() -> str:
    name = git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    if name == "HEAD":
        fail("Detached HEAD. Check out a branch before make pr.")
    return name


def default_branch() -> str:
    symbolic = git("symbolic-ref", "--quiet", "refs/remotes/origin/HEAD", check=False)
    if symbolic.returncode == 0:
        ref = symbolic.stdout.strip()
        prefix = "refs/remotes/origin/"
        if ref.startswith(prefix):
            return ref[len(prefix):]
    for name in ("main", "master"):
        if git("rev-parse", "--verify", "--quiet", f"origin/{name}", check=False).returncode == 0:
            return name
    fail("No origin default branch. Fetch origin, then run make pr again.")
    return ""


def fetch_origin() -> None:
    print("+ git fetch origin", flush=True)
    fetched = subprocess.run(["git", "fetch", "origin"], cwd=ROOT)
    if fetched.returncode != 0:
        raise SystemExit(fetched.returncode)


def require_base_still(base_name: str) -> str:
    """PASS when this branch contains origin's default branch. Otherwise stop."""
    remote = f"origin/{base_name}"
    count = int(git("rev-list", "--count", f"HEAD..{remote}").stdout.strip() or "0")
    if count == 0:
        short = git("rev-parse", "--short", remote).stdout.strip()
        return row(remote, status_token(True), f"unchanged at {short}")
    listed = git("log", "--oneline", f"HEAD..{remote}").stdout.rstrip()
    print(row(remote, status_token(False), f"{count} commits since this branch"), flush=True)
    print(listed, flush=True)
    print(f"Rebase onto {remote}, then run make pr again.", flush=True)
    print("Stopped before push.", flush=True)
    raise SystemExit(1)


def commits_since(base: str) -> list[str]:
    log = git("log", "--format=%s", f"{base}..HEAD")
    return [line for line in log.stdout.splitlines() if line.strip()]


def quality_diff(base: str) -> tuple[str, str]:
    """Report text and a short worse/improved detail. Exit 0 is the tool's contract."""
    completed = subprocess.run(
        [sys.executable, "scripts/ci/checks/diff_quality.py", "--base", base],
        cwd=ROOT,
        text=True,
        capture_output=True,
    )
    if completed.returncode != 0:
        fail(completed.stderr.strip() or "quality-diff failed")
    text = completed.stdout.rstrip()
    detail = "no limit crossed"
    for line in text.splitlines():
        if line.startswith("worse "):
            detail = line
    return text, detail


def confirm_push(base_name: str) -> bool:
    """Ask on a terminal. Enter, or anything other than yes, leaves the branch unpushed."""
    if not sys.stdin.isatty():
        print("No terminal, so nothing was pushed.", flush=True)
        return False
    print(f"Push this branch to origin/{base_name}? [y/N] ", end="", flush=True)
    answer = input().strip().lower()
    return answer in {"y", "yes"}


def github_repo(remote: str) -> tuple[str, str] | None:
    """owner, name from a GitHub origin URL. Other hosts return None."""
    text = remote.strip()
    if text.endswith(".git"):
        text = text[:-4]
    path = ""
    marker = "git@github.com:"
    if marker in text:
        path = text.split(marker, 1)[1]
    else:
        for prefix in ("https://github.com/", "ssh://git@github.com/", "git://github.com/"):
            if text.startswith(prefix):
                path = text[len(prefix):]
                break
    owner, _, name = path.partition("/")
    if not owner or not name or "/" in name:
        return None
    return owner, name


def pull_request_url(remote: str, base: str, branch: str, title: str, body: str) -> str:
    """Compare URL with the title and body filled in. Empty when origin is not GitHub."""
    repo = github_repo(remote)
    if repo is None:
        return ""
    owner, name = repo
    query = urllib.parse.urlencode({"expand": "1", "title": title, "body": body})
    head = urllib.parse.quote(branch, safe="")
    base_name = urllib.parse.quote(base, safe="")
    return f"https://github.com/{owner}/{name}/compare/{base_name}...{head}?{query}"


def pull_request_text(base_name: str, branch: str, subjects: list[str], diff_detail: str) -> tuple[str, str]:
    title = subjects[0] if len(subjects) == 1 else branch.split("/")[-1].replace("_", " ").replace("-", " ")
    bullets = "\n".join(f"- {subject}" for subject in subjects)
    body = (
        "## Summary\n"
        f"{bullets}\n\n"
        "## Test plan\n"
        "- [x] make test\n"
        "- [x] make quality-check\n"
        f"- Quality compared with origin/{base_name}: {diff_detail}\n"
    )
    return title, body


def main() -> int:
    require_clean()
    branch = branch_name()
    base_name = default_branch()
    if branch == base_name:
        fail(f"Refusing to push {branch} into itself.")
    fetch_origin()
    results = [require_base_still(base_name)]
    print(results[0], flush=True)
    print(flush=True)
    merge_base = git("merge-base", "HEAD", f"origin/{base_name}", check=False)
    if merge_base.returncode != 0:
        fail(merge_base.stderr.strip() or f"No merge-base with origin/{base_name}.")
    base = merge_base.stdout.strip()
    subjects = commits_since(base)
    if not subjects:
        fail(f"No commits on {branch} ahead of origin/{base_name}.")

    for label, target in (("make test", "test"), ("make quality-check", "quality-check")):
        code, summary = run_streaming(["make", target])
        token = status_token(code == 0)
        detail = summary.removeprefix("Summary:").strip()
        results.append(row(label, token, detail))
        print(results[-1], flush=True)
        print(flush=True)
        if code != 0:
            print("\n".join(results), flush=True)
            print("Stopped before push.", flush=True)
            return 1

    print(f"quality-diff against origin/{base_name} ({base[:12]})", flush=True)
    report, detail = quality_diff(base)
    print(report, flush=True)
    print(flush=True)
    token = note_token() if detail.startswith("worse ") and not detail.startswith("worse 0,") else status_token(True)
    results.append(row(f"quality-diff vs origin/{base_name}", token, detail))

    print("\n".join(results), flush=True)
    print(flush=True)
    require_clean()
    fetch_origin()
    print(require_base_still(base_name), flush=True)
    print(flush=True)
    if not confirm_push(base_name):
        print("Stopped before push.", flush=True)
        return 0

    print("+ git push -u origin HEAD", flush=True)
    pushed = subprocess.run(["git", "push", "-u", "origin", "HEAD"], cwd=ROOT)
    if pushed.returncode != 0:
        return pushed.returncode
    title, body = pull_request_text(base_name, branch, subjects, detail)
    remote = git("remote", "get-url", "origin").stdout.strip()
    url = pull_request_url(remote, base_name, branch, title, body)
    print(f"+ git switch {base_name}", flush=True)
    switched = subprocess.run(["git", "switch", base_name], cwd=ROOT)
    if url:
        print(url, flush=True)
    else:
        print("Pushed. Origin is not GitHub, so no pull-request URL was printed.", flush=True)
    return switched.returncode


if __name__ == "__main__":
    raise SystemExit(main())
