# REL-02 — Update dialog: release notes, [UPDATE] or [Skip]

## Summary

- **Story:** `docs/agile/epics/20-release-check/stories/REL-02-upgrade-installed.md`
- **Goal:** Before programs are replaced, `installation.status` is `updating to U`. Success writes `OK`. After a replacement failure, a later start shows the reinstall sentence.
- **Scope / exclusions:** Follow-up after the maintainer locked `installation.status` on 2026-12-20. Locked REL-02 tests stay unchanged. Checksum failure still replaces no program and leaves the user file as it was. No rollback.
- **Baseline:** Same 69-test baseline as `plan/REL-03.md`: Ran 69 tests in 31.166s, OK.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | APPROVED |
| Approved by | Maintainer, 2026-12-20. Locked `installation.status` and instructed implementation of the remaining EP-20 work. |
| Current task | Task 1 — status during update and later start |
| Last completed task | Task 0 — record the locked status field |
| Last verified tests | `python3 -m unittest tests.test_rel02_installation_status -v`: Ran 5 tests in 1.595s, 3 failures for the missing updating write. |
| Last checkpoint commit | none |
| RED commit | none |
| Locked tests | none |
| Test model | Grok |
| Code model | n/a |
| Planted fault | n/a |
| Requirements | REL-02 R2 and R8 status clauses. No `docs/req/` document. |
| Packs v2 | Not applicable. |
| Blockers | None |
| **Exact next action** | Lock the RED REL-02 status tests, then write updating to the target tag before replacement. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| REL2-R02 | REL-02 R2 | Before replacement, status is `updating to U`. Success writes `OK`. | TODO |
| REL2-R08 | REL-02 R8 | After replacement failure, status is `updating to U`. Later start shows the reinstall sentence. | TODO |

## Tasks

### Task 0 — record the locked status field

**Inputs / contracts:** EP-20, REL-02, maintainer lock 2026-12-20.
**Change files:** this plan.
**Acceptance / stop:** lock recorded.

- [x] Status lock recorded.

### Task 1 — status during update and later start

**Requirements:** REL2-R02, REL2-R08
**Files:** `scripts/install/unix.sh`, `scripts/install/windows.ps1`, `tests/test_rel02_installation_status.py`. The later-start sentence is REL-01 R11. Locked REL-02 test paths stay unchanged. Starts after REL-03 Task 1, so the loader already accepts `installation.status`.
**Test first:** `python3 -m unittest tests.test_rel02_installation_status`. The test runs the real Unix SYS-05 installer with the same fixture downloads, temporary `HOME`, and temporary install directory as `tests/test_installers.py`. It does not call live GitHub. It wraps `mv` so the user file can be read at the first replacement. Expected RED: after checksums and a valid `published_at`, and before a program is replaced, `installation.status` is not `updating to` the target tag, or a failure after replacement leaves status `OK`. Success writing `OK` is REL-03; if that already passes, record it as already present. While status is `updating to` the target tag, `installation.tag` and `installation.published_at` stay the last successful values, and the other user settings stay. A first install with no prior `installation` block may write `updating to` the target tag before replacement. REL-02 R8 later-start reinstall sentence is REL-01 R11, after this status write exists.
**Validation:** `python3 -m unittest tests.test_rel02_installation_status tests.test_installers` and `make test-installers`, plus the 69-test baseline in `plan/REL-03.md`. If PowerShell does not start, record Windows installer status as not exercised.
**Stop if:** `updating to` the target tag would be written before checksum verification or before `published_at` is accepted, a checksum or `published_at` failure would rewrite the user file, a checksum failure would replace a program, a failed update would write the new tag, or locked `test_rel3_r06_metadata_save_failure_reports_failure` cannot pass without skipping the required pre-replacement status write. That locked fixture makes `~/.curbpack` unwritable and still expects both programs to be replaced.

- [x] IMPL-START: REL2-R02 and REL2-R08. Files: `scripts/install/unix.sh`, `scripts/install/windows.ps1`, `tests/test_rel02_installation_status.py`. Test: `python3 -m unittest tests.test_rel02_installation_status`. Test model Grok.
- [x] RED observed
- [x] Test reviewed and locked
- [ ] GREEN
- [ ] Planted fault
- [ ] Review and regressions
- [ ] Checkpoint and green commit

## Work log

- **2026-12-20 / Task 0:** Maintainer locked `installation.status`. REL-03 writes `OK` first. No product code.
- **2026-12-20 / Task 1 RED:** `python3 -m unittest tests.test_rel02_installation_status -v` ran 5 tests in 2.150s and failed 3. Before replacement, status was `OK` rather than `updating to test-release`. After a replacement failure, status stayed `OK`. A first install had no user file at the first replacement. Checksum failure and missing `published_at` already left the user file unchanged. The failure is the missing pre-replacement `updating to` write. Import and setup succeeded. First review found no Critical or Important issue. Minors fixed: remaining user settings asserted, first-install docstring, and old `curbcheck` bytes on missing `published_at`. Rerun `python3 -m unittest tests.test_rel02_installation_status -v` ran 5 tests in 1.595s and failed the same 3 cases for the missing `updating to` write. Second review found no Critical or Important issue. Remaining minors: unused missing-status fixture argument, replacement-failure settings, snapshot directory and programs, invalid `published_at`, and Windows not in this Unix file.
