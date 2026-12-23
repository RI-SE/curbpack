# REL-03 — The user file holds the installation and the release settings

## Summary

- **Story:** `docs/agile/epics/done/20-release-check/stories/done/REL-03-release-settings.md`
- **Goal:** A successful install writes `installation.status` `OK` with the other installation fields. The loader accepts that field.
- **Scope / exclusions:** Follow-up after the maintainer locked `installation.status` on 2026-12-20. REL-03 writes the field. REL-02 writes `updating to <tag>` before replacement. REL-01 shows the reinstall sentence when status is not `OK`. Locked REL-03 tests stay unchanged. No Packs v2 field.
- **Baseline:** `python3 -m unittest tests.test_rel03_studio_file tests.test_installers tests.test_rel01_release_notice tests.test_rel01_source_and_curbcheck tests.test_rel02_update_dialog tests.test_rel02_update_process tests.test_rel02_curbcheck_no_install` — Ran 69 tests in 31.166s, OK.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | APPROVED |
| Approved by | Maintainer, 2026-12-20. Locked installation.status values OK and updating to the target tag, and instructed implementation of the remaining EP-20 work. |
| Current task | None. REL-03 follow-up Task 1 is verified. |
| Last completed task | Task 1 — a successful install writes status OK |
| Last verified tests | `python3 -m unittest tests.test_rel03_installation_status tests.test_rel03_studio_file tests.test_installers`: Ran 36 tests in 7.259s, OK. `make test`: Summary: 957 PASS, 0 FAIL. |
| Last checkpoint commit | b04f783b47b2bf3697fbabe1f36b40b036041356 |
| RED commit | decbb383853af899722c9870f8eb5fad580ea132 |
| Locked tests | tests/test_rel03_installation_status.py |
| Test model | Grok |
| Code model | Grok |
| Planted fault | Changed the existing-file Unix write from `OK` to `BAD`. `python3 -m unittest tests.test_rel03_installation_status.Rel03InstallationStatusTest.test_rel3_r05_successful_install_writes_status_ok -v` — FAILED, `AssertionError: 'BAD' != 'OK'`. Restored `OK`. |
| Requirements | REL3-R05 status `OK`. No `docs/req/` document. |
| Packs v2 | Not applicable. User-file installation metadata only. |
| Blockers | None |
| **Exact next action** | No further REL-03 implementation step remains. The 2026-12-19 record stays in `impl/REL-03.md`. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| REL3-R05 | REL-03 R5 | Successful install writes `installation.status` `OK`. Loader accepts `status`. | VERIFIED |
| REL3-R06 | REL-03 R6 | Checksum failure leaves the user file unchanged. Failure after replacement leaves the old tag. Status after replacement is REL-02. | Existing locked tests |

## Tasks

### Task 0 — record the locked status field

**Inputs / contracts:** EP-20, REL-03, maintainer lock 2026-12-20.
**Change files:** this plan and the story contracts already updated.
**Acceptance / stop:** maintainer lock recorded. No product code in Task 0.

- [x] Status field, values, and reinstall sentence locked 2026-12-20.
- [x] Baseline 69 tests OK.

### Task 1 — a successful install writes status OK

**Requirements:** REL3-R05
**Files:** `discovery/studio.py`, `scripts/install/unix.sh`, `scripts/install/windows.ps1`, `tests/test_rel03_installation_status.py`. Locked `tests/test_rel03_studio_file.py` and `tests/test_installers.py` stay unchanged. The Unix writer covers both an existing user file and a first install with no user file.
**Test first:** `python3 -m unittest tests.test_rel03_installation_status`. Expected RED: a successful install does not write `installation.status` `OK`, the loader rejects `installation.status`, a missing `status` no longer loads, `updating to` the target tag is rejected, or a settings save drops `installation.status`.
**Validation:** `python3 -m unittest tests.test_rel03_installation_status tests.test_rel03_studio_file tests.test_installers` and the 69-test baseline command. If PowerShell does not start, record Windows installer status as not exercised.
**Stop if:** a successful install would omit `OK`, a missing `status` would fail load, a settings save would drop `status`, or a checksum failure would rewrite the user file.

- [x] IMPL-START: REL3-R05 status OK. Files: `discovery/studio.py`, `scripts/install/unix.sh`, `scripts/install/windows.ps1`, `tests/test_rel03_installation_status.py`. Test: `python3 -m unittest tests.test_rel03_installation_status`. Test model Grok.
- [x] RED observed
- [x] Test reviewed and locked
- [x] GREEN with locked paths unchanged
- [x] Planted fault caught
- [x] Review and regressions
- [x] Checkpoint and green commit

## Work log

- **2026-12-20 / Task 0:** Maintainer locked `installation.status`. Baseline command above ran 69 tests in 31.166s, OK. No product code.
- **2026-12-20 / Task 1 RED:** `python3 -m unittest tests.test_rel03_installation_status -v` ran 4 tests in 0.665s and failed 4. Successful installs failed `AssertionError: 'status' not found`. The loader and settings save failed `ModelError: curbpack-studio.json: field installation.status: expected one of ['tag', 'published_at', 'directory', 'programs']`. The failure is the missing `installation.status` field. Import and setup succeeded. First review found no Critical or Important issue. Minors fixed: docstring, temp cleanup, `assertIn("status")`, and load bytes unchanged.
- **2026-12-20 / Task 1 lock:** RED commit `decbb383853af899722c9870f8eb5fad580ea132`. Locked path `tests/test_rel03_installation_status.py`.
- **2026-12-20 / Task 1 GREEN:** Code model Grok. The loader accepts `installation.status` and does not invent a missing value. A successful Unix install writes `OK`. Windows installer source writes `OK`; PowerShell was not run. `python3 -m unittest tests.test_rel03_installation_status tests.test_rel03_studio_file tests.test_installers` — Ran 36 tests in 7.259s, OK. `make test` — Summary: 957 PASS, 0 FAIL. Planted fault: existing-file Unix status `BAD`. Locked test failed `AssertionError: 'BAD' != 'OK'`. Restored `OK`. Code review found no Critical or Important issue. Locked path matches `decbb383853af899722c9870f8eb5fad580ea132`. Green commit `b04f783b47b2bf3697fbabe1f36b40b036041356`.
