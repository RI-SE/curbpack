# CLN-03 — Create Pack

## Summary

- **Story:** `docs/agile/epics/25-config-cleanup-ii/stories/done/CLN-03-create-pack.md`
- **Goal:** The pack-list control and its dialog say Create Pack. Saving that dialog writes an empty pack under `packs_dir`, lists the pack id in that repository's `curbpack.json`, and leaves the sections page with no section. The two user guides use Create Pack. Edit Pack Source keeps its name.
- **Scope / exclusions:** CLN-03 only. CLN-04 deletion of `registered_sources.json` is later. Do not rename Edit Pack Source. Do not change which adapters the dialog offers. Do not save the adapter id on the Pack. Do not add a Packs v2 field. Do not change Pack format version 2, Pack convert, or Add Section. `docs/req/pack-editor.md` is a draft and is not this story's requirement source. Finished stories and `impl/` stay as they were. Adapter Studio pages that still say Add Pack Source are outside the two named guides.
- **Baseline:** Observed 2026-12-22 on `36163967c2750b36a3b93452e7acba650a1a2c65`. GET `/requirements?repo=widget` shows `>Add Pack Source</button>` and `<h2>Add Pack Source</h2>`. The page does not say Create Pack. A resolved pack row still shows `>Edit Pack Source</button>`. POST `/requirements/documents` with name `House Pack` writes `tree/packs/house-pack/0.1.0/pack.json` with `sections` `[]` and `format_version` 2, lists `house-pack` in `curbpack.json`, and leaves only `pack.json` in that directory. GET `/requirements?document=house-pack&repo=widget` shows `No sections yet` and Add Section. `docs/user-guides/developers.md` and `docs/user-guides/pack-developers.md` still say **Add Pack Source**. `.venv/bin/python -m unittest tests.test_requirements_ui tests.test_requirements_catalog tests.test_sys03_door.DoorUiTest.test_curbpack_dialog_save_and_cancel_and_versioned_add tests.test_gen01_pack.Gen01PackTest.test_creating_a_pack_writes_format_version_first tests.test_cln02_empty_pack_has_no_section -q` — Ran 18 tests in 7.713s, OK.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | DONE |
| Approved by | Maintainer 2026-12-22: plan/CLN-03.md approved for implementation. Carry out CLN-03 according to the plan and story workflow. Continue autonomously through RED, GREEN, verification, review, and commit. Stop only for real deviations from accepted requirements or other blockers. Do not change CLN-01/02 or the Pack migration. After CLN-03, continue to CLN-04. |
| Current task | Task 3 — The guides use Create Pack |
| Last completed task | Task 3 — The guides use Create Pack |
| Last verified tests | Task 3 manual GREEN: both guides say Create Pack, neither says Add Pack Source, both keep the named save facts, and Edit Pack Source stays. `make test` — Summary: 1153 PASS, 0 FAIL. |
| Last checkpoint commit | 20c616c3d6c8043c2d5d5779e6961436dd7d49eb |
| RED commit | 0031b4dd2035c9eaef86ea2561f1fa153aa7cadb |
| Locked tests | tests/test_cln03_create_pack.py |
| Test model | Grok 4.7 |
| Code model | Grok 4.7 |
| Planted fault | Restored `_add_toolbar` label to Add Pack Source. `.venv/bin/python -m unittest tests.test_cln03_create_pack.Cln03CreatePackLabelTest -v` — Ran 1 test, FAILED. AssertionError: Create Pack button not found. Restored Create Pack. |
| Requirements | CLN3-R01, CLN3-R02, CLN3-R03 on the story. No docs/req document. |
| Packs v2 | `docs/reference/packs2.md` §2.1. A new pack stores `sections`. An empty list means the pack has no section. Pack format version 2 includes `sections`. |
| Blockers | None |
| **Exact next action** | No further implementation step remains. CLN-03 is done. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| CLN3-R01 | CLN-03 the pack-list control and dialog say Create Pack and do not say Add Pack Source | `tests/test_cln03_create_pack.py` | VERIFIED |
| CLN3-R02 | CLN-03 saving Create Pack writes empty `pack.json` under `packs_dir`, lists the id in `curbpack.json`, writes no Requirement, and the sections page lists no section | `tests/test_cln03_create_pack_save.py` | VERIFIED already present |
| CLN3-R03 | CLN-03 `developers.md` and `pack-developers.md` say Create Pack, do not say Add Pack Source, keep the named save facts, and keep Edit Pack Source | Manual: read those two guides | VERIFIED |

## Current behavior

The pack list button and dialog title say Create Pack in `studio/pack/pages.py`. `_add_pack_to_repo` in `studio/pack/documents_model.py` writes `pack.json` through Pack save under the open repository's `packs_dir`, appends the pack id through `_write_curbpack`, and writes no Requirement. Pack save writes `sections` and format version 2. The new pack's sections page lists no section. Edit Pack Source stays on a resolved row. The two guides say Create Pack. `tests/test_requirements_ui.py` asserts `<h2>Create Pack</h2>`.

## Decisions recorded for this plan

- The story page is Accepted 2026-12-18. Maintainer message 2026-12-22 asks to continue with CLN-03 after CFG-02. That message is authorization to plan CLN-03. Implementation waits for plan approval.
- Acceptance authority is the CLN-03 story. Do not create derived requirements in `docs/req/`.
- CLN3-R02 is already observable on the current save path. If the acceptance test already passes, record the behavior as already present and do not manufacture a failing test or a production change for that save.
- CLN3-R01 changes the visible control and dialog title from Add Pack Source to Create Pack. Task 1 locks only `tests/test_cln03_create_pack.py`. `tests/test_requirements_ui.py` is not a locked path. Its `<h2>Add Pack Source</h2>` assertion is updated in the Task 1 green commit, after the lock, to the story's name. That is the approved story change, not a weakened assertion.
- Task 2 writes CLN3-R02 in `tests/test_cln03_create_pack_save.py`, a different file from the Task 1 lock. If that save test already passes, Task 2 records the behavior as already present, leaves `Locked tests` and `RED commit` as the Task 1 lock, and does not edit the Task 1 locked file.
- CLN3-R03 updates only `docs/user-guides/developers.md` and `docs/user-guides/pack-developers.md`. Both pages must say **Create Pack**. Neither may say **Add Pack Source**. Both must still say the name follows `namespace_base` from `curbpack.json`, the official document name and the URL are entered, saving does not extract, and a second adapter is a second pack. **Edit Pack Source** stays. `pack-developers.md` currently says the namespace prefix from `curbpack.json` and lacks `namespace_base`, the saving-does-not-extract sentence, and the second-adapter sentence; those facts are written there so both pages say them.
- `registered_sources.json` may still be created or read until CLN-04. This story does not delete that file.
- The Create Pack dialog still asks for adapter, Pack name, official document name, and URL. Saving still does not extract, sign, or publish.

## Tasks

### Task 0 — derive and approve requirements and plan

**Inputs / contracts:** CLN-03 story; EP-25; `docs/reference/packs2.md` §2.1; `studio/pack/pages.py`; `studio/pack/documents_model.py`; the two guides.
**Change files:** `plan/CLN-03.md`.
**Acceptance / stop:** requirements traced; conflicts recorded; plan reviewed.

- [x] Requirements derived from the story.
- [x] Baseline observed.
- [x] Plan review complete.
- [x] Maintainer approval recorded after the plan review.

### Task 1 — The control and dialog say Create Pack

**Requirements:** CLN3-R01
**Files:** `tests/test_cln03_create_pack.py`; `studio/pack/pages.py`; `tests/test_requirements_ui.py` only for the old dialog-title assertion.
**Test first:** `.venv/bin/python -m unittest tests.test_cln03_create_pack.Cln03CreatePackLabelTest -v`. Expected RED: the pack list still says Add Pack Source, the dialog title is still Add Pack Source, the create control does not say Create Pack, and the dialog title does not say Create Pack. The same test observes that a resolved row still says Edit Pack Source.
**Validation:** `.venv/bin/python -m unittest tests.test_cln03_create_pack tests.test_requirements_ui tests.test_cln02_empty_pack_has_no_section -v`. Do not run `make test` in this step.
**Stop if:** the create control or dialog still says Add Pack Source; Edit Pack Source is renamed; or the adapter list changes.

- [x] RED observed for the intended behavior.
- [x] Test reviewed against the story and committed as the lock.
- [x] Code written with locked test paths unchanged.
- [x] One planted fault was caught by the locked test and then reverted.
- [x] Minimal implementation and GREEN verified.
- [x] Relevant regressions and code review complete.
- [x] Checkpoint saved and the green commit created.

### Task 2 — Saving Create Pack writes an empty pack

**Requirements:** CLN3-R02
**Files:** `tests/test_cln03_create_pack_save.py`. Production files only if the current save does not write the empty pack the story names. Do not edit `tests/test_cln03_create_pack.py`.
**Test first:** `.venv/bin/python -m unittest tests.test_cln03_create_pack_save.Cln03CreatePackSaveTest -v`. The POST saves a name and an adapter. Expected: PASS if saving already writes `pack.json` under `packs_dir` with empty `sections`, lists the id in `curbpack.json`, writes no Requirement, and the sections page lists no section. If any of those observations fail, RED for that missing save.
**Validation:** `.venv/bin/python -m unittest tests.test_cln03_create_pack tests.test_cln03_create_pack_save tests.test_gen01_pack.Gen01PackTest.test_creating_a_pack_writes_format_version_first tests.test_requirements_catalog tests.test_cln02_empty_pack_has_no_section -v`. Do not run `make test` in this step.
**Stop if:** save writes a Requirement; `sections` is missing or non-empty; the id is absent from `curbpack.json`; the pack is written outside `packs_dir`; or the sections page lists a section.

- [x] RED observed for the intended behavior, or already-present PASS recorded.
- [x] When a new test was added and failed: it was reviewed against the story and committed as the lock.
- [x] Code written with locked test paths unchanged, if a lock exists.
- [x] One planted fault was caught by the locked test and then reverted, or not applicable.
- [x] Minimal implementation and GREEN verified, or already present. An already-present PASS keeps the Task 1 lock.
- [x] Relevant regressions and code review complete.
- [x] Checkpoint saved and the green commit created, if code changed.

### Task 3 — The guides use Create Pack

**Requirements:** CLN3-R03
**Files:** `docs/user-guides/developers.md`; `docs/user-guides/pack-developers.md`.
**Test first:** Manual read of those two guides. Expected current state: both still say **Add Pack Source**. After the change, both say **Create Pack**, neither says **Add Pack Source**, both still say the name follows `namespace_base` from `curbpack.json`, the official document name and the URL are entered, saving does not extract, and a second adapter is a second pack, and **Edit Pack Source** stays.
**Validation:** Manual read recorded in the work log. Then, after this last story step, `make test` once outside the sandbox.
**Stop if:** either guide still says Add Pack Source; either guide drops a required save fact; or Edit Pack Source is renamed.

- [x] Manual acceptance step recorded.
- [x] Guides updated.
- [x] Manual read confirms CLN3-R03.
- [x] Full suite run once after the last story step.
- [x] Checkpoint saved.

## Work log

- **2026-12-22 / Task 0:** CFG-02 is already DONE and archived. EP-22 is FINISHED. Read CLN-03, EP-25, Packs v2 §2.1, `studio/pack/pages.py`, `studio/pack/documents_model.py`, and the two guides. Observed GET `/requirements?repo=widget` still says Add Pack Source and does not say Create Pack. POST `/requirements/documents` already writes empty `pack.json` with `sections` `[]` at format version 2, lists the id in `curbpack.json`, writes no Requirement, and the sections page shows `No sections yet`. Both guides still say Add Pack Source. Baseline: `.venv/bin/python -m unittest tests.test_requirements_ui tests.test_requirements_catalog tests.test_sys03_door.DoorUiTest.test_curbpack_dialog_save_and_cancel_and_versioned_add tests.test_gen01_pack.Gen01PackTest.test_creating_a_pack_writes_format_version_first tests.test_cln02_empty_pack_has_no_section -q` — Ran 18 tests in 7.713s, OK. No product code.
- **2026-12-22 / Task 0 plan review:** Independent review [Review CLN-03 plan](bb043c94-6e53-4ce3-8685-2a3da6b33162) returned Issues Found. Blocking: Task 2 would add a passing save test to the Task 1 locked file. Plan updated: Task 2 uses `tests/test_cln03_create_pack_save.py`; Task 1 locks only `tests/test_cln03_create_pack.py`; `tests/test_requirements_ui.py` is updated in the green commit. Advisory items folded in: Task 1 asserts Create Pack on the control and dialog; Task 2 posts a name and an adapter; `pack-developers.md` must say `namespace_base`. Directed re-review next. No product code.
- **2026-12-22 / Task 0 plan re-review:** Directed re-review returned Issues Found. The previous lock-path finding is resolved. Blocking: the correction told Task 2 to set `Locked tests` to `none` after an already-present save PASS, which would drop the Task 1 lock. Plan updated: an already-present Task 2 PASS keeps the Task 1 `Locked tests` and `RED commit`. No product code.
- **2026-12-22 / Task 0 draft check:** `python3 scripts/check_story_plan.py CLN-03 --phase draft` — OK. Waiting for maintainer approval. No product code.
- **2026-12-22 / Task 0 approval:** Maintainer approved `plan/CLN-03.md` for implementation and asked to carry out CLN-03 according to the plan and story workflow, then continue to CLN-04. Do not change CLN-01/02 or the Pack migration. Plan status APPROVED.
- **2026-12-22 / Task 0 ready check:** `python3 scripts/check_story_plan.py CLN-03 --phase ready` — OK.
- **2026-12-22 / Task 1 IMPL-START:** CLN3-R01. Files: `tests/test_cln03_create_pack.py`, `studio/pack/pages.py`, `tests/test_requirements_ui.py`. Planned test: `.venv/bin/python -m unittest tests.test_cln03_create_pack.Cln03CreatePackLabelTest -v`. Test model Grok 4.7.
- **2026-12-22 / Task 1 RED:** `.venv/bin/python -m unittest tests.test_cln03_create_pack.Cln03CreatePackLabelTest -v` — Ran 1 test in 0.531s, FAILED (failures=1). `AssertionError: '>Create Pack</button>' not found` in the pack-list page. The page still shows `>Add Pack Source</button>` and `<h2>Add Pack Source</h2>`. The failure is the missing CLN3-R01 labels, not setup or import. Independent test review next. No product code.
- **2026-12-22 / Task 1 test review:** Independent review [Review CLN-03 RED test](89fb6d0a-00c9-493f-867e-f34a0d032b5f) returned no blocking finding. Advisory: Create Pack is observed as any matching button and `h2`; `Add Pack Source` is forbidden on the whole page; Edit Pack Source is extra coverage the plan already recorded. Lock next. No product code.
- **2026-12-22 / Task 1 lock:** Commit `0031b4dd2035c9eaef86ea2561f1fa153aa7cadb` locked `tests/test_cln03_create_pack.py` and the RED work-log. RED commit recorded. Locked tests: `tests/test_cln03_create_pack.py`.
- **2026-12-22 / Task 1 GREEN:** Renamed the pack-list control and dialog title in `studio/pack/pages.py` to Create Pack. Updated `tests/test_requirements_ui.py` dialog-title assertion. Locked path unchanged. `.venv/bin/python -m unittest tests.test_cln03_create_pack.Cln03CreatePackLabelTest -v` — Ran 1 test in 0.512s, OK. Code model Grok 4.7.
- **2026-12-22 / Task 1 planted fault:** Restored `_add_toolbar` to `Add Pack Source`. `.venv/bin/python -m unittest tests.test_cln03_create_pack.Cln03CreatePackLabelTest -v` — Ran 1 test in 0.515s, FAILED (failures=1). `AssertionError: '>Create Pack</button>' not found`. Restored `Create Pack`. Locked test after restore: Ran 1 test in 0.514s, OK.
- **2026-12-22 / Task 1 validation:** `.venv/bin/python -m unittest tests.test_cln03_create_pack tests.test_requirements_ui tests.test_cln02_empty_pack_has_no_section -v` — Ran 14 tests in 6.308s, OK. REVIEW-START next.
- **2026-12-22 / Task 1 code review:** Independent review [Review CLN-03 GREEN code](f41cdb80-a3eb-4579-80a6-f7104b2b3669) returned no blocking finding. Advisory: empty-list copy still says Click Add; page heading still says Pack Sources. Both are outside CLN3-R01. Locked test unchanged. VERIFIED. Next: Task 2.
- **2026-12-22 / Task 1 green commit:** `14fe207edfd02a177638293620d7c76bed801c90`. `python3 scripts/check_story_plan.py CLN-03 --phase checkpoint` — OK.
- **2026-12-22 / Task 2 IMPL-START:** CLN3-R02. Files: `tests/test_cln03_create_pack_save.py`. Do not edit `tests/test_cln03_create_pack.py`. Planned test: `.venv/bin/python -m unittest tests.test_cln03_create_pack_save.Cln03CreatePackSaveTest -v`. Test model Grok 4.7.
- **2026-12-22 / Task 2 first run:** `.venv/bin/python -m unittest tests.test_cln03_create_pack_save.Cln03CreatePackSaveTest -v` — Ran 1 test in 0.544s, FAILED. `pack.json` was absent because `created_curbpack` omitted `format_version`, so POST asked to save `curbpack.json` in the current format. That is a fixture gap, not missing CLN3-R02 save. Fixture now writes `format_version` 1.
- **2026-12-22 / Task 2 already present:** `.venv/bin/python -m unittest tests.test_cln03_create_pack_save.Cln03CreatePackSaveTest -v` — Ran 1 test in 0.555s, OK. Save already writes `pack.json` under `packs_dir` with `sections` `[]`, lists `house-pack` in `curbpack.json`, writes no Requirement, and the sections page shows `No sections yet`. No production change. Task 1 `Locked tests` and `RED commit` stay. Validation: `.venv/bin/python -m unittest tests.test_cln03_create_pack tests.test_cln03_create_pack_save tests.test_gen01_pack.Gen01PackTest.test_creating_a_pack_writes_format_version_first tests.test_requirements_catalog tests.test_cln02_empty_pack_has_no_section -v` — Ran 14 tests in 4.362s, OK. Locked Task 1 path unchanged. No GREEN code review: no production diff. Next: Task 3.
- **2026-12-22 / Task 2 checkpoint commit:** `21de18df89fd9306dccb5db4b8dd0d5097a9eaea`. `python3 scripts/check_story_plan.py CLN-03 --phase checkpoint` — OK.
- **2026-12-22 / Task 3 IMPL-START:** CLN3-R03. Files: `docs/user-guides/developers.md`, `docs/user-guides/pack-developers.md`. Manual acceptance. Locked tests: manual.
- **2026-12-22 / Task 3 RED:** Manual read. `developers.md` still says **Add Pack Source** and already says `namespace_base`, official document name, URL, saving does not extract, a second adapter is a second Pack, and **Edit Pack Source**. `pack-developers.md` still says **Add Pack Source**, says the namespace prefix from `curbpack.json`, and lacks `namespace_base`, the saving-does-not-extract sentence, the second-adapter sentence, and **Edit Pack Source**. Neither page yet says **Create Pack**.
- **2026-12-22 / Task 3 GREEN:** Both guides now say **Create Pack**. Neither says **Add Pack Source**. Both say the name follows `namespace_base` from `curbpack.json`, the official document name and the URL are entered, saving does not extract, and a second adapter is a second pack. **Edit Pack Source** stays. Manual GREEN read recorded. `make test` outside the sandbox — Summary: 1153 PASS, 0 FAIL. Green commit `20c616c3d6c8043c2d5d5779e6961436dd7d49eb`.
- **2026-12-22 / Task 3 close:** Story archived at `docs/agile/epics/25-config-cleanup-ii/stories/done/CLN-03-create-pack.md`. EP-25 stays open because CLN-04 is not DONE. Plan moved to `impl/CLN-03.md`. `python3 scripts/check_story_plan.py CLN-03 --phase done` — OK. Affected links resolve. CLN-04 is next.
