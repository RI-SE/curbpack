# REL-01 — Show the release we came from, and the latest notes

## Summary

- **Story:** `docs/agile/epics/done/20-release-check/stories/done/REL-01-show-next-release.md`
- **Goal:** A start whose `installation.status` is not `OK` shows the reinstall sentence. The next-day curbcheck notice is evidenced.
- **Scope / exclusions:** Follow-up after the maintainer lock 2026-12-20. Locked REL-01 tests stay unchanged. Next-day stamp already works and is recorded as already present if the new observation passes.
- **Baseline:** `python3 -m unittest tests.test_rel03_studio_file tests.test_installers tests.test_rel01_release_notice tests.test_rel01_source_and_curbcheck tests.test_rel02_update_dialog tests.test_rel02_update_process tests.test_rel02_curbcheck_no_install` — Ran 69 tests in 31.166s, OK. Next-day diagnostic 2026-12-20: stamp `2026-12-19` caused the notice and a new fixture request.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | APPROVED |
| Approved by | Maintainer, 2026-12-20. Locked `installation.status` and instructed implementation of the remaining EP-20 work. |
| Current task | None. REL-01 follow-up Task 1 is verified. |
| Last completed task | Task 1 — reinstall sentence and next-day stamp |
| Last verified tests | `python3 -m unittest tests.test_rel01_installation_status tests.test_rel01_next_day_stamp tests.test_rel01_release_notice tests.test_rel01_source_and_curbcheck tests.test_rel02_update_dialog tests.test_rel02_update_process tests.test_rel02_curbcheck_no_install tests.test_rel03_studio_file tests.test_rel03_installation_status tests.test_installers`: Ran 78 tests in 33.205s, OK. `make test`: Summary: 962 PASS, 0 FAIL. |
| Last checkpoint commit | 92c07b60da03160bf817d63e43a6209902ff4ed2 |
| RED commit | 4a523e42e5268617771db2fe5377caa690c3fbd3 |
| Locked tests | tests/test_rel01_installation_status.py |
| Test model | Grok |
| Code model | Grok |
| Planted fault | Changed the reinstall check from not OK to equal OK. `python3 -m unittest tests.test_rel01_installation_status.Rel01InstallationStatusTest.test_rel01_r11_status_not_ok_asks_for_reinstall -v` — FAILED, reinstall sentence not found. Restored the not-OK check. |
| Requirements | REL-01 R8 next-day and R11. No `docs/req/` document. |
| Packs v2 | Not applicable. |
| Blockers | None |
| **Exact next action** | No further REL-01 implementation step remains. The 2026-12-19 record stays in `impl/REL-01.md`. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| REL-R08 | REL-01 R8 | Next-day stamp: yesterday's `curbcheck-release-day` repeats the notice. | Already present: `tests/test_rel01_next_day_stamp.py` |
| REL-R11 | REL-01 R11 | Status not `OK` shows the reinstall sentence and no [UPDATE]. | VERIFIED |

## Tasks

### Task 0 — record the locked status field

**Inputs / contracts:** EP-20, REL-01, maintainer lock 2026-12-20.
**Change files:** this plan.
**Acceptance / stop:** lock recorded.

- [x] Status lock recorded.

### Task 1 — reinstall sentence and next-day stamp

**Requirements:** REL-R08, REL-R11
**Files:** `app/server.py`, `common/releases.py`, `tests/test_rel01_installation_status.py`, `tests/test_rel01_next_day_stamp.py`. Locked REL-01 paths stay unchanged. Starts after REL-03 Task 1, so `load_user_studio` accepts `installation.status`. A missing `status` remains an installed start, matching the locked REL-01 fixtures.
**Test first:** `python3 -m unittest tests.test_rel01_installation_status`. R11 is an installed packaged start: patch `common.paths.running_program()`, use the fixture release endpoint, call `serve()`, and read `/project`. Also call `load_user_studio` so a start that loads the user file accepts `installation.status`. Expected RED: status `updating to newer-U` does not show the reinstall sentence, still offers [UPDATE], or treats the tag as a consistent installation. The observable for that last clause is the reinstall sentence and no [UPDATE]. Cover a start with no newer release and a start with `releases.check_for_updates` `false`. A missing `status` and status `OK` do not show the reinstall sentence. Next-day: `python3 -m unittest tests.test_rel01_next_day_stamp` isolates `HOME`, uses the fixture endpoint, and writes yesterday into that temporary `~/.curbpack/curbcheck-release-day`. It asserts the three epic notice lines and a new fixture request. If that observation already passes, record already present and set that lock to `none`. Split the two outcomes if one is RED and the other already passes.
**Validation:** the new tests plus `python3 -m unittest tests.test_rel01_release_notice tests.test_rel01_source_and_curbcheck` and the 69-test baseline.
**Stop if:** a missing `status` would stop being an installed start, a status other than `OK` would still offer [UPDATE], the loader would reject `status`, or the next-day observation would require a live clock wait.

- [x] IMPL-START: REL-R08 and REL-R11. Files: `app/server.py`, `common/releases.py`, `tests/test_rel01_installation_status.py`, `tests/test_rel01_next_day_stamp.py`. Test: `python3 -m unittest tests.test_rel01_installation_status tests.test_rel01_next_day_stamp`. Test model Grok.
- [x] RED or already present
- [x] Review and lock if RED
- [x] GREEN if needed
- [x] Planted fault if locked
- [x] Review and regressions
- [x] Checkpoint and green commit

## Work log

- **2026-12-20 / Task 0:** Maintainer locked `installation.status`. Next-day diagnostic already observed the notice after a yesterday stamp. No product code.
- **2026-12-20 / Task 1 RED:** `python3 -m unittest tests.test_rel01_installation_status tests.test_rel01_next_day_stamp -v` ran 5 tests in 4.616s. Three R11 cases failed `AssertionError` because the reinstall sentence was not on `/project`. The missing-status and `OK` case passed. The next-day stamp case passed and is already present. The R11 failure is the missing reinstall sentence. Import and setup succeeded.
- **2026-12-20 / Task 1 test review:** First review Important: the `OK` and missing-status case did not require a normal installed start. Fixed before lock: those starts still name `installed-T`, still offer `[UPDATE]`, and do not say the run is not an installed release. Minors fixed: fixture wait asserted, `installed-T` required on the other R11 cases, and `check_for_updates` `false` asserts no fixture request. Rerun `python3 -m unittest tests.test_rel01_installation_status tests.test_rel01_next_day_stamp -v` ran 5 tests in 2.610s. Three R11 cases still failed because the reinstall sentence was missing. The strengthened `OK` and missing-status case passed. The next-day stamp case passed and remains already present with lock `none`. Second review found no Critical or Important issue. Remaining minors: R11 wait is synchronization, only `updating to newer-U` is used, and fixtures answer every GET.
- **2026-12-20 / Task 1 lock:** RED commit `4a523e42e5268617771db2fe5377caa690c3fbd3`. Locked path `tests/test_rel01_installation_status.py`. Next-day stamp remains already present.
- **2026-12-20 / Task 1 GREEN:** Code model Grok. A present `installation.status` other than `OK` shows the reinstall sentence and no `[UPDATE]`. Missing `status` and `OK` remain an installed start. Next-day stamp was already present. `python3 -m unittest tests.test_rel01_installation_status tests.test_rel01_next_day_stamp tests.test_rel01_release_notice tests.test_rel01_source_and_curbcheck tests.test_rel02_update_dialog tests.test_rel02_update_process tests.test_rel02_curbcheck_no_install tests.test_rel03_studio_file tests.test_rel03_installation_status tests.test_installers` — Ran 78 tests in 33.205s, OK. `make test` — Summary: 962 PASS, 0 FAIL. Planted fault: inverted the status check so `OK` was treated as reinstall. Locked test failed because the reinstall sentence was missing. Restored the not-OK check. First code review Important was the unrelated dirty `docs/agile/README.md`, left unstaged. Minors fixed: exception path keeps reinstall, status is stripped like the loader. Second review Important: a present non-string status still offered `[UPDATE]`. Fixed: any present status that is not `OK` needs reinstall, and `[UPDATE]` is refused for that start. Third review Important: a not-OK start withholds the newer tag and notes. The approved plan observable is the reinstall sentence and no `[UPDATE]`. Showing U would make REL-02 offer `[UPDATE]`. No contract change. Locked path matches `4a523e42e5268617771db2fe5377caa690c3fbd3`. Green commit `92c07b60da03160bf817d63e43a6209902ff4ed2`.
