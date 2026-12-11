# CHK-01 — See what a Check run will use

## Summary

- **Story:** `docs/agile/epics/01-pack-editor/stories/CHK-01-select-product-and-packs.md`
- **Goal:** On the Check page that already exists, the Current Project dialog edits the four directories, each pack row names the version the run would use, the pack card shows the requirement selection and the Claim files, and each Checks performed row shows the commit beside the outcome without calling a dirty tree clean.
- **Scope / exclusions:** Inventory item 1 in `docs/agile/xmas-todo.md` and the Still rows CHK1-R01, CHK1-R02, CHK1-R03, CHK1-R04, and CHK1-R06. CHK1-R05 adds no new run behavior once those rows are visible. Do not add a Pack id that is not in `packs`. Do not add a version-pin field (DOC-04 stays open). Do not edit `requirements` or `exclude_requirements` on Check. Do not make an omitted Claim abort the run. Do not bring back the `curbpack` key. Do not edit `../cyberready-test-product`.
- **Baseline:** Branch `DanielFl/next-click-fix` at `2de98902bb852875b826e7cac7b57af150cfcf34`, clean worktree. `python3 -m unittest tests.test_check_editor tests.test_project_page.ProjectPageTest.test_selecting_a_repo_without_curbpack_opens_the_config_editor tests.test_project_page.ProjectPageTest.test_gate_redirects_to_project_and_select_opens_cover` — Ran 3 tests, OK. Current dialog inputs are `readonly` and the dialog has Close and no Save (`app/pages.py` `_config_all_dialog`). The project page keeps a second Create/Edit `curbpack.json` form (`app/project_selector.py` `_curbpack_card`). Pack rows show the name and `missing`, not a version (`studio/check/check_page.py`). `selection` is built in `studio/check/check_model.py` and not rendered. Claim files are counted, not listed. Checks performed shows pass/fail/skipped and not `commit` / `worktree`.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | APPROVED |
| Approved by | Maintainer, 2026-12-11 implementation message covering CHK-01. Second plan review's one issue (Task 1 validation omitted CheckIoTest) is corrected in this plan. No third review. |
| Current task | Task 1 — Current Project dialog edits the four directories |
| Last completed task | Task 0 |
| Last verified tests | `python3 -m unittest tests.test_check_editor tests.test_project_page.ProjectPageTest.test_selecting_a_repo_without_curbpack_opens_the_config_editor tests.test_project_page.ProjectPageTest.test_gate_redirects_to_project_and_select_opens_cover` — Ran 3 tests, OK. `python3 scripts/check_story_plan.py CHK-01 --phase draft` — OK. |
| Last checkpoint commit | none |
| RED commit | none |
| Locked tests | none |
| Test model | n/a |
| Code model | n/a |
| Planted fault | n/a |
| Requirements | Story CHK1-R01–CHK1-R06 in `docs/agile/epics/01-pack-editor/stories/CHK-01-select-product-and-packs.md`. No new `docs/req/` document. |
| Packs v2 | `docs/reference/packs2.md` owns Pack, Requirement, Claim, and the statement that `curbpack.json` path fields are `packs_dir`, `claims_dir`, `results_dir`, and `reports_dir`. `docs/reference/workspace.md` §2.2–§2.3 owns created-file values. `docs/reference/outputs.md` owns run-result `commit` and `worktree`. This plan edits none of those files. |
| Blockers | None |
| Exact next action | Mark IMPL-START for Task 1 and write the red acceptance test in `tests/test_chk01_check_page.py`. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| CHK-R01 | CHK-01 story criterion CHK1-R01 | `tests/test_chk01_check_page.py` pack row shows the version directory `_pack_version_dir` resolves, or `missing` and no version | DRAFT |
| CHK-R02 | CHK-01 story criterion CHK1-R02 | `tests/test_chk01_check_page.py` plus updated dialog assertions in `tests/test_check_editor.py`, `tests/test_project_page.py`, `tests/test_sys03_door.py`, `tests/test_requirements_ui.py` | DRAFT |
| CHK-R03 | CHK-01 story criterion CHK1-R03 | `tests/test_chk01_check_page.py` pack card shows `requirements`, or `exclude_requirements`, or that neither key is set, and Check does not edit those lists | DRAFT |
| CHK-R04 | CHK-01 story criterion CHK1-R04 | `tests/test_chk01_check_page.py` one list on the pack card of each Claim `*.json` name in `claims_dir`, not a per-row list, and not a workspace `product/claims` path | DRAFT |
| CHK-R05 | CHK-01 story criterion CHK1-R05 | No new test. The run already calls `run_repository`. Satisfied when CHK1-R01, CHK1-R03, and CHK1-R04 are visible. An omitted Claim still does not abort the run (`tests/test_sys03_door.py` remains the regression). | DRAFT |
| CHK-R06 | CHK-01 story criterion CHK1-R06 | `tests/test_chk01_check_page.py` Checks performed cell shows `commit` beside the outcome; a `dirty` worktree is not labeled `clean` | DRAFT |

## Tasks

### Task 0 — derive and approve requirements and plan

**Inputs / contracts:** CHK-01 story; `docs/agile/xmas-todo.md` item 1; `docs/reference/workspace.md` §2.2–§2.3; `docs/reference/outputs.md` run-result `commit` and `worktree`; `docs/reference/packs2.md` path fields; `app/pages.py` `repo_config_panel`; `app/project_selector.py`; `studio/check/check_page.py`; `studio/check/check_model.py`; `checks/run.py` `_pack_version_dir`; `checks/defaults.py` `created_curbpack`.
**Change files:** `plan/CHK-01.md` only.
**Acceptance / stop:** Independent plan review reports no Issue. `python3 scripts/check_story_plan.py CHK-01 --phase draft` exits 0. Maintainer approval is the 2026-12-11 implementation message for this story. No product code in this task.

- [x] Requirements mapped from the story. No new `docs/req/` file.
- [x] Baseline observed; no OPEN blocker.
- [x] Plan review completed. First review's checker-prefix issue was fixed and the draft check passed. The one re-review found a validation-command issue; that command now includes `CheckIoTest`. No third review.

### Task 1 — Current Project dialog edits the four directories

**Requirements:** CHK1-R02
**Files:** `app/pages.py` (`_config_all_dialog` / `_path_inputs`): the four directory inputs are editable and named `packs_dir`, `claims_dir`, `results_dir`, `reports_dir`. The Current Configuration path input stays `readonly`. Those four inputs sit in one form that posts the existing `/project` handler. The form includes a hidden `repo_id` and a hidden `action` of `save` when the file exists, or `create` when it does not. Save is a submit button with the `hidden` attribute when `curbpack.json` exists. A script in that dialog removes `hidden` from Save when one of those four inputs changes. Close stays the existing markup `<button type="button" id="config-all-close">Close</button>` and does not submit. `handle_project_post` still redirects `create` and `save` to `/project?saved=1`. A Save started on Check therefore lands on the project page. The story does not require staying on Check. `app/server.py` `_door_path_fields`, `_raw_config_fields`, and `studio/check/check_model.py` (the Check model copies those fields): when `curbpack.json` is missing, set `file_absent` and fill the four value strings from `created_curbpack()` (`curbpack/packs`, `curbpack/claims`, `.curbpack`, `curbpack/reports`) without writing the file. `_home_chrome` already falls back from `_door_path_fields` to `_raw_config_fields`; both paths must carry the same absent-file values so the dialog on `/project` and on Check is filled. When the file exists, `_raw_config_fields` keeps today's raw strings and `file_absent` is false. `app/project_selector.py`: delete the project-page Create/Edit card form for the same four fields. Keep `handle_project_post` `create` and `save`; they already write `<repo>/curbpack.json` and leave other keys alone on save. Do not add a route. Do not add a Packs v2 field. The Pack Editor create dialog in `studio/pack/pages.py` is a different form and stays. It is a known remaining duplicate, not this story.
**Test first:** `tests/test_chk01_check_page.py`. Given a repository whose `curbpack.json` exists, GET `/check` renders `#config-all` with the four named inputs holding the file's values, not `readonly`. Save is `hidden`. Close is not a submit. The form's hidden `action` is `save` and its hidden `repo_id` is the open repository. Changing nothing and not posting leaves the file bytes unchanged. POST `/project` `action=save` with a changed `reports_dir` writes that value and leaves `packs` as it was; the response is the project page. Given no `curbpack.json`, GET `/check` renders the same dialog with the created defaults, hidden `action=create`, and Save is not `hidden`. POST `action=create` writes `<repo>/curbpack.json` and does not write a second path. GET `/project` for that missing file does not contain `Create curbpack.json` or `Edit curbpack.json`. Update the contradictory assertions in `tests/test_check_editor.py` (line 67 `assertNotIn('name="packs_dir"'` becomes the dialog inputs; the `/project` save still writes), `tests/test_project_page.py` `test_selecting_a_repo_without_curbpack_opens_the_config_editor` (dialog defaults and visible Save, no second card), `tests/test_sys03_door.py` line 558 (`readonly`) and line 694 (`assertNotIn('name="packs_dir"', check_page)` — Check now has those names in the dialog; the project page still has them), and `tests/test_requirements_ui.py` line 693 (the four named directory inputs are not `readonly`; the configuration path may stay `readonly`; when the file exists the dialog Save is `hidden`). The test also asserts that the dialog script removes `hidden` from Save when one of the four inputs changes. Manual step, because an HTTP test cannot fire that input: open Check, open Current Project, change one directory field, and see Save appear; Close without Save leaves the file unchanged. Those four existing files, plus `tests/config_dialog.py`, are part of this task's lock. The helper is locked so a later edit cannot change what the assertions accept. Each later task records its own newer red commit. The previous task's code writer is finished before this file changes again.
**Validation:** `python3 -m unittest tests.test_chk01_check_page tests.test_check_editor tests.test_project_page tests.test_sys03_door.DoorUiTest tests.test_sys03_door.CheckIoTest tests.test_requirements_ui tests.test_discover_layout tests.test_claims_binding_ui tests.test_chk08_studio`
**Stop if:** Save would need a new `curbpack.json` key, a second config path, or a new endpoint.

- [ ] RED observed for the intended behavior (or existing PASS demonstrated).
- [ ] When a new test was added: it was reviewed against the story and committed as the lock.
- [ ] Code written by a different model family, with locked test paths unchanged.
- [ ] One planted fault was caught by the locked test and then reverted (or not applicable).
- [ ] Minimal implementation and GREEN verified.
- [ ] Relevant regressions and code review complete.
- [ ] Checkpoint saved and the green commit created.

### Task 2 — Pack row version, requirement selection, and Claim files

**Requirements:** CHK1-R01, CHK1-R03, CHK1-R04, CHK1-R05
**Files:** `studio/check/check_model.py` and `studio/check/check_page.py` only. For each id in `packs`, when `_pack_version_dir` returns `<packs_dir>/<id>/<version>/`, the row shows that version directory name. When it raises `ModelError` (zero directories or more than one), the row keeps `missing` and the version text is absent. When the resolver returns `<packs_dir>/<id>` because `pack.json` is directly there, the row is present and shows that file's `version` string. Do not replace an unresolved id with another version. On the same pack card, show `requirements` and its ids, or `exclude_requirements` and its ids, or the sentence that neither key is set. No inputs and no Save for those lists. On that card, one list for the whole repository, not one list inside each pack row, names each `*.json` file in the repository's `claims_dir`. Do not render a workspace `product/claims` path. The per-pack claim count stays. The version text for a normal version directory is that directory's name. The run result separately records `pack.json`'s `version`; this row does not invent a second version field. When the resolver returns the pack-id directory, the row shows that file's `version` string, which is the same field the run records. Do not change `run_repository` or abort behavior.
**Test first:** `tests/test_chk01_check_page.py`. One pack with a single version directory: the row contains that version name and not `missing`. One id with two version directories and one id with none: each row contains `missing` and does not contain either version directory name. A file with `requirements` shows that key and those ids and does not show `exclude_requirements`. A file with only `exclude_requirements` shows that key and those ids. A file with neither key shows that neither key is set. The Check page has no input named `requirements` or `exclude_requirements`. Two Claim json files in `claims_dir` appear by file name on the pack card; a decoy `product/claims` file in the workspace does not. The requirement files beside `pack.json` are not this list.
**Validation:** `python3 -m unittest tests.test_chk01_check_page tests.test_check_editor tests.test_sys03_door.CheckIoTest`
**Stop if:** showing the version or the selection would require a new `curbpack.json` or Packs v2 field, or Check would write those lists.

- [ ] RED observed for the intended behavior (or existing PASS demonstrated).
- [ ] When a new test was added: it was reviewed against the story and committed as the lock.
- [ ] Code written by a different model family, with locked test paths unchanged.
- [ ] One planted fault was caught by the locked test and then reverted (or not applicable).
- [ ] Minimal implementation and GREEN verified.
- [ ] Relevant regressions and code review complete.
- [ ] Checkpoint saved and the green commit created.

### Task 3 — Checks performed shows the commit, and dirty is not clean

**Requirements:** CHK1-R06
**Files:** `studio/check/check_model.py` `_performed_checks` / `_outcome_counts` and `studio/check/check_page.py` `_outcome` or the Check Result cell. Read `commit` and `worktree` from the run result already loaded. The Check Result cell shows that commit next to the existing pass/fail/skipped text. When `worktree` is `dirty`, that cell contains `dirty` and does not contain `clean`. When `worktree` is `clean`, the cell shows the commit and may say `clean`. When both fields are absent, the cell stays the existing outcome. Do not invent a commit. Do not change Review, the PDF, or the CLI sentence.
**Test first:** `tests/test_chk01_check_page.py`. Write two valid run-result directories under `results_dir`. The dirty result's row contains its commit and `dirty`, and the outcome cell does not contain `clean`. The clean result's row contains its commit next to the pass/fail/skipped text. A result with no `commit` still shows the counts and does not gain a commit label.
**Validation:** `python3 -m unittest tests.test_chk01_check_page tests.test_check_editor tests.test_check_rounds`
**Stop if:** the row would need a run-result field other than `commit` and `worktree`.

- [ ] RED observed for the intended behavior (or existing PASS demonstrated).
- [ ] When a new test was added: it was reviewed against the story and committed as the lock.
- [ ] Code written by a different model family, with locked test paths unchanged.
- [ ] One planted fault was caught by the locked test and then reverted (or not applicable).
- [ ] Minimal implementation and GREEN verified.
- [ ] Relevant regressions and code review complete.
- [ ] Checkpoint saved and the green commit created.

## Work log

- **2026-12-11 / Task 0:** Inspected CHK-01, xmas-todo item 1, `app/pages.py` dialog (readonly, Close, no Save), `app/project_selector.py` second directory form, `studio/check/check_page.py` (name, `missing`, claim count, outcome counts), `studio/check/check_model.py` (`selection` unused by the page; `_pack_version_dir` already refuses zero or many directories). Baseline command: `python3 -m unittest tests.test_check_editor tests.test_project_page.ProjectPageTest.test_selecting_a_repo_without_curbpack_opens_the_config_editor tests.test_project_page.ProjectPageTest.test_gate_redirects_to_project_and_select_opens_cover` — Ran 3 tests, OK. No product code written. Maintainer implementation approval is the 2026-12-11 message that names CHK-01; plan review still has to report no Issue before `Plan status` becomes APPROVED.
- **2026-12-11 / Task 0 review:** First plan review (`20cea383-8747-4d5d-aa90-78c5ab014ffb`) reported one Issue. `python3 scripts/check_story_plan.py CHK-01 --phase draft` printed `ERROR: Requirements/acceptance mapping lacks a real requirement row` because `CHK1-R01` does not match the checker's row prefix. Mapping rows now use `CHK-R01`–`CHK-R06` and name the story criteria `CHK1-R01`–`CHK1-R06` in the Story column. Task 1 now names `tests/test_sys03_door.py` line 694, the `/project?saved=1` redirect, hidden `repo_id` and `action`, and `_raw_config_fields`. Task 2 states one Claim-file list per card. Each task re-records its own red commit. Re-ran `python3 scripts/check_story_plan.py CHK-01 --phase draft` — OK.
- **2026-12-11 / Task 0 re-review:** Second plan review (`7ef8867d-f612-479a-85b1-22440f6298a2`) reported one Issue: Task 1 validation named `DoorUiTest` and omitted `CheckIoTest`, which holds line 694. Validation now includes `tests.test_sys03_door.CheckIoTest` plus `tests.test_discover_layout`, `tests.test_claims_binding_ui`, and `tests.test_chk08_studio`. The four directory inputs are the editable ones; the configuration path stays `readonly`. `app/server.py` and `studio/check/check_model.py` are listed as files to change. The Pack Editor create dialog stays and is recorded as out of scope. A manual step covers Save appearing after a field change. No third review.
- **2026-12-11 / Task 1 IMPL-START:** CHK1-R02. Test model: Grok. Expected files: `tests/test_chk01_check_page.py`, `tests/config_dialog.py`, `tests/test_check_editor.py`, `tests/test_project_page.py`, `tests/test_sys03_door.py`, `tests/test_requirements_ui.py`. Code files later: `app/pages.py`, `app/server.py`, `app/project_selector.py`, `studio/check/check_model.py`. Command: `python3 -m unittest tests.test_chk01_check_page tests.test_check_editor tests.test_project_page.ProjectPageTest.test_selecting_a_repo_without_curbpack_opens_the_config_editor tests.test_sys03_door.DoorUiTest.test_curbpack_dialog_save_and_cancel_and_versioned_add tests.test_sys03_door.CheckIoTest.test_check_runs_the_open_repository_and_keeps_dated_results tests.test_requirements_ui.RepoPackSectionsTest.test_pack_row_shows_url_or_manual_content_and_edit_saves_pack_info` — Ran 7 tests, FAILED (failures=7). The failure is the missing dialog editor: `Current Project dialog should contain one POST /project form, found 0`; `Current Project dialog has no packs_dir input`; Check dialog has no `name="packs_dir"`; project page still contains `Create curbpack.json`. First test review (`651f47cd-667a-4278-a113-a92323f9723a`) Important: the 160-character `hidden` window, and no proof the inputs sit in the `/project` form. Both fixed. Re-review (`913f312f-4c4c-415b-9c5c-c2ff0be9df84`) Important: the script check must require removing `hidden`, and `tests/config_dialog.py` must be in the lock. Both applied. No third test review. Minors left: the project-page Save absence check, a parent-path assertion, and literal defaults versus `created_curbpack()`. The project-page test now requires a Save button.

## Open decisions

None. DOC-04's version pin stays open and this story does not decide it. The version text is the directory `_pack_version_dir` already returns, or that directory's existing `pack.json` `version` when the resolver returns the pack-id directory itself.
