# CFG-01 — Studio settings have one class

## Summary

- **Story:** `docs/agile/epics/done/22-config-classes/stories/done/CFG-01-studio-config-class.md`
- **Goal:** `CurbpackStudioConfig` is the only reader and the only writer of `~/.curbpack/curbpack-studio.json` and `<product-repo>/curbpack-studio.json`. The two documents stay separate. A reader returns the project value, otherwise the user value, otherwise the built-in default. A writer names the target. The user file uses the same `Document` load and save as the other versioned files. A missing `format_version` is version 0. Load does not write. A save writes the current format version.
- **Scope / exclusions:** CFG-01 only. CFG-03 owns the upgrade dialog on save. CFG-02, CLN-01, and CLN-02 are later. The installer scripts stay the REL-03 writers of `installation`. The product file still cannot set `format_version`, `installation`, or `releases`. No new config key. No Packs v2 field. Existing REL-03, SYS-03, and release tests stay.
- **Baseline:** `python3 -m unittest tests.test_rel03_studio_file tests.test_sys03_door.StudioConfigTest -q` — Ran 19 tests in 1.021s, OK. Observed 2026-12-22 on `2c0bcc961e29475b4c4534675745ae9a707f3f86`.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | DONE |
| Approved by | Maintainer 2026-12-22: finish CFG-01 and CFG-03 before CLN-01 and CLN-02; continue without a further approval stop |
| Current task | Task 1 — CurbpackStudioConfig loads and saves both files |
| Last completed task | Task 1 — CurbpackStudioConfig loads and saves both files |
| Last verified tests | python3 -m unittest tests.test_cfg01_studio_config tests.test_rel03_studio_file tests.test_sys03_door.StudioConfigTest tests.test_rel03_installation_status -v — Ran 37 tests, OK. make test — Summary: 1129 PASS, 0 FAIL |
| Last checkpoint commit | 5b6005f50b7e6a5fccf4b5eff5bf1cee5e7f3d2b |
| RED commit | b3d22abb795a1b8476be7292dcf779f224602c63 |
| Locked tests | tests/test_cfg01_studio_config.py |
| Test model | Grok 4.7 |
| Code model | Grok 4.7 |
| Planted fault | CurbpackStudioConfig.load built UserStudioFile from read_json instead of UserStudioFile.from_file. python3 -m unittest tests.test_cfg01_studio_config -v — Ran 14 tests in 0.567s, FAILED (failures=3, errors=1). test_missing_format_version_is_version_0_and_load_does_not_write: AssertionError: False is not true. test_remaining_studio_readers_do_not_load_a_user_file_the_class_rejects: ModelError not raised. Restored. |
| Requirements | CFG1-R01, CFG1-R02, CFG1-R03 on the story. No docs/req document. |
| Packs v2 | not applicable. Studio files are not Packs v2 documents. |
| Blockers | None |
| **Exact next action** | No further implementation step remains. CFG-01 is done. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| CFG1-R01 | CFG-01 one class loads both files; documents stay separate; reader returns project, else user, else default; no other module reads either file | `tests/test_cfg01_studio_config.py` | VERIFIED |
| CFG1-R02 | CFG-01 a write names user or project; only that file is written; project write rejects a disallowed key; no other module writes either file | `tests/test_cfg01_studio_config.py` | VERIFIED |
| CFG1-R03 | CFG-01 missing `format_version` is version 0; class applies its upgrade steps; save writes current format version; living pages still name the class | `tests/test_cfg01_studio_config.py` plus `docs/reference/workspace.md`, `docs/reference/configuration.md`, `docs/agile/epics/02-modularize-studio/CURBPACK_ARCHITECTURE.md` | VERIFIED |

## Current behavior

`CurbpackStudioConfig` loads the user file with `UserStudioFile.from_file` and the product file with `validate_project_studio`. Missing user `format_version` is version 0. Load does not write. A user save writes the current format through `Document.save`. `load_user_studio` still returns the REL-03 dict, including `format_version` 0 when the key is absent. Project-only load and save do not read the user file. `_write_release_settings` saves the stored user document, so a `$NAME` API key stays.

REL-03 remains: a missing user `format_version` loads as version 0; load does not rewrite bytes; a Studio save writes `format_version` 1; the product file cannot set `format_version`.

## Decisions recorded for this plan

- Maintainer 2026-12-22: finish CFG-01 and CFG-03 before CLN-01 and CLN-02. Use the established `Document` mechanism. No separate Studio Config versioning. Keep decided contracts and existing tests. Continue without a further approval stop unless a design decision is missing.
- The user file is the versioned Studio document. `CurbpackStudioConfig` loads it with `Document.from_file`. Convert 0 to 1 sets `format_version` 1 in memory and sets `upgraded`. The file stays unchanged.
- The product file stays an override document. REL-03 and `docs/reference/workspace.md` keep `format_version` off that file. The class still loads and saves it. Product load does not run `Document.from_file` convert, because that convert would put `format_version` on the override document. A stored `format_version` on the product file is still rejected. A product write still rejects a key the product file cannot hold.
- `load_user_studio` keeps the REL-03 dict, including `format_version` 0 when the key is absent, so the existing tests stay.
- CFG-01 save of the user file still writes the current format, as REL-03 already requires. That save passes `do_upgrade=True` so `Document.save` writes a dirty upgraded user file. CFG-03 adds the upgrade ask and stops that silent upgrade write.
- Installer scripts stay outside this story. They already write the user file after a successful install.

## Tasks

### Task 0 — derive and approve requirements and plan

**Inputs / contracts:** CFG-01 story; EP-22; GEN-01 `Document`; REL-03; `docs/reference/workspace.md`; `docs/reference/configuration.md`; `discovery/studio.py`.
**Change files:** `plan/CFG-01.md`.
**Acceptance / stop:** requirements traced; conflicts recorded; plan reviewed.

- [x] Requirements derived from the story.
- [x] Baseline observed.
- [x] Maintainer authorized implementation 2026-12-22 without a further approval stop.
- [x] Plan review approved. Advisory notes recorded. No blocking finding.

### Task 1 — CurbpackStudioConfig loads and saves both files

**Requirements:** CFG1-R01, CFG1-R02, CFG1-R03
**Files:** `models/pydantic/studio.py`; `models/pydantic/__init__.py`; `discovery/studio.py`; `app/studio_model.py`; `app/server.py`; `common/releases.py`; `studio/review/impl/items.py`; the three living pages named in CFG1-R03; `tests/test_cfg01_studio_config.py`.
**Test first:** `python3 -m unittest tests.test_cfg01_studio_config -v`. Expected RED: `CurbpackStudioConfig` is missing; a production studio-file read still uses `read_json`; a write still uses `write_json`; a user file without `format_version` is not loaded as version 0 through the class.
**Validation:** `python3 -m unittest tests.test_cfg01_studio_config tests.test_rel03_studio_file tests.test_sys03_door.StudioConfigTest tests.test_rel03_installation_status -v` and `make test`.
**Stop if:** a production studio-file read or write still bypasses the class; a REL-03 or SYS-03 studio test fails; the product file gains `format_version`; or a living page no longer names the class.

- [x] RED observed for the intended behavior.
- [x] Test reviewed against the story and committed as the lock.
- [x] Code written with locked test paths unchanged.
- [x] One planted fault was caught by the locked test and then reverted.
- [x] Minimal implementation and GREEN verified.
- [x] Relevant regressions and code review complete.
- [x] Checkpoint saved and the green commit created.

## Work log

- **2026-12-22 / Task 0:** Read CFG-01, EP-22, GEN-01 `Document`, REL-03, workspace.md §4, `discovery/studio.py`, `app/studio_model.py`, `app/server.py` `_write_release_settings`, and `common/releases.py`. Baseline: `python3 -m unittest tests.test_rel03_studio_file tests.test_sys03_door.StudioConfigTest -q` — Ran 19 tests in 1.021s, OK. `python3 scripts/check_story_plan.py CFG-01 --phase draft` — OK. Plan review `137a080d-d0d9-4728-b8a7-a5299230b25f` approved. Advisory: CFG-01 user save writes without the CFG-03 ask; product load must not convert `format_version` onto the override file. No product code.
- **2026-12-22 / Task 1 RED:** Test writer: Grok 4.7. `python3 -m unittest tests.test_cfg01_studio_config -v` — Ran 14 tests in 0.021s, FAILED (failures=13). Failures: `CurbpackStudioConfig` is missing, and `save_user_studio` still writes a user file whose `format_version` prefix is truncated. `test_living_pages_name_the_class` already passed. That is the missing CFG-01 behavior. First review `afdb9870-c655-4427-81b8-4f1c5eff97a4` required remaining Studio page, product-file, and release-settings observations. Directed re-review closed the release-settings writer and left the Studio view and `load_project_studio` observations open. Those observations were added. No second full review. RED commit `b3d22abb795a1b8476be7292dcf779f224602c63`. Locked tests: `tests/test_cfg01_studio_config.py`.
- **2026-12-22 / Task 1 GREEN:** Code writer: Grok 4.7. User file loads through `UserStudioFile.from_file`. Product file stays an override document. REL-03 save of an unchanged version-0 user file writes `format_version` 1. First GREEN of the locked tests passed. REL-03 `test_studio_settings_save_keeps_installation_and_releases` then failed with `KeyError: 'format_version'` because `Document.save` skipped an unchanged upgraded object. `save_user` now marks that object dirty before save. `python3 -m unittest tests.test_cfg01_studio_config tests.test_rel03_studio_file tests.test_sys03_door.StudioConfigTest tests.test_rel03_installation_status -v` — Ran 37 tests in 3.457s, OK.
- **2026-12-22 / Task 1 planted fault:** `CurbpackStudioConfig.load` built `UserStudioFile` from `read_json` instead of `UserStudioFile.from_file`. `python3 -m unittest tests.test_cfg01_studio_config -v` — Ran 14 tests in 0.567s, FAILED (failures=3, errors=1). `test_missing_format_version_is_version_0_and_load_does_not_write` failed: `AssertionError: False is not true`. `test_remaining_studio_readers_do_not_load_a_user_file_the_class_rejects` failed: `ModelError not raised`. Restored `UserStudioFile.from_file`.
- **2026-12-22 / Task 1 review:** Full review `bf372a77-16b0-4084-a75f-db7c86af56a7` blocked. `_write_release_settings` saved the env-resolved `load_user_studio()` dict and could drop or refuse a `$NAME` API key. Project-file load and save also loaded `Path.home()`'s user file. Both were fixed in scope. `_write_release_settings` now dumps the stored class document. Project helpers call `CurbpackStudioConfig.load(..., include_user=False)`. Directed re-review `63831f39-fde8-49cd-913d-771559cb73e0` closed both findings and approved. Advisory: unused imports; `UserStudioFile.from_file` copies the base method; `value()` covers nested keys. After the fixes: `python3 -m unittest tests.test_cfg01_studio_config tests.test_rel03_studio_file tests.test_sys03_door.StudioConfigTest tests.test_rel03_installation_status -v` — Ran 37 tests, OK. `make test` — Summary: 1129 PASS, 0 FAIL. Locked tests unchanged from the RED commit.
- **2026-12-22 / Task 1 close:** Green commit `5b6005f50b7e6a5fccf4b5eff5bf1cee5e7f3d2b`. `python3 scripts/check_story_plan.py CFG-01 --phase checkpoint` — OK. Story archived at `docs/agile/epics/done/22-config-classes/stories/done/CFG-01-studio-config-class.md`. CFG-03 is next.
