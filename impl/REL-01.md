# REL-01 — Show the release we came from, and the latest notes

## Summary

- **Story:** `docs/agile/epics/done/20-release-check/stories/done/REL-01-show-next-release.md`
- **Goal:** An installed Studio names `installation.tag` and, when a newer published release exists, shows that release body. A source start names its commit and makes no request. An older latest release is not offered as an update.
- **Scope / exclusions:** EP-20 locked decisions 2026-12-19. REL-01 does not install. [UPDATE] is REL-02. CLI `curbcheck` never installs. Installed identity is a packaged executable whose real path is in `installation.directory`, with `installation.tag`, `published_at`, `directory`, and `programs` present. The Studio file started as a checker command makes no request. Standalone `curbcheck` may warn. No `curbpack-install.txt`. No request from a checkout. No Packs v2 field. Starts after REL-03.
- **Baseline:** Not run for this story. REL-03 is implemented: the user file holds `format_version`, `installation`, and the release settings, and a successful install writes `installation`. `common/paths.py` `install_root()` returns `_MEIPASS` when frozen. `policies/testing.md` bars a deterministic test from calling live GitHub.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | DONE |
| Approved by | Maintainer, 2026-12-19. Plan approved for implementation according to the locked contract and the verified plan completions. On 2026-12-19 the maintainer authorized replacing the faulty R5 lock. R5 accepted behavior is unchanged. |
| Current task | None. This plan is closed. |
| Last completed task | Task 2 — a source start, a checker command, and standalone curbcheck |
| Last verified tests | `python3 -m unittest tests.test_rel01_source_and_curbcheck tests.test_rel01_release_notice -v`: Ran 15 tests in 7.746s, OK. `make test`: Summary: 930 PASS, 0 FAIL. `make test-curbcheck`: claims 13 exit 0; PASS 17, FAIL 0. |
| Last checkpoint commit | e56360ad391f3f7e3c5435090ca72524a6fbb3e3 |
| RED commit | 0b16eef6f9d58a18214e4fc81944c9b58d61c668 |
| Locked tests | tests/test_rel01_source_and_curbcheck.py tests/test_rel01_release_notice.py |
| Test model | Grok |
| Code model | Grok |
| Planted fault | Removed the standalone `warn_standalone()` call. `python3 -m unittest tests.test_rel01_source_and_curbcheck.Rel01SourceAndCurbcheckTest.test_rel01_r8_installed_standalone_curbcheck_warns_and_stamps_the_day -v` — FAILED (failures=1), `AssertionError: '[notice] A new release of curbcheck is available: installed-T -> newer-U' not found in 'claims 0 exit 1\n'`. Restored the call. |
| Requirements | Story REL-01 R1–R10. No `docs/req/` document. |
| Packs v2 | Not applicable. No Pack, Requirement, Claim, signature, or run-result field. |
| Blockers | None |
| **Exact next action** | No further implementation step remains. REL-02 starts after this close. Next-day stamp repeat is not locked. `/project` waits for the check result. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| REL-R01 | REL-01 R1 | Packaged start, path matches `installation.directory`, tag T, `published_at` P, fixture release T with the same time. Page names T, not `0.0.1a`. The page does not treat T as proof that every installed program matches T. | VERIFIED: `tests/test_rel01_release_notice.py` |
| REL-R02 | REL-01 R2 | Fixture release U with later `published_at` and body B. Page names T and U. Visible text is B. HTML escapes `&`, `<`, and `>`. | VERIFIED: `tests/test_rel01_release_notice.py` |
| REL-R03 | REL-01 R3 | `sys.frozen` false. Page says source checkout and names commit C. No request, no [UPDATE], no install directory. | VERIFIED: `tests/test_rel01_source_and_curbcheck.py` |
| REL-R04 | REL-01 R4 | Packaged start, missing `installation`, path mismatch, or missing `tag`, `published_at`, `directory`, or `programs`. Not an installed release. No request, no invented tag, no [UPDATE]. | VERIFIED: `tests/test_rel01_release_notice.py` |
| REL-R05 | REL-01 R5 | Blocked fixture, not a timed guess. Studio prints the local URL while the fixture is still blocked. After release or refusal, the page says the check did not complete. Product repository, `curbpack.json`, and any Pack unchanged. | VERIFIED: `tests/test_rel01_release_notice.py` |
| REL-R06 | REL-01 R6 | Packaged Studio file started as `curbcheck-exist`. No release request. | VERIFIED: `tests/test_rel01_source_and_curbcheck.py` |
| REL-R07 | REL-01 R7 | Studio `releases.check_for_updates` `false`. No request, no dialog. Installed standalone `curbcheck` with the same `false` makes no GitHub request and prints no update warning. | VERIFIED: `tests/test_rel01_release_notice.py` and `tests/test_rel01_source_and_curbcheck.py` |
| REL-R08 | REL-01 R8 | Installed standalone `curbcheck`, directory equals `installation.directory`, newer release, check on. Prints the three-line epic notice. Successful read writes the day stamp in `~/.curbpack/`. Same day does not repeat. Failed read writes nothing. No install, no [UPDATE]. An uninstalled standalone `curbcheck` makes no request. | VERIFIED: `tests/test_rel01_source_and_curbcheck.py`. Next-day repeat is not locked. |
| REL-R09 | REL-01 R9 | Fixture `published_at` earlier than `installation.published_at`. Not offered as an update. No [UPDATE]. | VERIFIED: `tests/test_rel01_release_notice.py` |
| REL-R10 | REL-01 R10 | Invalid `installation.published_at`, or missing or invalid fixture `published_at`. No update. No [UPDATE]. Missing `installation.published_at` is R4. | VERIFIED: `tests/test_rel01_release_notice.py` |

## Tasks

### Task 0 — approve this plan

**Inputs / contracts:** `docs/agile/epics/done/20-release-check/EPIC.md`, the REL-01 story, `policies/testing.md`.
**Change files:** this plan only.
**Acceptance / stop:** the maintainer approves this plan, or sends it back. No product code.

- [x] EP-20 decisions locked 2026-12-19.
- [x] Independent plan review, paths only, reviewer edits nothing.
- [x] One re-review after the first blocking findings.
- [x] `python3 scripts/check_story_plan.py REL-01 --phase draft` has been run. `--phase ready` only after approval, and only as the gate before Build.
- [x] Maintainer approved this plan on 2026-12-19 for implementation according to the locked contract and the verified plan completions.

### Task 1 — an installed start shows the tag, or says it is not installed

**Requirements:** REL-R01, REL-R02, REL-R04, REL-R05, REL-R07, REL-R09, REL-R10
**Files:** a module under `common/` for the release read, the start page in `app/server.py`, `tests/test_rel01_release_notice.py`. `/` redirects to `/project` when no project is open. The first page on that start is `/project`. Tests observe `/project`. Read `installation`, `releases.check_for_updates`, and `releases.include_prerelease` from the user file. When `releases.check_for_updates` is `false`, Studio makes no GitHub request and shows no update dialog. Absent `include_prerelease` means `true` and reads the first object from `GET /repos/RI-SE/curbpack/releases`. `false` reads `GET /repos/RI-SE/curbpack/releases/latest`. Tests use a fixture. They do not call live GitHub. Packaged identity uses the seam `common.paths.running_program()`, which returns whether the process is packaged and the real path of the running executable. Production reads `sys.frozen` and the real path of `sys.executable`. Tests set that seam. They do not build a PyInstaller binary. Compare that real executable directory with `installation.directory`. Compare GitHub `published_at` with `installation.published_at`. Do not read `_MEIPASS` as the install directory. Do not change `install_root()`. `checks/` does not import `app`.
**Test first:** `python3 -m unittest tests.test_rel01_release_notice`. Expected RED: the `/project` page has no release notice, and a blocked fixture does not show that the local URL was printed before the release check finished. Import failures are not RED. The R5 case starts Studio against a fixture that stays blocked until the test releases it. The test observes the printed local URL while that fixture is still blocked. A sleep or timeout guess is not that evidence.
**Stop if:** a path mismatch or a missing installation field would offer [UPDATE], a missing or invalid `published_at` would offer an update, `releases.check_for_updates` `false` would still ask GitHub, or the check would ignore `include_prerelease`.

- [x] IMPL-START: REL-R01, REL-R02, REL-R04, REL-R05, REL-R07, REL-R09, REL-R10. Files: `common/paths.py`, a module under `common/` for the release read, `app/server.py`, `app/project_selector.py`, `tests/test_rel01_release_notice.py`. Test: `python3 -m unittest tests.test_rel01_release_notice`. Test model Grok.
- [x] RED observed for the missing notice.
- [x] When a new test was added: it was reviewed against the story and committed as the lock.
- [x] Code written with locked test paths unchanged. The same model family may write the tests and the code. Test model Grok. Code model Grok.
- [x] One planted fault was caught by the locked test and then reverted.
- [x] Minimal implementation and GREEN verified.
- [x] Relevant regressions and code review complete.
- [x] Checkpoint saved and the green commit created.

### Task 2 — a source start, a checker command, and standalone curbcheck

**Requirements:** REL-R03, REL-R06, REL-R07, REL-R08
**Files:** the same `common/` release-read module and `common.paths.running_program()` seam, `checks/__main__.py` for the standalone warning, `tests/test_rel01_release_notice.py`, and the curbcheck suite under `tests/check/` for R8 and the standalone `check_for_updates` `false` case. `checks/` may import `common/`. It does not import `app`. The notice text is the three lines in EP-20 decision 2. A successful standalone read writes the day stamp in `~/.curbpack/` and is not repeated until the next day. A failed read writes nothing. Installed standalone `curbcheck` with `releases.check_for_updates` `false` makes no GitHub request and prints no update warning.
**Test first:** the new cases. Expected RED: a source start does not say it is a source checkout, the Studio file started as `curbcheck-exist` is treated like standalone `curbcheck`, standalone `curbcheck` prints no warning, or installed standalone `curbcheck` with `check_for_updates` `false` still contacts GitHub or prints the warning.
**Validation:** `make test-curbcheck` for the standalone warning and the check-off case.
**Stop if:** the Studio file started as `curbcheck-exist` would ask GitHub, standalone `curbcheck` would be treated the same way, installed standalone `curbcheck` with `check_for_updates` `false` would ask GitHub or print the warning, an uninstalled standalone `curbcheck` would ask, a Check would ask GitHub, or `curbcheck` would install.

- [x] IMPL-START: REL-R03, REL-R06, REL-R07, REL-R08. Files: `common/releases.py`, `common/paths.py`, `app/server.py`, `app/__main__.py`, `checks/__main__.py`, `tests/test_rel01_source_and_curbcheck.py`. Task 1 locked `tests/test_rel01_release_notice.py` and that path stays unchanged. Test model Grok.
- [x] RED observed for the missing checkout sentence and the missing warning.
- [x] When a new test was added: it was reviewed against the story and committed as the lock.
- [x] Code written with locked test paths unchanged. The same model family may write the tests and the code. Test model Grok. Code model Grok.
- [x] One planted fault was caught by the locked test and then reverted.
- [x] Minimal implementation and GREEN verified.
- [x] Relevant regressions and code review complete.
- [x] Checkpoint saved and the green commit created.

## Work log

- **2026-12-17 / Task 0:** Drafted from EP-20. No product code.
- **2026-12-18 / Task 0:** Plan followed `curbpack-install.txt`. Reviews recorded on the previous draft.
- **2026-12-19 / Task 0:** Rewritten for the locked decisions: one user file, `check_for_updates`, no older release offered as an update. Previous review approval does not cover this draft. No product code. No tests run.
- **2026-12-19 / Task 0:** Newer means a later GitHub `published_at`. Missing or invalid time offers no update. Previous review approval does not cover this draft. No product code. No tests run.
- **2026-12-19 / Task 0:** R4 now treats a missing `tag`, `published_at`, `directory`, or `programs` as an unregistered installation. R6 is the Studio file started as a checker command. R8 is the standalone `curbcheck` program. Previous review approval does not cover this draft. No product code. No tests run.
- **2026-12-19 / Task 0:** Independent plan review found blocking gaps: `/` is not always the first page, `checks/` cannot import `app`, `include_prerelease` endpoints were unnamed, the curbcheck notice and day stamp were unnamed, mapping omitted some Then-clauses, and uninstalled standalone `curbcheck` was uncovered. Plan updated for those findings. No product code. No tests run.
- **2026-12-19 / Task 0:** Second plan review still found blocking gaps: Task 1 does not name `releases.check_for_updates`; R5 URL-without-waiting is not in the RED step; packaged-start tests have no named seam; installed standalone `curbcheck` with `check_for_updates` `false` is uncovered. Plan status BLOCKED. No third review. No product code. No tests run.
- **2026-12-19 / Task 0:** Maintainer approved the four plan completions. Task 1 names `releases.check_for_updates`. R5 RED uses a blocked fixture and observes the local URL before the check finishes. Packaged tests use `common.paths.running_program()` and do not build a PyInstaller binary. Installed standalone `curbcheck` with `check_for_updates` `false` makes no GitHub request and prints no warning. Plan status DRAFT. No product code. No tests run.
- **2026-12-19 / Status sync:** REL-03 is implemented and closed. The blocker that REL-03 was not implemented is removed. This plan remains DRAFT and is not approved. No product code. No tests run.
- **2026-12-19 / Task 0:** Maintainer approved this plan for implementation according to the locked contract and the verified plan completions. Plan status APPROVED. No product code. No tests run.
- **2026-12-19 / Task 1:** `python3 scripts/check_story_plan.py REL-01 --phase ready` → `OK: .../plan/REL-01.md (ready; structural contract only; actual test/security evidence is not verified)`.
- **2026-12-19 / Task 1 RED:** `python3 -m unittest tests.test_rel01_release_notice -v` ran 9 tests in 16.606s and failed 14 assertions. R1/R2/R9/R10 failed because the fixture was never answered (`AssertionError: False is not true` on `_ReleaseFixture.answered.wait(2)`). R4 failed because `/project` does not say `not an installed release`. R5 failed because the blocked fixture was never contacted. R7 failed because the page does not name `installed-T`. The failure is the missing release notice. Import and setup succeeded. Test reviews recorded remaining findings that stay inside the story: R1 names no sentence for “does not treat T as proof that every installed program matches T”; that clause is locked by naming T, not presenting `0.0.1a`, and showing no `[UPDATE]`. Task 2 will use a new test file because this path is locked after this commit.
- **2026-12-19 / Task 1 lock:** RED commit `71190583936be4ea0babeb0a13958101a51923b2`. Locked path `tests/test_rel01_release_notice.py`.
- **2026-12-19 / Task 1 GREEN stopped:** Implementation names the installed tag, shows a newer body, and starts the check without delaying the local URL. `python3 -m unittest tests.test_rel01_release_notice -v` ran 9 tests in 4.680s: 8 ok, R5 failed `AssertionError: False is not true` at `self.assertTrue(_ReleaseFixture.block.is_set())`. The locked fixture sets `block`, then `do_GET` calls `block.wait(5)` on that already-set event, which returns immediately, then `block.clear()`. The story requires a fixture that stays blocked until the test releases it. The locked test cannot observe that. Plan status BLOCKED. Locked path unchanged. Task 2 and REL-02 not started.
- **2026-12-19 / Task 1 replacement authorized:** Maintainer authorized replacing the faulty R5 lock. R5 accepted behavior is unchanged: Studio writes the local URL without waiting on the GitHub check. The replacement uses `request_started` and `release_check`. Plan status APPROVED. Story, epic, and other accepted contracts unchanged.
- **2026-12-19 / Task 1 replacement RED:** `python3 -m unittest tests.test_rel01_release_notice -v` ran 9 tests in 16.605s and failed 14 assertions. R1/R2/R9/R10 failed because the fixture was never answered (`AssertionError: False is not true` on `_ReleaseFixture.answered.wait(2)`). R4 failed because `/project` does not say `not an installed release`. R5 failed because `request_started` was never set (`AssertionError: False is not true` on `_ReleaseFixture.request_started.wait(2)`). R7 failed because the page does not name `installed-T`. The failure is the missing release notice. Import and setup succeeded. First independent review of the replacement test found no Critical issue. The Important finding was that the plan still said BLOCKED; that is resolved by the maintainer authorization. Minor: the fixture used `release_check.wait(5)`, which could auto-release. The fixture now waits until the test sets `release_check`, and R5 also asserts `answered` is unset while the URL is observed. Second independent review found no Critical issue. Remaining Important findings stay outside this authorized R5 mechanism correction and were already present in lock `71190583936be4ea0babeb0a13958101a51923b2`: R4 asserts `_TAG` is absent only when the stored tag is hidden; R4 and R7 assert `requests == []` immediately after the first page. Those cases are not reopened here. R1 still names no sentence for “does not treat T as proof that every installed program matches T”.
- **2026-12-19 / Task 1 replacement lock:** RED commit `26ef47ffc683175a9099e2d9f47cef24e9383483`. Locked path `tests/test_rel01_release_notice.py`.
- **2026-12-19 / Task 1 GREEN:** Code model Grok. `common.paths.running_program()` returns packaged flag and real executable path. `common/releases.py` reads the user file, compares `published_at`, and starts one background check. Studio prints the local URL without waiting on that check. `/project` names the installed tag, shows a newer escaped body, or says the check did not complete. `python3 -m unittest tests.test_rel01_release_notice -v` — Ran 9 tests in 4.660s, OK. `make test` — Summary: 924 PASS, 0 FAIL. Planted fault: waited on the check before printing the local URL. Locked R5 failed `AssertionError: Studio did not print the local URL`. Restored. First code review found `common/` importing `discovery`. The release module now reads `~/.curbpack/curbpack-studio.json` through `common.jsonio`. Second code review found no Critical issue. Remaining findings: `/project` waits for the check result before rendering, which the locked tests and R5 URL clause allow; unrelated dirty architecture and config docs stay unstaged. Locked tests match `26ef47ffc683175a9099e2d9f47cef24e9383483`. Green commit `5deef69558180aee492c894252ddaa4859582786`.
- **2026-12-19 / Task 2 RED:** `python3 -m unittest tests.test_rel01_source_and_curbcheck -v` ran 6 tests in 3.048s and failed 3. R3 failed because `/project` does not say `source checkout`. R8 installed standalone failed because the notice line was not printed. R8 failed-read failed because the fixture was never contacted (`[] != ['/repos/RI-SE/curbpack/releases']`). The failure is the missing checkout sentence and the missing warning. Import and setup succeeded. R6, standalone R7, and uninstalled R8 already pass because those starts currently make no request. First review asked the failed-read case to prove a request, R8 to snapshot the install directory, the same-day second run to make no further request, and a packaged path mismatch. Those checks were added. Second review asked the stamp to be the retained record; deleting the new `~/.curbpack/` names now requires the notice again. Next-day repeat has no named clock seam and is not locked. Task 1 locked path unchanged.
- **2026-12-19 / Task 2 RED lock:** Commit `0b16eef6f9d58a18214e4fc81944c9b58d61c668` contains `tests/test_rel01_source_and_curbcheck.py` and this work log. The failure is the missing source checkout sentence and the missing curbcheck warning. Task 1 locked path `tests/test_rel01_release_notice.py` stayed unchanged.
- **2026-12-19 / Task 2 GREEN:** Code model Grok. A source start names the checkout commit and makes no request. The Studio file started as `curbcheck-exist` makes no request. Installed standalone `curbcheck` prints the three EP-20 notice lines, writes `~/.curbpack/curbcheck-release-day` after a successful read, and never installs. A failed read writes nothing. `check_for_updates` false makes no request. `python3 -m unittest tests.test_rel01_source_and_curbcheck tests.test_rel01_release_notice -v` — Ran 15 tests in 7.746s, OK. `make test` — Summary: 930 PASS, 0 FAIL. `make test-curbcheck` — claims 13 exit 0; PASS 17, FAIL 0. That product run is a source-checkout regression, not packaged R8 evidence. Planted fault: removed the standalone `warn_standalone()` call. `python3 -m unittest tests.test_rel01_source_and_curbcheck.Rel01SourceAndCurbcheckTest.test_rel01_r8_installed_standalone_curbcheck_warns_and_stamps_the_day -v` — FAILED (failures=1), `AssertionError: '[notice] A new release of curbcheck is available: installed-T -> newer-U' not found in 'claims 0 exit 1\n'`. Restored the call. First code review `db29bdb0-70f4-4370-b8cc-99f6eb8e4afa` Important: installed `curbcheck --defaults` prefixed CHK-07 JSON with the notice on stdout. The notice now goes to stderr when `--defaults` is present. A stamp write failure no longer suppresses the notice. Second code review `c2f558d0-f69b-4ab5-93d0-b76ed66ddef1`: no Critical or Important. Minors left: a source page can omit the commit if Git fails; `git rev-parse` has no timeout; standalone check waits on GitHub; `--defaults` detection is raw argv membership; the CLI reference omits the notice; User-Agent is always `curbpack-studio`. Next-day stamp repeat is not locked. Locked tests match `0b16eef6f9d58a18214e4fc81944c9b58d61c668`. Unrelated dirty docs stay unstaged. Green commit `e56360ad391f3f7e3c5435090ca72524a6fbb3e3`.
- **2026-12-19 / Close:** REL-01 closed. R1–R10 are evidenced by `tests/test_rel01_release_notice.py` and `tests/test_rel01_source_and_curbcheck.py`. Next-day stamp repeat is not locked. `/project` waits for the check result. No further implementation step remains.
