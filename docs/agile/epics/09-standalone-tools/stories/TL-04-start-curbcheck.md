# TL-04 — Keep curbcheck independently executable

**Status:** Updated 2026-12-11 against the code. The rows marked Already are in the code. Nothing is left in this story. This story is not authorization to change the command.

curbcheck runs without the Studio server. The Check page uses the same run.

**Epic:** [EP-09 Headless CLI interfaces](../EPIC.md)

**As a CI operator**, I want to run curbcheck without Studio, so that a run writes a result and returns an exit code.

### TL4-R01 — The command

**Already.** `scripts/bin/curbcheck` starts `python3 -m checks`. The flags are `--defaults`, `--repo`, `--packs`, `--requirements`, `-j` / `--json`, `-o` / `--out`, and `--skip`. The CLI calls `run_repository` in `checks/run.py`. `curbcheck/api.py` re-exports `run_and_write`, and `run_and_write` calls that same function. The Check page calls `run_and_write`. The CLI imports `checks` and `common`. It does not import `app` or `studio`. The process exit code is `process_exit_code`. A bad `--packs`, `--requirements`, or `--skip` value returns 2. A dirty worktree is printed as not verification of that commit. A Claim binding of `match`, `stale`, or `missing` is printed, and the Checks still run. `make package-curbcheck` builds the packaged binary. `make test-curbcheck` runs `tests/check/run.sh`. This story adds no Make target and no second server.

**Still.** Nothing.

Waiting on VL-04 is no longer relevant. The binding lines are already printed. A second Check HTTP server is no longer relevant. A new Make target is no longer relevant.
