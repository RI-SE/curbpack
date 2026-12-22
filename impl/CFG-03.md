# CFG-03 — A save asks before it upgrades the file

## Summary

- **Story:** `docs/agile/epics/done/22-config-classes/stories/done/CFG-03-upgrade-on-save.md`
- **Goal:** A Studio save of a user studio file whose `format_version` is older than the class asks before it writes the current format. The dialog recommends the upgrade. Decline leaves the file unwritten and drops that save. Accept writes through the loaded `UserStudioFile`. The product studio file has no `format_version` and does not ask.
- **Scope / exclusions:** CFG-03 only. CFG-01 already made `CurbpackStudioConfig` the studio-file owner. GEN-01 already asks before a dirty upgraded `curbpack.json` save. CFG-02 remaining `curbpack.json` ownership is later and is not this story. The product studio file cannot set `format_version`. Installer scripts stay REL-03 writers. REL-03 and CFG-01 tests that call `save_user_studio` directly stay. No new config key. No Packs v2 field. No separate Studio Config versioning.
- **Baseline:** `python3 -m unittest tests.test_cfg01_studio_config tests.test_rel03_studio_file tests.test_gen01_curbpack -q` — Ran 38 tests in 4.580s, OK. Observed 2026-12-22 on `c17f3db`. A Studio POST `/studio` `save_user` of a user file without `format_version` currently writes `format_version` 1 and does not show `Save in the current format`.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | DONE |
| Approved by | Maintainer 2026-12-22: finish CFG-01 and CFG-03 before CLN-01 and CLN-02; continue without a further approval stop |
| Current task | Task 1 — A Studio save asks before it upgrades the user studio file |
| Last completed task | Task 1 — A Studio save asks before it upgrades the user studio file |
| Last verified tests | .venv/bin/python -m unittest tests.test_cfg03_upgrade_on_save tests.test_cfg01_studio_config tests.test_rel03_studio_file tests.test_sys03_door.StudioConfigTest tests.test_gen01_curbpack -v — Ran 55 tests in 8.549s, OK. make test — Summary: 1135 PASS, 0 FAIL |
| Last checkpoint commit | 1bc9d899ce8be6b46c6600f1b2a896af17b7cd86 |
| RED commit | 6b7489420075d38f4827019533870ab2472ed382 |
| Locked tests | tests/test_cfg03_upgrade_on_save.py |
| Test model | Grok 4.7 |
| Code model | Grok 4.7 |
| Planted fault | `_save_studio` passed `do_upgrade=True` instead of `confirm_upgrade_from_form(form)`. `.venv/bin/python -m unittest tests.test_cfg03_upgrade_on_save -v` — Ran 6 tests in 3.190s, FAILED (failures=3). `test_studio_save_of_an_older_user_file_asks_and_does_not_write`: AssertionError: `'Save in the current format' not found`. Restored `confirm_upgrade_from_form(form)`. |
| Requirements | CFG3-R01, CFG3-R02, CFG3-R03 on the story. No docs/req document. |
| Packs v2 | not applicable. Studio files are not Packs v2 documents. |
| Blockers | None |
| **Exact next action** | No further implementation step remains. CFG-03 is done. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| CFG3-R01 | CFG-03 an upgraded user studio object asks; the dialog recommends the upgrade; the file stays the older format until accept | `tests/test_cfg03_upgrade_on_save.py` | VERIFIED |
| CFG3-R02 | CFG-03 decline does not write the file and does not keep that save's changes | `tests/test_cfg03_upgrade_on_save.py` | VERIFIED |
| CFG3-R03 | CFG-03 accept writes through that same object; the file is the current format; no other module writes it | `tests/test_cfg03_upgrade_on_save.py` | VERIFIED |

## Current behavior

CFG-01 loads the user file with `UserStudioFile.from_file`. A missing `format_version` sets `upgraded`. Load does not write. Studio POST `/studio` `save_user` and the release-dialog POST now ask before they rewrite an older user file. Decline leaves the file unwritten and drops that save. Accept writes through the loaded `UserStudioFile`. Direct `save_user_studio` still writes the current format. Creating a missing user file does not ask. The product studio file still has no `format_version`.

GEN-01 already owns the ask for `curbpack.json`. `studio/upgrade.py` owns the dialog, decline, revert, and the session checkbox. `Document.save` does not ask. The product studio file has no `format_version`. A product save does not convert that file.

REL-03 remains: load of a missing user `format_version` is version 0 and does not rewrite; a created user file writes `format_version` 1. Direct `save_user_studio` calls in the existing tests still write the current format.

## Decisions recorded for this plan

- Maintainer 2026-12-22: finish CFG-01 and CFG-03 before CLN-01 and CLN-02. Use the established `Document` mechanism. No separate Studio Config versioning. Keep decided contracts and existing tests. Continue without a further approval stop unless a design decision is missing.
- The configuration file this story still has to cover is the user studio file. `CurbpackConfig` already asks on a dirty upgraded `curbpack.json` save. The product studio file cannot set `format_version`, so a product save does not ask.
- The save loads the user file through `CurbpackStudioConfig` and checks that loaded `UserStudioFile`. That is the same GEN-01 Studio save path used for `curbpack.json`. The class keeps `upgraded`, `dirty`, and the load path.
- The caller asks. `Document.save` does not ask. Reuse `studio/upgrade.py`: recommend the upgrade, decline does not write, revert when the object has a load path, and the session checkbox.
- A Studio user save and a release-settings save of an upgraded user file ask. Direct `save_user_studio` keeps writing the current format so the existing REL-03 and CFG-01 tests stay. Creating a missing user file is not an upgrade and does not ask.
- CFG-01 save currently passes `do_upgrade=True`. CFG-03 stops that silent upgrade write on the Studio person-facing saves.
- POST `/studio` and the release-dialog POST must be able to return the upgrade ask page. Those callers use the GEN-01 HTTP form answers `confirm_upgrade_from_form` and `form_upgrade_answer`. They do not use the default `show_upgrade_dialog`, which returns no.
- Studio loads `CurbpackStudioConfig` per request. The save checks that loaded user object. This story does not add a process-lifetime singleton.
- CFG3-R02 follows GEN-01 decline: the file is not written and that save's changes are not kept.

## Tasks

### Task 0 — derive and approve requirements and plan

**Inputs / contracts:** CFG-03 story; EP-22; CFG-01; GEN-01 `Document` and `studio/upgrade.py`; REL-03; `docs/reference/workspace.md`; `models/pydantic/studio.py`; `app/studio_model.py`; `app/server.py`.
**Change files:** `plan/CFG-03.md`.
**Acceptance / stop:** requirements traced; conflicts recorded; plan reviewed.

- [x] Requirements derived from the story.
- [x] Baseline observed.
- [x] Plan review complete.
- [x] Maintainer authorization 2026-12-22 recorded after the plan review.

### Task 1 — A Studio save asks before it upgrades the user studio file

**Requirements:** CFG3-R01, CFG3-R02, CFG3-R03
**Files:** `models/pydantic/studio.py`; `discovery/studio.py`; `app/studio_model.py`; `app/studio_page.py`; `app/server.py`; `tests/test_cfg03_upgrade_on_save.py`.
**Test first:** `python3 -m unittest tests.test_cfg03_upgrade_on_save -v`. Expected RED: a Studio user save of a file without `format_version` writes the current format and shows no upgrade dialog. The same lock observes decline and accept.
**Validation:** `python3 -m unittest tests.test_cfg03_upgrade_on_save tests.test_cfg01_studio_config tests.test_rel03_studio_file tests.test_sys03_door.StudioConfigTest tests.test_gen01_curbpack -v` and `make test`.
**Stop if:** a Studio save of an older user file writes without asking; decline writes the file; accept writes from a module other than the loaded object; a REL-03, CFG-01, or GEN-01 curbpack test fails; or the product file gains `format_version`.

- [x] RED observed for the intended behavior.
- [x] Test reviewed against the story and committed as the lock.
- [x] Code written with locked test paths unchanged.
- [x] One planted fault was caught by the locked test and then reverted.
- [x] Minimal implementation and GREEN verified.
- [x] Relevant regressions and code review complete.
- [x] Checkpoint saved and the green commit created.

## Work log

- **2026-12-22 / Task 0:** Read CFG-03, EP-22, CFG-01, GEN-01 upgrade-on-save, `studio/upgrade.py`, `models/pydantic/studio.py`, `app/studio_model.py`, and `app/server.py` `_write_release_settings`. Baseline: `python3 -m unittest tests.test_cfg01_studio_config tests.test_rel03_studio_file tests.test_gen01_curbpack -q` — Ran 38 tests in 4.580s, OK. Observed Studio POST `/studio` `save_user` of a user file without `format_version`: redirect `/studio?repo=widget&saved=user`, no `Save in the current format`, file written with `format_version` 1. That is the missing CFG-03 behavior. Plan review `08e0ee17-6db7-4a6c-a4bf-8c016ed92c24` approved. Advisory: POST `/studio` and the release dialog must be able to return the ask page; lock decline and accept; keep the per-request load; CFG3-R02 follows GEN-01 decline. No product code.
- **2026-12-22 / Task 1 RED:** Test writer: Grok 4.7. `python3 scripts/check_story_plan.py CFG-03 --phase ready` — OK. `.venv/bin/python -m unittest tests.test_cfg03_upgrade_on_save -v` — Ran 6 tests in 3.179s, FAILED (failures=4). Failures: `'Save in the current format' not found` on the Studio user save, decline, accept, and the release-settings save. `test_product_save_does_not_ask_to_upgrade` and `test_studio_accept_does_not_write_a_user_file_the_class_rejects` already passed. That is the missing CFG-03 ask. First review `162ef1f1-c461-4d8f-a9a4-559784798f2a` required a remaining-writer observation on the accept path. That observation was added. Directed re-review `282479b9-cc47-40ea-ab6d-69038240c023` closed the finding. Advisory: assert the older-format question; lock release-settings decline and accept; drop the weak `127.0.0.1` decline check. No product code. RED commit `6b7489420075d38f4827019533870ab2472ed382`. Locked tests: `tests/test_cfg03_upgrade_on_save.py`.
- **2026-12-22 / Task 1 GREEN:** Code writer: Grok 4.7. Studio POST `/studio` `save_user` and the release-dialog POST ask through `studio/upgrade.py` before they rewrite an older user file. Direct `save_user_studio` still writes the current format. `.venv/bin/python -m unittest tests.test_cfg03_upgrade_on_save tests.test_cfg01_studio_config tests.test_rel03_studio_file tests.test_sys03_door.StudioConfigTest tests.test_gen01_curbpack -v` — Ran 55 tests in 8.549s, OK. Locked tests unchanged from the RED commit.
- **2026-12-22 / Task 1 planted fault:** `_save_studio` passed `do_upgrade=True` instead of `confirm_upgrade_from_form(form)`. `.venv/bin/python -m unittest tests.test_cfg03_upgrade_on_save -v` — Ran 6 tests in 3.190s, FAILED (failures=3). `test_studio_save_of_an_older_user_file_asks_and_does_not_write` failed: `AssertionError: 'Save in the current format' not found`. Restored `confirm_upgrade_from_form(form)`.
- **2026-12-22 / Task 1 review:** Full review `44ea4bac-6223-4686-9ddb-50d5aa4b1b42` approved. No blocking finding. Advisory: the Studio and release ask pages repeat the GEN-01 form; Revert redirects without calling `revert_upgrade`; locked tests omit release decline/accept. `make test` — Summary: 1135 PASS, 0 FAIL. Locked tests unchanged from the RED commit.
- **2026-12-22 / Task 1 close:** Green commit `1bc9d899ce8be6b46c6600f1b2a896af17b7cd86`. `python3 scripts/check_story_plan.py CFG-03 --phase checkpoint` — OK. Story archived at `docs/agile/epics/done/22-config-classes/stories/done/CFG-03-upgrade-on-save.md`. CLN-01 is next.
