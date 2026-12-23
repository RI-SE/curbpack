# REL-02 — Update dialog: release notes, [UPDATE] or [Skip]

## Summary

- **Story:** `docs/agile/epics/done/20-release-check/stories/done/REL-02-upgrade-installed.md`
- **Goal:** Before programs are replaced, `installation.status` is `updating to U`. Success writes `OK`. After a replacement failure, a later start shows the reinstall sentence.
- **Scope / exclusions:** Follow-up after the maintainer locked `installation.status` on 2026-12-20. Locked REL-02 tests stay unchanged. Checksum failure still replaces no program and leaves the user file as it was. No rollback.
- **Baseline:** Same 69-test baseline as `plan/REL-03.md`: Ran 69 tests in 31.166s, OK.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | APPROVED |
| Approved by | Maintainer, 2026-12-20. Locked `installation.status` and instructed implementation of the remaining EP-20 work. |
| Current task | None. REL-02 follow-up Task 1 is verified. |
| Last completed task | Task 1 — status during update and later start |
| Last verified tests | `python3 -m unittest tests.test_rel02_installation_status tests.test_rel02_update_dialog tests.test_rel02_update_process tests.test_rel02_curbcheck_no_install tests.test_rel01_installation_status tests.test_rel01_next_day_stamp tests.test_rel01_release_notice tests.test_rel01_source_and_curbcheck tests.test_rel03_installation_status tests.test_rel03_studio_file tests.test_installers -v`: Ran 83 tests in 34.756s, OK. 69-test baseline: Ran 69 tests in 30.931s, OK. `make test-installers`: Ran 24 tests in 6.873s, OK. Windows fixtures: `PowerShell installers: 16 scenarios passed`. `make test`: Summary: 967 PASS, 0 FAIL. Native Windows PATH persistence was not run. |
| Last checkpoint commit | 37232f786a2c05d8b6e7074c1fe39541220b6d1e |
| RED commit | 4af6b1ed4630dba43434a45bc0a8c98c845fe51f |
| Locked tests | tests/test_rel02_installation_status.py |
| Test model | Grok |
| Code model | Grok |
| Planted fault | Changed the Unix pre-replacement status write from `updating to $version` to `OK`. `python3 -m unittest tests.test_rel02_installation_status.Rel02InstallationStatusTest.test_rel02_r02_status_is_updating_before_the_first_replacement -v` — FAILED, `AssertionError: 'OK' != 'updating to test-release'`. Restored `updating to $version`. |
| Requirements | REL-02 R2 and R8 status clauses. No `docs/req/` document. |
| Packs v2 | Not applicable. |
| Blockers | None |
| **Exact next action** | No further REL-02 implementation step remains. Native Windows PATH persistence was not run. The 2026-12-19 record stays in `impl/REL-02.md`. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| REL2-R02 | REL-02 R2 | Before replacement, status is `updating to U`. Success writes `OK`. | VERIFIED |
| REL2-R08 | REL-02 R8 | After replacement failure, status is `updating to U`. Later start shows the reinstall sentence. | VERIFIED |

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
- [x] GREEN
- [x] Planted fault
- [x] Review and regressions
- [x] Checkpoint and green commit

## Work log

- **2026-12-20 / Task 0:** Maintainer locked `installation.status`. REL-03 writes `OK` first. No product code.
- **2026-12-20 / Task 1 RED:** `python3 -m unittest tests.test_rel02_installation_status -v` ran 5 tests in 2.150s and failed 3. Before replacement, status was `OK` rather than `updating to test-release`. After a replacement failure, status stayed `OK`. A first install had no user file at the first replacement. Checksum failure and missing `published_at` already left the user file unchanged. The failure is the missing pre-replacement `updating to` write. Import and setup succeeded. First review found no Critical or Important issue. Minors fixed: remaining user settings asserted, first-install docstring, and old `curbcheck` bytes on missing `published_at`. Rerun `python3 -m unittest tests.test_rel02_installation_status -v` ran 5 tests in 1.595s and failed the same 3 cases for the missing `updating to` write. Second review found no Critical or Important issue. Remaining minors: unused missing-status fixture argument, replacement-failure settings, snapshot directory and programs, invalid `published_at`, and Windows not in this Unix file.
- **2026-12-20 / Task 1 lock:** RED commit `4af6b1ed4630dba43434a45bc0a8c98c845fe51f`. Locked path `tests/test_rel02_installation_status.py`.
- **2026-12-20 / Task 1 GREEN blocked:** Code model Grok. Unix and Windows installers write `updating to` the target tag after checksums and a valid `published_at`, keep the last successful tag, then write `OK` after success. `python3 -m unittest tests.test_rel02_installation_status tests.test_rel03_installation_status tests.test_installers -v` ran 33 tests in 10.242s. The five REL-02 status tests passed. Locked `test_rel3_r06_metadata_save_failure_reports_failure` failed `AssertionError: b'old studio' != b'new curbpack-studio-linux-x64'`. That fixture makes `~/.curbpack` unwritable before the installer runs. The required pre-replacement status write then fails, so no program is replaced. The approved plan stops here. The locked test was not edited. No green commit.
- **2026-12-20 / Task 1 observation correction:** Maintainer instructed completion under the updated testing policy. Diagnosis reconfirmed: `python3 -m unittest tests.test_installers.InstallerTest.test_rel3_r06_metadata_save_failure_reports_failure -v` failed `AssertionError: b'old studio' != b'new curbpack-studio-linux-x64'`. The fixture made `~/.curbpack` unwritable before the installer ran, so the required pre-replacement status write failed and the story Given that programs were installed was never reached. Correction: leave the directory writable until `mv` replaces a program, then make the later metadata save fail. Original assertions unchanged. Corrected test passed with the current installer. Negative control: success-path metadata save failure exited 0. The corrected test failed `AssertionError: 0 == 0`. Restored exit 1. Review found no Critical or Important issue. Original lock remains `b601efc4156a58cd19d53a9b469a0eb5abe767bc`.
- **2026-12-20 / Task 1 replacement lock:** Commit `43b05823e5d21957af36a9978a0864f8df8e1d28`. Corrected path `tests/test_installers.py`. REL-02 locked path remains `tests/test_rel02_installation_status.py` at `4af6b1ed4630dba43434a45bc0a8c98c845fe51f`.
- **2026-12-20 / Task 1 Windows observation correction:** Diagnosis reconfirmed on the original lock-before-install fixture. Native `Get-Acl` is unavailable in this PowerShell runtime, so the original lock was exercised with the fixture's existing `chmod 444` / `chmod 555` path before `Install-Programs`. `docker run --rm --platform linux/amd64 --user "$(id -u):$(id -g)" -v "$PWD:/src" -w /src mcr.microsoft.com/powershell:7.4-ubuntu-22.04 pwsh -NoProfile -Command '$env:OS="Windows_NT"; $env:PROCESSOR_ARCHITEW6432="AMD64"; $env:PROCESSOR_ARCHITECTURE="AMD64"; & ./tests/installers-windows.ps1'` failed `Expected 'new curbpack-studio', got 'old curbpack-studio'`. The fixture made `%USERPROFILE%\.curbpack` unwritable before the installer ran, so the required pre-replacement status write failed and the programs were not replaced. Correction: leave the directory writable until `Move-Item` replaces `curbpack-studio.exe` or `curbcheck.exe`, then make the later metadata save fail. Original assertions unchanged. Corrected test command above: `PowerShell installers: 16 scenarios passed`. Negative control: success-path metadata save catch no longer threw. The corrected test failed `Expected installation to fail when the user file cannot be saved`. Restored `throw 'Could not save the installation metadata.'`. Restored command: `PowerShell installers: 16 scenarios passed`. Review found no Critical or Important issue. Original lock remains `b601efc4156a58cd19d53a9b469a0eb5abe767bc`. Native Windows PATH persistence was not run.
- **2026-12-20 / Task 1 Windows replacement lock:** Commit `0eda7ae1711121f061459ce2e984b3cb452c31c3`. Corrected path `tests/installers-windows.ps1`. REL-02 locked path remains `tests/test_rel02_installation_status.py` at `4af6b1ed4630dba43434a45bc0a8c98c845fe51f`.
- **2026-12-20 / Task 1 GREEN:** Code model Grok. Unix and Windows installers write `updating to` the target tag after checksums and a valid `published_at`, keep the last successful tag, `published_at`, directory, and programs, then write `OK` after success. `python3 -m unittest tests.test_rel02_installation_status tests.test_rel03_installation_status tests.test_rel01_installation_status tests.test_installers tests.test_rel01_next_day_stamp -v`: Ran 38 tests in 12.643s, OK. Locked `test_rel3_r06_metadata_save_failure_reports_failure` passed. Windows fixtures: `PowerShell installers: 16 scenarios passed`. Native Windows PATH persistence was not run.
- **2026-12-20 / Task 1 planted fault:** Changed the Unix pre-replacement status write from `updating to $version` to `OK`. `python3 -m unittest tests.test_rel02_installation_status.Rel02InstallationStatusTest.test_rel02_r02_status_is_updating_before_the_first_replacement -v` failed `AssertionError: 'OK' != 'updating to test-release'`. Restored `updating to $version`. Restored test passed.
- **2026-12-20 / Task 1 review and regressions:** Code review found no Critical or Important issue. Minors: Windows fixtures do not assert `updating to`; Unix keep-identity uses a second regex reader; an incomplete installation block fails closed with a metadata-save error; Windows `published_at` preservation uses a non-greedy object regex with a DateTime fallback. `python3 -m unittest tests.test_rel02_installation_status tests.test_rel02_update_dialog tests.test_rel02_update_process tests.test_rel02_curbcheck_no_install tests.test_rel01_installation_status tests.test_rel01_next_day_stamp tests.test_rel01_release_notice tests.test_rel01_source_and_curbcheck tests.test_rel03_installation_status tests.test_rel03_studio_file tests.test_installers -v`: Ran 83 tests in 34.756s, OK. 69-test baseline: Ran 69 tests in 30.931s, OK. `make test-installers`: Ran 24 tests in 6.873s, OK. Windows fixtures: `PowerShell installers: 16 scenarios passed`. Later-start reinstall sentence remains REL-01 R11. Locked REL-02 path matches `4af6b1ed4630dba43434a45bc0a8c98c845fe51f`.
- **2026-12-20 / Task 1 green commit and full suite:** Green commit `37232f786a2c05d8b6e7074c1fe39541220b6d1e`. `make test`: Summary: 967 PASS, 0 FAIL. REL-01, REL-02, and REL-03 status cases passed, including `test_rel3_r06_metadata_save_failure_reports_failure`. Native Windows PATH persistence was not run. The 2026-12-19 `impl/REL-02.md` record was left unchanged.
