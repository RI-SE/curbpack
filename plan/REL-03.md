# REL-03 — The user file holds the installation and the release settings

## Summary

- **Story:** `docs/agile/epics/20-release-check/stories/REL-03-release-settings.md`
- **Goal:** `~/.curbpack/curbpack-studio.json` holds `format_version` 1, `installation` including `published_at`, and the release settings. Missing `releases.check_for_updates` and `releases.include_prerelease` mean `true`. A missing `format_version` is version 0. A successful install writes the installation block, preserves existing user settings, and updates only the installation metadata and the required format version. A failed install does not write a new tag. If the programs were installed but the metadata could not be saved, the installer reports failure.
- **Scope / exclusions:** EP-20 locked decisions 2026-12-19, items 1, 3, 4, and 7, plus the same-day REL-03 clarifications for preserved settings and a failed metadata save. No `curbpack-install.txt`. No Packs v2 field. Current loader. EP-22 is not required. REL-01 and REL-02 are later stories. How a release is judged newer is not this story. No rollback.
- **Baseline:** Not run for this story. Read 2026-12-19: the installer scripts do not write `installation`. `discovery/studio.py` `validate_studio_config` accepts only `bind`, `model`, `prompts`, `paths`, and `researcher_mode`, and rejects unknown keys. `CREATED_STUDIO` has no `format_version`, `installation`, or `releases`. Installer tests use fixture downloads and a temporary destination. They do not set a fixture `HOME` today.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | APPROVED |
| Approved by | Maintainer LEVEL 1, 2026-12-19. REL-03 plan approved from the recorded R05 and R06 completions. Resume authorized 2026-12-19 after the workflow change. |
| Current task | Task 2 — the installer writes installation only after success |
| Last completed task | Task 1 — load and create the release settings |
| Last verified tests | `python3 -m unittest tests.test_rel03_studio_file tests.test_sys03_door.StudioConfigTest`: Ran 19 tests, OK. `make test`: Summary: 906 PASS, 0 FAIL. |
| Last checkpoint commit | 6ef6baf6b1f329f0f0c1fcd08414a08b9c80c6ed |
| RED commit | 6ef6baf6b1f329f0f0c1fcd08414a08b9c80c6ed |
| Locked tests | tests/test_rel03_studio_file.py |
| Test model | Grok |
| Code model | Grok |
| Planted fault | Changed missing-release default from `True` to `False`. `python3 -m unittest tests.test_rel03_studio_file.Rel03StudioFileTest.test_rel3_r01_missing_release_keys_mean_true_and_bytes_stay -v` — FAILED (failures=4), `AssertionError: False is not True`. Restored `True`. |
| Requirements | Story REL-03 REL3-R01–REL3-R08. No `docs/req/` document. |
| Packs v2 | Not applicable. No Pack, Requirement, Claim, signature, or run-result field. |
| Blockers | None |
| **Exact next action** | Task 2: write the installer RED tests, then lock them. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| REL3-R01 | REL3-R01 | Load a user file with neither release key. Both values are `true`. Bytes unchanged. | DRAFT |
| REL3-R02 | REL3-R02 | Create the user file. `format_version` is 1. Both release keys are written `true`. The product file does not contain them. | DRAFT |
| REL3-R03 | REL3-R03 | A product file that names `installation` or either release key is rejected. The user file is unchanged. | DRAFT |
| REL3-R04 | REL3-R04 | Load `check_for_updates` `false`. Bytes unchanged. The start-time evidence that installed Studio and installed standalone `curbcheck` make no request is REL-01, which starts after this story. | DRAFT |
| REL3-R05 | REL3-R05 | Successful install, including a manual SYS-05 run, writes `format_version` 1, `installation.tag`, `published_at`, `directory`, and `programs`. `published_at` comes from `GET /repos/RI-SE/curbpack/releases/tags/<tag>`. Existing `bind`, `model`, `prompts`, `paths`, `researcher_mode`, `releases.check_for_updates`, and `releases.include_prerelease` stay. A missing user file is created with the current created-file blocks plus those new fields. A later Studio settings save keeps `installation`, `format_version`, and `releases`. Only installation metadata and `format_version` change on install. No `curbpack-install.txt`. | DRAFT |
| REL3-R06 | REL3-R06 | Failed install leaves `installation.tag` and `published_at`. If a program file was already replaced, the new tag is still not written. If the programs were installed but the user file could not be saved, the installer reports failure and does not report success. No rollback. | DRAFT |
| REL3-R07 | REL3-R07 | A user file with no `installation` block is not an installed release. No guessed tag. The start-time evidence that no update is offered is REL-01. | DRAFT |
| REL3-R08 | REL3-R08 | User file with no `format_version` loads as version 0. Bytes unchanged. | DRAFT |

## Tasks

### Task 0 — approve this plan

**Inputs / contracts:** `docs/agile/epics/20-release-check/EPIC.md`, the REL-03 story, `docs/reference/configuration.md`, `discovery/studio.py`.
**Change files:** this plan and the REL-03 story. The epic records the same two clarifications.
**Acceptance / stop:** the maintainer approves this plan, or sends it back. No product code.

- [x] EP-20 decisions locked 2026-12-19.
- [x] REL-03 story completions for preserved settings and failed metadata save accepted 2026-12-19.
- [x] Plan checked against the story acceptance criteria.
- [x] Independent plan review, paths only, reviewer edits nothing.
- [x] One re-review after the first blocking findings.
- [x] `python3 scripts/check_story_plan.py REL-03 --phase draft` has been run. `--phase ready` only after approval, and only as the gate before Build.
- [x] Maintainer approved this plan on 2026-12-19.

### Task 1 — load and create the release settings

**Requirements:** REL3-R01, REL3-R02, REL3-R03, REL3-R04, REL3-R07, REL3-R08
**Files:** `discovery/studio.py` current loader and writer, including `user_from_form` and `save_user_studio`, `app/studio_model.py` settings save, `tests/test_rel03_studio_file.py`. Current loader, not EP-22. Accept `format_version`, `installation`, and `releases` on the user file. The product file still cannot set those keys. A missing `releases.check_for_updates` or `releases.include_prerelease` means `true`. A missing `format_version` is version 0. Load does not rewrite the file. A Studio-created user file writes `format_version` 1 and both release keys `true`. That created user-file document is distinct from any document written to a product `curbpack-studio.json`. Existing tests that write a product file keep a product document without `installation` or `releases`. A user file with no `installation` block is not an installed release and invents no tag. Saving user settings from the Studio form keeps existing `installation` and `releases`, and writes `format_version` 1. REL3-R04 and REL3-R07 start-time request and update behavior stay REL-01. REL-01 R7 covers Studio with `check_for_updates` `false`. REL-01 also covers standalone `curbcheck` with that value `false`.
**Test first:** `python3 -m unittest tests.test_rel03_studio_file`. Expected RED: `format_version`, `installation`, or `releases` is rejected as an unknown key, missing release keys are not `true`, a created user file omits `format_version` 1 or either release key, a missing `format_version` is rejected or treated as version 1, load changes the file bytes, a product file that names those keys is accepted, `check_for_updates` `false` is not loaded as `false`, a missing `installation` block invents a tag, or a Studio settings save drops `installation` or `releases`, or fails to write `format_version` 1. Import failures are not RED. The red commit also updates any existing product-file fixture that would otherwise gain `installation` or `releases`.
**Validation:** `python3 -m unittest tests.test_rel03_studio_file`, existing studio-config tests in `tests/test_sys03_door.py`, and `make test`.
**Stop if:** a created file would omit `format_version` 1, a missing `format_version` would be rejected, load would rewrite the file, the product file would accept `installation` or either release key, or a Studio settings save would drop `installation`, `format_version`, or `releases`.

- [x] IMPL-START: REL3-R01, REL3-R02, REL3-R03, REL3-R04, REL3-R07, REL3-R08. Files: `discovery/studio.py`, `app/studio_model.py`, `tests/test_rel03_studio_file.py`. Test: `python3 -m unittest tests.test_rel03_studio_file`. Test model Grok.
- [x] RED observed for the missing defaults or the missing rejection.
- [x] When a new test was added: it was reviewed against the story and committed as the lock.
- [x] Code written with locked test paths unchanged. The same model family may write the tests and the code. Test model Grok. Code model Grok.
- [x] One planted fault was caught by the locked test and then reverted.
- [x] Minimal implementation and GREEN verified.
- [x] Relevant regressions and code review complete.
- [x] Checkpoint saved and the green commit created.

### Task 2 — the installer writes installation only after success

**Requirements:** REL3-R05, REL3-R06
**Files:** `scripts/install/unix.sh`, `scripts/install/windows.ps1`, `tests/test_installers.py`, `tests/installers-windows.ps1`. Unix tests set a fixture `HOME`. Windows tests set a fixture `USERPROFILE`. The existing installer setups gain that fixture home, so current success cases do not write the real user file. The user file is `$HOME/.curbpack/curbpack-studio.json` on Unix and `%USERPROFILE%\.curbpack\curbpack-studio.json` on Windows. The Unix installer remains a standalone `sh` script and does not require Python, matching SYS-05. It reads and writes the user JSON itself. The Windows installer remains the existing PowerShell script. The installer reads `published_at` from `GET https://api.github.com/repos/RI-SE/curbpack/releases/tags/<tag>` before replacing programs. Tests fixture that URL and the asset downloads. They do not call live GitHub. The current Unix curl fixture copies asset basenames; the red commit extends it so that tags URL returns fixture JSON with `published_at`. Windows `Invoke-RestMethod` returns that fixture `published_at` for the tags URL. The red commit updates `test_pinned_version_is_used_for_every_download` and the Windows assertion that every recorded URL contains `/releases/download/`, so the tags request is expected and is not live GitHub. If `published_at` is missing or invalid, the installer reports failure, replaces no program, and does not write a successful installation block. After programs are in place, a successful run writes `format_version` 1 and the `installation` block. If no user file exists, the installer creates one with the current created-file `bind`, `model`, `prompts`, `paths`, and `researcher_mode`, plus `format_version` 1, `installation`, and both release keys `true`. Existing `bind`, `model`, `prompts`, `paths`, `researcher_mode`, and `releases` values stay. A checker-only install writes `installation.programs` naming only the selected programs. The metadata-save failure case lets the program files install, then makes the user-file write fail, including a replace through a temporary file in that directory. The installer then reports failure and does not report success. No rollback. A bad checksum still replaces no program and writes no new tag. A failure after one program file was already replaced still does not write the new tag.
**Test first:** `python3 -m unittest tests.test_installers` and, when PowerShell starts, the Windows installer script. Expected RED: a successful fixture install leaves no `installation` block, omits `format_version` 1 or `published_at`, resets an existing user setting, writes a partial user file that Studio would reject, writes `curbpack-install.txt`, a failed checksum writes a new tag, a failure after one program file was replaced writes the new tag, or a successful program install whose user-file write fails still reports success. Import failures are not RED. The red commit includes the fixture and assertion updates named above.
**Validation:** existing installer tests. Windows script when PowerShell starts. `make test-installers` and `make test`.
**Stop if:** a successful install would reset existing user settings, a failed install would write the new tag, or a failed metadata save would report success.

- [ ] RED observed for the missing installation block.
- [ ] When a new test was added: it was reviewed against the story and committed as the lock.
- [ ] Code written with locked test paths unchanged. The same model family may write the tests and the code. Test model Grok.
- [ ] One planted fault was caught by the locked test and then reverted.
- [ ] Minimal implementation and GREEN verified.
- [ ] Relevant regressions and code review complete.
- [ ] Checkpoint saved and the green commit created.

## Work log

- **2026-12-19 / Task 0:** Drafted from the locked EP-20 decisions. No product code. No tests run.
- **2026-12-19 / Task 0:** REL3-R06 no longer requires that a failed install leaves the programs unpartial. A failed install still does not write the new tag. No product code. No tests run.
- **2026-12-19 / Task 0:** `format_version` 1 and `installation.published_at` were locked. A missing `format_version` is version 0. No product code. No tests run.
- **2026-12-19 / Task 0:** Maintainer accepted two REL-03 story completions. REL3-R05 preserves existing user settings and updates only installation metadata and `format_version`. REL3-R06 reports failure when the programs were installed but the metadata could not be saved. Plan rewritten for those Then-clauses, the current loader's unknown-key rejection, fixture `HOME`, and fixture `published_at`. Plan status DRAFT. No product code. No tests run.
- **2026-12-19 / Task 0:** `python3 scripts/check_story_plan.py REL-03 --phase draft` returned `OK: /Users/DanielFl/Documents/aProjects/aslak/curbpack/plan/REL-03.md (draft; structural contract only; actual test/security evidence is not verified)`. Independent plan review found blocking gaps: `published_at` had no named GitHub source; a first install with no user file was unspecified; a Studio settings save could drop `installation`; Windows tests named `HOME` instead of `USERPROFILE`. Plan updated for those findings. No product code. No tests run.
- **2026-12-19 / Task 0:** Re-review found remaining gaps: existing installer fixtures still assumed only asset downloads; the Unix installer had no stated rule against requiring Python; a created user file was not kept distinct from a product-file document. Those plan gaps were then closed. The Unix installer stays standalone `sh` and does not require Python. No third review. Plan status DRAFT. No product code. No tests run.
- **2026-12-19 / Task 0:** Maintainer LEVEL 1 approved the REL-03 plan. Plan status APPROVED. No product code. No tests run.
- **2026-12-19 / Task 1:** IMPL-START. REL3-R01, REL3-R02, REL3-R03, REL3-R04, REL3-R07, REL3-R08. Test model Grok. Code model Composer.
- **2026-12-19 / Task 1 RED:** `python3 -m unittest tests.test_rel03_studio_file` ran 8 tests and failed with 6 errors. `test_rel3_r01_missing_release_keys_mean_true_and_bytes_stay` raised `KeyError: 'releases'`. `test_rel3_r02_created_user_file_writes_format_version_and_both_keys` raised `KeyError: 'format_version'`. `test_rel3_r04_check_for_updates_false_loads_and_bytes_stay` raised `ModelError: curbpack-studio.json: field releases: expected one of ['bind', 'model', 'prompts', 'paths']`. `test_load_accepts_format_version_1_and_installation` raised `ModelError: curbpack-studio.json: field format_version: expected one of ['bind', 'model', 'prompts', 'paths']`. `test_rel3_r08_missing_format_version_is_version_0_and_bytes_stay` raised `KeyError: 'format_version'`. `test_studio_settings_save_keeps_installation_and_releases` raised `KeyError: 'format_version'`. Those failures are the missing Task 1 loader and writer behavior. They are not import or setup failures. `test_rel3_r03_product_file_cannot_set_installation_or_release_keys` and `test_rel3_r07_missing_installation_invents_no_tag` already passed. No product code.
- **2026-12-19 / Task 1 test re-review:** Independent read-only review of `tests/test_rel03_studio_file.py`. No Critical findings. Important: REL3-R01 loads only a file with no `releases` object, so a loader that defaults both keys only when `releases` is absent would pass; REL3-R07 already passes and does not show the story start; REL3-R03 already passes on the current product-file loader. Minor: `format_version` equality accepts booleans; REL3-R04 does not assert loaded `include_prerelease`; REL3-R02 does not re-check the current required user-file blocks. No third review. Task 1 is BLOCKED. Tests are not locked. No product code.
- **2026-12-19 / Task 1 resume:** Workflow change `a3c59fb0930f322a0bb23fdbaf9038b492033e68`. Plan status APPROVED. Task 1 reopened. Tests aligned to the story: REL3-R01 now covers a missing `releases` object, an empty object, and each omitted key; REL3-R02 checks integer `format_version` and the current required blocks; REL3-R03 also rejects product-file `format_version`; REL3-R04 asserts `include_prerelease`; REL3-R07 checks unchanged bytes; REL3-R08 checks integer `0`. REL3-R04 and REL3-R07 start-time behavior stays REL-01. `python3 scripts/check_story_plan.py REL-03 --phase ready` — OK. `python3 -m unittest tests.test_rel03_studio_file -v` ran 8 tests and failed with 9 errors. Failures are the missing loader and writer behavior: `KeyError: 'releases'`, `KeyError: 'format_version'`, and `ModelError` for unknown `releases` or `format_version`. REL3-R03 and REL3-R07 already pass. Independent test review `fd5bcbcf-7e3c-49d5-b27a-c673d730acfb`: no Critical or Important. Minors recorded: boolean `format_version` on two assertions, later tightened; REL3-R02 does not reload the created file; settings save does not call `_save_studio`. Tests are ready to lock. No product code.
- **2026-12-19 / Task 1 RED lock:** Commit `6ef6baf6b1f329f0f0c1fcd08414a08b9c80c6ed` contains `tests/test_rel03_studio_file.py` and this work log. The failure is the missing Task 1 loader and writer behavior.
- **2026-12-19 / Task 1 GREEN:** Code model Grok. `discovery/studio.py` loads `format_version`, `installation`, and `releases` on the user file. Missing release keys mean `true`. Missing `format_version` is `0`. Load does not rewrite bytes. `save_user_studio` writes `format_version` 1, defaults both release keys to `true`, and keeps existing `installation` and `releases`. Product-file validation is unchanged. A partial `installation` block loads and does not invent missing fields. `python3 -m unittest tests.test_rel03_studio_file tests.test_sys03_door.StudioConfigTest` — Ran 19 tests, OK. `make test` — Summary: 906 PASS, 0 FAIL. Planted fault: missing-release default `True` changed to `False`. `python3 -m unittest tests.test_rel03_studio_file.Rel03StudioFileTest.test_rel3_r01_missing_release_keys_mean_true_and_bytes_stay -v` — FAILED (failures=4), `AssertionError: False is not True`. Restored `True`. Locked tests match `6ef6baf6b1f329f0f0c1fcd08414a08b9c80c6ed`. Code review `53e4b0fd-d968-442d-a82d-36f0bad7f29e` Important: partial `installation` rejected on load. Fixed in `_installation_block`. Unrelated dirty docs were not part of this step. Re-review `e7ca3eb9-0f44-43a1-a948-1c2b363c3df7`: no Critical or Important. Minors left: any integer `format_version` loads; `"releases": null` is treated as omitted; `created_studio_config()` still omits the new keys; locked tests do not load a partial installation block.
