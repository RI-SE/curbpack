# REL-02 — Update dialog: [UPDATE] or [Skip]

## Summary

- **Story:** `docs/agile/epics/20-release-check/stories/REL-02-upgrade-installed.md`
- **Goal:** When a newer release is offered, Studio shows a dialog with the notes, two checkboxes, [UPDATE] and [Skip]. [UPDATE] starts a temporary copy of the Studio executable in updater mode. The SYS-05 installer script for the offered tag is fetched and available before ordinary Studio exits. That copy waits until ordinary Studio has exited, runs that already available script with the explicit offered tag, and starts the new Studio. A successful SYS-05 run writes `installation.tag` and `installation.published_at`. A failed install is shown by that updater, including when Studio can no longer start. Changing `Include pre-releases` rechecks which release may be offered. CLI `curbcheck` never installs.
- **Scope / exclusions:** EP-20 locked decisions 2026-12-19, including the later same-day updater, prerelease-recheck, and failure-display decisions. Starts after REL-01. PyInstaller onefile, GitHub Releases, and the existing SYS-05 scripts stay. No workspace write. Unchecking the look-for-updates box leaves [UPDATE] and [Skip] on the current dialog. Automatic rollback, recovery from interrupted installations, and an extra permanent updater are out of scope. EP-02 is out of scope.
- **Baseline:** Not run for this story. REL-03 is implemented. REL-01 is not implemented. Read 2026-12-19: `app/__main__.py` starts the server only for Studio's own name. Unix `scripts/install/unix.sh` uses `CURBPACK_VERSION` or `latest`. Windows `scripts/install/windows.ps1` uses `CURBPACK_VERSION` or GitHub latest. `common/paths.py` `install_root()` returns `_MEIPASS` when frozen. `policies/testing.md` bars a deterministic test from calling live GitHub.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | APPROVED |
| Approved by | Maintainer LEVEL 1, 2026-12-19, after the reservation that the SYS-05 installer script is fetched and available before ordinary Studio exits. Replacement R1/R5 lock authorized 2026-12-19 after snapshot evidence and a negative control. |
| Current task | Task 1 — the dialog offers [UPDATE] and [Skip] |
| Last completed task | Task 0 — plan approved |
| Last verified tests | Replacement RED: `python3 -m unittest tests.test_rel02_update_dialog -v`: Ran 14 tests in 7.231s, FAILED (failures=12). Failures are `AssertionError: False is not true : the page has no update dialog`. |
| Last checkpoint commit | See `git log -1 -- plan/REL-02.md`. |
| RED commit | b33dd238e8413ccb8c28762a76e75137635b1061 |
| Locked tests | tests/test_rel02_update_dialog.py |
| Test model | Grok |
| Code model | Grok |
| Planted fault | n/a |
| Requirements | Story REL-02 R1–R8. No `docs/req/` document. |
| Packs v2 | Not applicable. No Pack, Requirement, Claim, signature, or run-result field. |
| Blockers | None |
| **Exact next action** | Commit the replacement Task 1 lock, then restore the dialog implementation and continue GREEN. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| REL2-R01 | REL-02 R1 | Installed start, newer release U. Dialog says an update is available, shows that update's notes, the checkbox `Look for new releases when Studio starts`, the checkbox `Include pre-releases`, [UPDATE] and [Skip]. Workspace unchanged. | DRAFT |
| REL2-R02 | REL-02 R2 | [UPDATE] starts a temporary copy of the Studio executable in updater mode with tag U, `installation.directory`, and `installation.programs`. The SYS-05 installer script for tag U is fetched and available before ordinary Studio exits. Ordinary Studio exits. The copy waits until that process has exited. The copy then runs that already available script with explicit tag U, not `latest`, `CURBPACK_INSTALL_DIR` equal to `installation.directory`, and programs equal to `installation.programs`. The copy can start that script even when the installed Studio executable can no longer start. Selected assets are checksum-verified before replacement. Success writes `installation.tag` U and that release's `published_at`, then starts the new Studio. No extra permanent updater. `curbcheck` does not install. Workspace unchanged. Tests use fixtures and simulated processes. | DRAFT |
| REL2-R03 | REL-02 R3 | Source start or path mismatch: no [UPDATE], no download, no updater copy, no restart for an update. | DRAFT |
| REL2-R04 | REL-02 R4 | Notes shown. Transport log has no `SHA256SUMS` URL for the decision to show them. | DRAFT |
| REL2-R05 | REL-02 R5 | [Skip] hides the update action for this process. The installed tag and the notes stay. Nothing written. Release settings unchanged. Next process shows the dialog again when a newer release is still offered. | DRAFT |
| REL2-R06 | REL-02 R6 | Uncheck look-for-updates: writes `check_for_updates` `false`, shows the customer sentence, keeps [UPDATE] and [Skip]. Recheck writes `true` and removes that sentence. Uncheck or recheck `Include pre-releases`: writes the setting, checks again, shows a newer allowed release's notes, or offers [OK] and does not offer [UPDATE] when none is allowed. A failed recheck says the release check did not complete and does not keep a release the new setting no longer allows. `check_for_updates` `false` does not remove the current dialog. A later start with that value `false` remains REL-01 R7. | DRAFT |
| REL2-R07 | REL-02 R7 | Installed standalone `curbcheck` warns and does not install, restart Studio, or start the updater copy. | DRAFT |
| REL2-R08 | REL-02 R8 | Failed [UPDATE] leaves the previous `installation.tag` and `published_at`. The updater copy shows the locked failure text, including when Studio can no longer start. Automated tests observe that text through `show_update_failure`. A manual step records the Windows error window, or the Unix dialog or terminal fallback. A missing asset or bad checksum replaces no installed program. A failure after a file was replaced still does not write the new tag. No automatic restore. The old tag is not treated as proof of a consistent installation. | DRAFT |

## Tasks

### Task 0 — approve this plan

**Inputs / contracts:** `docs/agile/epics/20-release-check/EPIC.md`, the REL-02 story, the REL-01 identity, `policies/testing.md`.
**Change files:** this plan and the REL-02 story. The epic records the same locked updater decisions.
**Acceptance / stop:** the maintainer approves this plan, or sends it back. No product code.

- [x] EP-20 decisions locked 2026-12-19.
- [x] Updater, prerelease-recheck, failure-display, and test completions locked 2026-12-19.
- [x] Plan checked against the story acceptance criteria.
- [x] Independent plan review, paths only, reviewer edits nothing.
- [x] One re-review after the first blocking findings.
- [x] `python3 scripts/check_story_plan.py REL-02 --phase draft` has been run. `--phase ready` only after approval, and only as the gate before Build.
- [x] Maintainer approved this plan on 2026-12-19, with the SYS-05 fetch-before-exit reservation recorded.

### Task 1 — the dialog offers [UPDATE] and [Skip]

**Requirements:** REL2-R01, REL2-R03, REL2-R04, REL2-R05, REL2-R06
**Files:** the Studio page in `app/server.py`, the user-file write for the two release settings, `tests/test_rel02_update_dialog.py`. `/` redirects to `/project` when no project is open. Tests observe `/project`. Packaged identity uses the REL-01 seam `common.paths.running_program()`. Tests set that seam. They do not build a PyInstaller binary. Tests use a fixture release. They do not call live GitHub.
**Test first:** `python3 -m unittest tests.test_rel02_update_dialog`. Expected RED: the page has no update dialog, the dialog does not say an update is available, the checkbox labels are not `Look for new releases when Studio starts` and `Include pre-releases`, the notes decision fetches `SHA256SUMS`, [Skip] writes a setting or changes a release key, [Skip] does not leave the installed tag and the notes, a later process does not show the dialog again, unchecking `Look for new releases when Studio starts` does not write `releases.check_for_updates` `false`, does not show `Studio will stop looking for new releases. To look again later, open ~/.curbpack/curbpack-studio.json and set check_for_updates to true.`, or removes [UPDATE] or [Skip], rechecking that box does not write `releases.check_for_updates` `true` or leaves that sentence, unchecking `Include pre-releases` does not write `releases.include_prerelease` `false`, rechecking it does not write `true`, changing `Include pre-releases` leaves the previous offer in place, a no-update prerelease recheck still offers [UPDATE] or does not offer [OK], a source start shows [UPDATE], downloads, restarts Studio for an update, or starts the updater copy, or a packaged path mismatch does the same. Import failures are not RED. The prerelease cases use two fixture releases: a newer prerelease U and the newest ordinary release. Unchecking `Include pre-releases` must observe the new check, not a cached U. When that ordinary release is not newer, the dialog offers [OK] and does not offer [UPDATE]. When the recheck fixture refuses, the dialog says the release check did not complete and does not keep U. Rechecking `Include pre-releases` runs the same three outcomes with `include_prerelease` `true`. Dialog notes escape `&`, `<`, and `>` the same way REL-01 escapes them on the page.
**Validation:** `python3 -m unittest tests.test_rel02_update_dialog` and `make test`.
**Stop if:** unchecking the look-for-updates box would remove [UPDATE] or [Skip] from the current dialog, a source start would offer [UPDATE], or a failed prerelease recheck would keep offering a release the new setting no longer allows.

- [x] IMPL-START: REL2-R01, REL2-R03, REL2-R04, REL2-R05, REL2-R06. Files: `app/server.py`, `app/project_selector.py`, `tests/test_rel02_update_dialog.py`. Test: `python3 -m unittest tests.test_rel02_update_dialog`. Test model Grok.
- [x] RED observed for the missing dialog.
- [x] When a new test was added: it was reviewed against the story and committed as the lock.
- [ ] Code written with locked test paths unchanged. The same model family may write the tests and the code. Test model Grok.
- [ ] One planted fault was caught by the locked test and then reverted.
- [ ] Minimal implementation and GREEN verified.
- [ ] Relevant regressions and code review complete.
- [ ] Checkpoint saved and the green commit created.

### Task 2 — [UPDATE] starts a temporary Studio copy in updater mode

**Requirements:** REL2-R02, REL2-R07, REL2-R08
**Files:** updater mode on the Studio entry in `app/__main__.py`, a small updater module under `app/` that is not installed as a second program, the REL-01 `common.paths.running_program()` seam, `tests/test_rel02_update_process.py`, and `tests/test_rel02_curbcheck_no_install.py` for R7. `make test` collects those unittest files. `make test-curbcheck` is the product curbcheck verification run; it does not by itself prove R7. Named seams, so tests do not build a PyInstaller binary and do not perform a real installation: `copy_running_studio()` copies the running executable to a temporary path; `start_updater_copy(tag, directory, programs)` starts that copy in updater mode; `fetch_sys05_installer(tag, programs)` downloads the existing SYS-05 installer for that tag from `https://github.com/RI-SE/curbpack/releases/download/<tag>/` and makes that script available to the updater copy; `wait_for_studio_exit(pid)` waits until the ordinary Studio process has exited; `run_sys05_install(tag, directory, programs)` runs the already fetched script. The installer name is `install-studio.sh` or `install-studio.ps1` when `installation.programs` includes `curbpack-studio`, otherwise `install-curbcheck.sh` or `install-curbcheck.ps1`. The fetch happens before ordinary Studio exits, so the copy can start that script even if the installation is already damaged. The run happens only after Studio has exited. The run sets `CURBPACK_VERSION` to that explicit tag, not `latest`, and `CURBPACK_INSTALL_DIR` to that directory. A successful SYS-05 run writes `installation.tag` and `installation.published_at` as REL-03 requires. The updater does not write those fields before that success. `show_update_failure(text)` presents the locked failure text; `restart_studio()` starts the installed Studio. Production copies the real running executable, fetches the SYS-05 installer for the offered tag before ordinary Studio exits, waits for the real Studio process, runs that already fetched script, and starts the installed Studio. Tests replace those seams with fixtures and simulated processes. A simulated successful installer writes the REL-03 installation fields. Tests do not call live GitHub. They do not replace programs in a real user install directory. `checks/` may import `common/`. It does not import `app`. Standalone `curbcheck` does not start updater mode.
**Test first:** `python3 -m unittest tests.test_rel02_update_process` and `python3 -m unittest tests.test_rel02_curbcheck_no_install`. Expected RED: [UPDATE] does not start a temporary Studio copy, the SYS-05 installer script for U is not fetched and available before ordinary Studio exits, ordinary Studio does not exit, the copy runs SYS-05 before the simulated Studio process has exited, SYS-05 receives `latest` instead of U, a failed install writes the new tag, a checksum failure replaces an installed program, `show_update_failure` is not called with this exact text when Studio can no longer start, the updater cannot start the already fetched script when the installed Studio executable can no longer start, or standalone `curbcheck` starts an install, restarts Studio, or starts the updater copy. Import failures are not RED.

```text
Update failed

Curbpack could not complete the update. Some program files may have been replaced.

To restore a working installation, reinstall Curbpack using the installation instructions at https://github.com/RI-SE/curbpack.

Your workspace and project files have not been modified.
```

The fetch case uses a simulated Studio process that stays alive until the test releases it. The test observes that the SYS-05 installer script for U is already available while that process is still alive, and that `run_sys05_install` has not been called. After the test releases that process, the already fetched script is run. A sleep or timeout guess is not that evidence. The success case observes explicit tag U, directory, and programs, checksum verification before replacement, then `installation.tag` U, that release's `published_at`, and `restart_studio`. The checksum-before-replace case uses a simulated installer that refuses a missing asset or a bad checksum and replaces no installed program. The failure-after-replace case uses a simulated installer that reports replacement started and then failed. The unstartable-Studio case leaves the installed Studio executable unable to start, still requires the already fetched script to be startable, and still requires `show_update_failure` with the exact text above. After GREEN, a manual acceptance step records that Windows shows that same text in a simple error window, and that Unix shows it in an available dialog or prints the same text on the terminal.
**Validation:** `make test` for the Studio cases and the R7 unittest. `make test-curbcheck` remains the product curbcheck verification run. Existing installer tests stay the SYS-05 evidence; this story does not rerun a live install. The native failure window is the manual step above.
**Stop if:** `curbcheck` would install, SYS-05 would be called with `latest`, the installer script would be fetched only after Studio has exited, the updater would replace programs before Studio has exited, a failed install would write the new tag, the step would add automatic rollback, or the step would install an extra permanent updater.

- [ ] RED observed for the missing update process.
- [ ] When a new test was added: it was reviewed against the story and committed as the lock.
- [ ] Code written with locked test paths unchanged. The same model family may write the tests and the code. Test model Grok.
- [ ] One planted fault was caught by the locked test and then reverted.
- [ ] Minimal implementation and GREEN verified.
- [ ] Relevant regressions and code review complete.
- [ ] Checkpoint saved and the green commit created.

## Work log

- **2026-12-17 / Task 0:** Drafted from EP-20 and SYS-05. No product code.
- **2026-12-18 / Task 0:** Plan showed the installer command and did not run it.
- **2026-12-19 / Task 0:** Rewritten for the locked decisions: [UPDATE] starts a separate process, failed install is not partial, [UPDATE] and [Skip] stay after uncheck. Previous review approval does not cover this draft. No product code. No tests run.
- **2026-12-19 / Task 0:** The partial-update requirement was replaced. [UPDATE] runs the existing SYS-05 scripts. Assets are checksum-verified before replacement. A failed install is reported, the new tag is not written, and Studio gives reinstall instructions. Automatic rollback is out of scope. Previous review approval does not cover this draft. No product code. No tests run.
- **2026-12-19 / Task 0:** Failure text, `published_at`, and the stale-tag rule were locked. Previous review approval does not cover this draft. No product code. No tests run.
- **2026-12-19 / Task 0:** Maintainer locked the four REL-02 completions. [UPDATE] starts a temporary copy of the Studio executable in updater mode. That copy waits until ordinary Studio has exited, runs SYS-05 with the explicit offered tag, and starts the new Studio after success. The updater shows the locked failure text even when Studio can no longer start. Changing `Include pre-releases` rechecks the offered release. Tests cover success, failure, failure after the first replaced file, unchanged tag, explicit tag, wait for Studio exit, failure display when Studio cannot start, both checkboxes, prerelease recheck, [Skip], and no install from source or CLI `curbcheck`. Tests use fixtures and simulated processes. Plan status DRAFT. No product code. No tests run.
- **2026-12-19 / Task 0:** `python3 scripts/check_story_plan.py REL-02 --phase draft` returned `OK: /Users/DanielFl/Documents/aProjects/aslak/curbpack/plan/REL-02.md (draft; structural contract only; actual test/security evidence is not verified)`. Independent plan review found blocking gaps: the dialog text and checkbox labels were unnamed; a no-update prerelease recheck did not require [UPDATE] to be gone; production did not say how installed Studio obtains the SYS-05 installer for the offered tag. Plan updated for those findings. No product code. No tests run.
- **2026-12-19 / Task 0:** Re-review found remaining Test-first gaps: the locked R6 sentence and R8 failure text were unnamed; R6 user-file writes, R3 no download and no restart, and R7 no Studio restart were missing from Expected RED. Those story Then-clauses were then written into Task 1 and Task 2. R7 is `tests/test_rel02_curbcheck_no_install.py`, collected by `make test`. No third review. `python3 scripts/check_story_plan.py REL-02 --phase draft` returned `OK: /Users/DanielFl/Documents/aProjects/aslak/curbpack/plan/REL-02.md (draft; structural contract only; actual test/security evidence is not verified)`. Plan status DRAFT. No product code. No tests run.
- **2026-12-19 / Task 0:** Maintainer LEVEL 1 approved the plan, with the reservation that the SYS-05 installer script must be fetched and available before ordinary Studio exits. That reservation was not already covered: Task 2 fetched and ran the script together, and the wait test required that `run_sys05_install` had not been called while Studio was still alive. Story R2, the epic updater flow, and Task 2 now fetch the script before Studio exits and run it only after Studio has exited. Plan status APPROVED. Implementation remains blocked by REL-03 and REL-01. No product code. No tests run.
- **2026-12-19 / Status sync:** REL-03 is implemented and closed. Implementation still waits for REL-01. Plan status remains APPROVED. No product code. No tests run.
- **2026-12-19 / Unblock:** REL-01 is closed (`impl/REL-01.md`). Blockers set to None. Task 1 starts. No product code. No tests run.
- **2026-12-19 / Task 1 RED:** `python3 -m unittest tests.test_rel02_update_dialog -v` ran 14 tests in 7.187s and failed 12. The failures are `AssertionError: False is not true : the page has no update dialog`. The failure is the missing update dialog. Import and setup succeeded. R3 source and path-mismatch already pass because those starts currently show no `[UPDATE]` and make no request. First review `0c773c7b-72cd-4d1e-ba82-8b00f30e8e52` found dialog choices asserted on the whole page, SHA256SUMS observed only on the API fixture, a later start that stayed in the same interpreter, and a mid-dialog fixture change. Those were fixed. Second review `5aa8a883-2435-45d2-9248-71d504af44ab` found a cached prerelease recheck, Skip that did not clear page-level `[UPDATE]`, and weaker failed-recheck and `[OK]` assertions. Those were fixed. Remaining: Task 1 does not import Task 2 updater seams; R3 observes that Studio still answers after the start. Tests are ready to lock. No product code.
- **2026-12-19 / Task 1 RED lock:** Commit `b33dd238e8413ccb8c28762a76e75137635b1061`. Locked path `tests/test_rel02_update_dialog.py`.
- **2026-12-19 / Task 1 GREEN stopped:** The dialog, checkboxes, [Skip], prerelease recheck, [OK], and failed recheck cases pass. `python3 -m unittest tests.test_rel02_update_dialog -v` ran 14 tests in 7.877s and failed 2. R1 and R5 Skip fail `AssertionError` because `_workspace_snapshot()` after Studio start contains `product_repos.json`, which existing `/project` writes when the workspace has no repos file. That write is not the update dialog. REL-01 snapshots only the product tree. The locked test cannot pass without editing the locked path or changing the existing `/project` write. The locked path was restored to `b33dd238e8413ccb8c28762a76e75137635b1061` after a mistaken snapshot edit. Plan status BLOCKED. Task 2 not started.
- **2026-12-19 / Task 1 replacement evidence:** Before start, the workspace contains only `product/curbpack.json` and `product/curbpack/packs/house-policy/1/pack.json`. After REL-02 `/project` start, added files are `product_repos.json` and `registered_sources.json`; nothing is removed or changed. After [Skip], those two files are unchanged. HEAD without the REL-02 dialog adds the same two files. A source start adds the same two files. The fixture now writes those two files before the before-snapshot. R1 and R5 still compare the whole workspace. Negative control: a temporary write of `rel02-dialog-write.txt` from the dialog page made corrected R1 and R5 fail `AssertionError` on the workspace snapshot. That write was restored. Review `c98b2a94-9100-4028-8a9f-6327967347f4` found no Critical or Important issue. A fixture comment was added. Replacement RED: `python3 -m unittest tests.test_rel02_update_dialog -v` ran 14 tests in 7.231s and failed 12. The failures are `AssertionError: False is not true : the page has no update dialog`. The failure is the missing update dialog. Import and setup succeeded. Tests are ready to lock. No product code in this lock.
