# REL-03 — The user file holds the installation and the release settings

## Summary

- **Story:** `docs/agile/epics/20-release-check/stories/done/REL-03-release-settings.md`
- **Goal:** A successful install writes `installation.status` `OK` with the other installation fields. The loader accepts that field.
- **Scope / exclusions:** Follow-up after the maintainer locked `installation.status` on 2026-12-20. REL-03 writes the field. REL-02 writes `updating to <tag>` before replacement. REL-01 shows the reinstall sentence when status is not `OK`. Locked REL-03 tests stay unchanged. No Packs v2 field.
- **Baseline:** `python3 -m unittest tests.test_rel03_studio_file tests.test_installers tests.test_rel01_release_notice tests.test_rel01_source_and_curbcheck tests.test_rel02_update_dialog tests.test_rel02_update_process tests.test_rel02_curbcheck_no_install` — Ran 69 tests in 31.166s, OK.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | APPROVED |
| Approved by | Maintainer, 2026-12-20. Locked installation.status values OK and updating to the target tag, and instructed implementation of the remaining EP-20 work. |
| Current task | Task 1 — a successful install writes status OK |
| Last completed task | Task 0 — record the locked status field |
| Last verified tests | Baseline above: 69 tests, OK. |
| Last checkpoint commit | none |
| RED commit | none |
| Locked tests | none |
| Test model | n/a |
| Code model | n/a |
| Planted fault | n/a |
| Requirements | REL3-R05 status `OK`. No `docs/req/` document. |
| Packs v2 | Not applicable. User-file installation metadata only. |
| Blockers | None |
| **Exact next action** | Write the REL-03 status acceptance test and observe RED. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| REL3-R05 | REL-03 R5 | Successful install writes `installation.status` `OK`. Loader accepts `status`. | TODO |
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
- [ ] GREEN with locked paths unchanged
- [ ] Planted fault caught
- [ ] Review and regressions
- [ ] Checkpoint and green commit

## Work log

- **2026-12-20 / Task 0:** Maintainer locked `installation.status`. Baseline command above ran 69 tests in 31.166s, OK. No product code.
- **2026-12-20 / Task 1 RED:** `python3 -m unittest tests.test_rel03_installation_status -v` ran 4 tests in 0.665s and failed 4. Successful installs failed `AssertionError: 'status' not found`. The loader and settings save failed `ModelError: curbpack-studio.json: field installation.status: expected one of ['tag', 'published_at', 'directory', 'programs']`. The failure is the missing `installation.status` field. Import and setup succeeded. First review found no Critical or Important issue. Minors fixed: docstring, temp cleanup, `assertIn("status")`, and load bytes unchanged.
