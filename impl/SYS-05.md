# SYS-05 — Simple installation

## Summary

- **Story:** `docs/agile/epics/done/01-pack-editor/stories/done/SYS-05-simple-installation.md`
- **Goal:** Studio installation includes curbcheck; checker-only installation stays independent; the manual path remains available.
- **Scope / exclusions:** Finish and verify the existing installer work authorized in this conversation. No product data, release decisions, public publishing, shell-profile edits or package manager integrations.
- **Baseline:** Earlier session: 8 Unix fixture installer tests and 13 release tests passed; the full local CI check passed. Existing uncommitted changes in subsystem architecture belong to other work. Windows fixture suite is present but not yet run locally.
- **Retrospective record:** This plan and story were requested after implementation began. They do not assert an earlier plan approval or fabricate earlier test-first evidence. The maintainer explicitly authorized finishing scripts, all documentation and testing on 2026-10-29.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | DONE |
| Approved by | Maintainer, 2026-10-29, for the installer work. Closed 2026-12-10: the remaining manual install walk is waived. |
| Current task | None. This plan is closed. |
| Last completed task | Task 1, then closed without the manual per-platform walk. |
| Last verified tests | 2026-10-29 local installer/release suite 28 passed; PowerShell fixtures 9 passed. 2026-12-10 GitHub CI run 48482794433 succeeded, including `package-installers (windows-latest)`. Release `2026-12-10-Pilot` publishes the installers and binaries. |
| Last checkpoint commit | This close. Resolve with `git log -1 --format=%H -- impl/SYS-05.md`. |
| Requirements | SYS-05 R1–R6 in the story; no duplicate derived requirements |
| Packs v2 | Not changed: installers only write program files and user PATH; protected product objects remain outside scope |
| Blockers | None |
| **Exact next action** | No further step. The manual install-guide walk was not run. The maintainer closed it on 2026-12-10. |

## Requirements and acceptance mapping

The `SYS-R1`–`SYS-R6` labels below refer directly to this story’s R1–R6; they are not additional derived requirements.

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| SYS-R1 | SYS-05 R1 | `tests/test_installers.py`; `tests/installers-windows.ps1`; CI `package-installers (windows-latest)` on run 48482794433 | Closed 2026-12-10. Manual install-guide walk waived. |
| SYS-R2 | SYS-05 R2 | Checker-only fixtures preserve preexisting Studio bytes on Unix and PowerShell | VERIFIED: Unix and PowerShell fixtures |
| SYS-R3 | SYS-05 R3 | Missing assets/checksums and changed bytes preserve existing programs | VERIFIED: Unix/PowerShell negatives and actual Alpine rejection |
| SYS-R4 | SYS-05 R4 | Default destination, latest resolution, paths with spaces, explicit version, PATH handling | Closed 2026-12-10. The Windows CI job runs the PATH check. The manual terminal walk was waived. |
| SYS-R5 | SYS-05 R5 | Packaging checksums, CI artifacts, and published release assets | Closed 2026-12-10. `2026-12-10-Pilot` publishes the installers and binaries. |
| SYS-R6 | SYS-05 R6 | Review install guide, README entry, troubleshooting and developer instructions; check commands and links | VERIFIED: independent review, links and shell/PowerShell snippet syntax |

## Tasks

### Task 0 — record scope and inspect existing work

**Inputs / contracts:** Story, EP-01, AGENTS.md, policies, system architecture, SYSTEM_REQUIREMENTS MUST-60/83/84, existing installer/build/release code and tests.
**Change files:** Story, epic index and `plan/SYS-05.md`.
**Acceptance / stop:** Record retrospective timing and real authorization. Do not mark unobserved native support or release publication as verified.

- [x] Existing work, boundaries and maintainer decisions recorded.
- [x] Independent plan review completed and any blocking issues resolved.

### Task 1 — finish and verify the installation workflow

**Requirements:** SYS-05 R1–R6.
**Files:** `scripts/install/`, `scripts/build/package_installers.py`, `scripts/release/publish.py`, `.github/workflows/ci.yml`, `.gitattributes`, installer/release tests, installation and development documentation, root README, troubleshooting, story and epic index.
**Test first:** Existing functionality already passes. For any defect discovered during this pass, add a focused reproducer and observe the intended failure before fixing it; do not manufacture RED evidence for already-working behavior.
**Validation:** Unix fixture integration tests; PowerShell fixture tests in an isolated runtime if available; real macOS release installation/start verification in temporary directories if reachable; packaging/publication regressions; full local suite; script/YAML syntax; documentation links; independent read-only code review.
**Stop if:** A change requires new product policy, persistent data fields, publishing, or weakening existing tests.

- [x] Additional defects, if any, reproduced and fixed within scope.
- [x] Documentation is simple, consistent and complete for R6.
- [x] Focused tests and full suite observed; native and published-release gaps recorded separately.
- [x] Independent code review completed and any blocking findings resolved.
- [x] Checkpoint saved and a scoped local commit created; no push or publication.

## Work log

- **2026-10-29 / Task 0:** Read existing installer/release source, tests, EP-01 and project workflow. Recorded this story retrospectively at the maintainer's request; no earlier planning ceremony or release evidence is claimed. Independent review and final verification are next.

- **2026-10-29 / Task 0:** Independent reviewer approved the plan with no blocking findings. Advisory: explicitly verify default destinations, PATH handling, pinned tags and repeat installation, and add the epic index row. `python3 scripts/check_story_plan.py SYS-05 --phase ready` passed.
- **2026-10-29 / Task 1 / IMPL-START:** Finish R1–R6 within the existing scope. A checksum-verified portable PowerShell 7.6.9 runtime is available only under `/tmp` for fixture tests, not installed system-wide. Plan to distinguish those tests from native Windows acceptance.

- **2026-10-29 / Task 1 / REVIEW-START:** Unix fixture suite now has 14 passing scenarios. PowerShell 7.6.9: 9 fixture scenarios passed with Windows environment values and a mocked PATH callback, not native Windows persistence. Generated PowerShell scripts parsed successfully. Real macOS ARM64 test installed both binaries from `2026-10-28a-test-release`, ran `curbcheck --help` and loaded Studio over local HTTP in a temporary workspace. That old binary has the old CLI; this is installation/startup evidence, not verification of the new CLI contract. A local Ubuntu 22.04 x64 container build/test is running separately.

- **2026-10-29 / Task 1:** Initial code review reported one Important issue: Linux x64 accepted musl/old glibc. RED: `test_unsupported_linux_libc_stops_before_downloading_or_replacing_programs` failed for musl, glibc 2.31 and missing libc information because the installer returned 0. Added a pre-download glibc >= 2.35 guard; the focused installer/release suite now passes 28 tests. Final Ubuntu 22.04 x64-container acceptance passed with the real independently built binaries under stable installed names; both packaged smoke suites passed. The container uses x64 emulation on the local ARM64 host, not native x64 hardware. Build snapshot base: `85ea54e7bbc8f69e9128e154af6e840e125b6809`; installer sources overlaid from this work.

- **2026-10-29 / Task 1:** Actual Alpine 3.20 x64 container rejected before any download and preserved both old program files. The second independent code review reported no Critical, Important or Minor findings and assessed the implementation ready to merge. No third review round was needed.
- **2026-10-29 / Task 1 / VERIFIED:** `python3 scripts/check_story_plan.py SYS-05 --phase checkpoint` passed. `.venv/bin/python -m unittest tests.test_installers tests.test_release_publish`: 28 passed. PowerShell 7.6.9 fixture command: `$env:OS="Windows_NT"; $env:PROCESSOR_ARCHITEW6432="AMD64"; $env:PROCESSOR_ARCHITECTURE="AMD64"; & ./tests/installers-windows.ps1` — 9 passed, native Windows PATH check explicitly NOT RUN on macOS. Unix script syntax, five PowerShell documentation snippets, generated PowerShell script syntax, CI YAML, changed documentation links and `git diff --check` passed. Native Windows PATH persistence is separately exercised by the Windows CI job with original user/process PATH restored in `finally`.
- **2026-10-29 / Task 1 / Full regression:** Exported baseline `85ea54e7bbc8f69e9128e154af6e840e125b6809` to a temporary directory, overlaid only SYS-05 files, and ran `ONLY=tests .venv/bin/python scripts/ci/run.py` using the existing interpreter: **378 PASS, 0 FAIL**. Unrelated ongoing Review/PDF edits were excluded. Test logs stayed under `/tmp`; no generated binaries or runtime downloads are committed.
- **2026-12-10:** Maintainer closed the remaining manual install-guide walk. No product code in this close. The Windows CI job and the published releases were already on GitHub. No further step.

## Remaining release acceptance

Struck 2026-12-10. The maintainer closed this plan without the manual install-guide walk. `main` matches `origin/main`. CI run 48482794433 succeeded, including `package-installers (windows-latest)`. Releases `2026-11-02-Pilot`, `2026-11-26-Pilot-2`, and `2026-12-10-Pilot` publish the installer scripts and the program binaries. No further step.
