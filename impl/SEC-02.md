# SEC-02 — Keep Pack selection inside its workspace

## Summary

- **Story:** `docs/agile/epics/03-ssdf-security/stories/done/SEC-02-confine-pack-selection.md`
- **Goal:** The three fixture packs in `tests/cs/workspace_selector.py` include `namespace`, so `save_pack` succeeds and the tests reach `select_working_copy` and `select_published_pack`. A normal id still selects. `../outside` and `../external` still raise `ModelError` from those functions. `make test` does not collect the script.
- **Scope / exclusions:** `tests/cs/workspace_selector.py` only. Add `"namespace": "RISE/Example"` to the three `save_pack` dicts. No production change: `studio/pack/impl/workspace.py`, `requirements/workspace.py`, `common/store.py`, and `common/validate.py` stay as they are. No POST. No symlink check. `publish_pack` is not part of this story. Packs v2 files unchanged. Do not edit `../cyberready-test-product`. Do not push.
- **Baseline:** Branch `DanielFl/next-click-fix` at `218f523d7ae436adc93016c7fa6c8577fd237d49` (AD-03 closed). `python3 tests/cs/workspace_selector.py` — Ran 3 tests, FAILED (errors=3). Each error is `common.errors.ModelError: pack …: field namespace: expected non-empty string` from `save_pack` → `validate_pack`, before either select function runs. `unittest.defaultTestLoader.discover("tests")` loads 821 tests and none whose id contains `workspace_selector` or `WorkspaceSelector`. `make test` calls that same discover in `scripts/ci/checks/tests.py`. The filename `workspace_selector.py` does not match `test*.py`.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | DONE |
| Approved by | Maintainer, 2026-12-12, "RISE/Example är ok" |
| Current task | SEC-02 complete |
| Last completed task | Task 2 |
| Last verified tests | `python3 tests/cs/workspace_selector.py` — Ran 3 tests, OK. Discover of `tests` — 821 tests, none from this script |
| Last checkpoint commit | df431f176850ea9e788682c98236697dc618c7b3 |
| RED commit | none |
| Locked tests | none |
| Test model | n/a |
| Code model | GPT |
| Planted fault | n/a |
| Requirements | Story criterion SEC2-R01 in `docs/agile/epics/03-ssdf-security/stories/done/SEC-02-confine-pack-selection.md`. No new `docs/req/` document. |
| Packs v2 | Not applicable. The fixture uses the existing required Pack field `namespace`. `docs/reference/packs2.md` is not edited. |
| Blockers | None |
| **Exact next action** | No further implementation step remains. SEC-02 is complete. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| SEC-R01 | SEC-02 criterion SEC2-R01, the Still row. The plan id is `SEC-R01` because `scripts/check_story_plan.py` accepts `[A-Z]+-R` and rejects the digit in `SEC2-R01`. `SEC-R01` means that story criterion | `python3 tests/cs/workspace_selector.py` — Ran 3 tests, OK. `house` selects. `../outside` and `../external` raise `ModelError` from the select call. Discover of `tests` loads 821 tests and none from this script | evidenced |

## Tasks

### Task 0 — plan and plan review

**Inputs / contracts:** SEC-02 story; `tests/cs/workspace_selector.py`; `common/validate.py` `validate_pack` (required `namespace`); `scripts/ci/checks/tests.py`; `docs/reference/packs2.md`.
**Change files:** `plan/SEC-02.md`.
**Acceptance / stop:** Independent plan review reports no Issue. One re-review is allowed. `python3 scripts/check_story_plan.py SEC-02 --phase draft` exits 0. After the maintainer approves, `python3 scripts/check_story_plan.py SEC-02 --phase ready` exits 0 before the fixture edit.

- [x] Requirements mapped from the story. No new `docs/req/` file.
- [x] Baseline observed; no OPEN blocker.
- [x] Plan review completed.

### Task 1 — namespace on the three fixture packs

**Requirements:** SEC-R01.
**Files:** `tests/cs/workspace_selector.py`. The three dicts become `{'namespace':'RISE/Example', 'id':...}`. The module docstring gains one line naming SEC-02 and SEC2-R01, so the script identifies the story it verifies. Nothing else in the file changes. The script stays in `tests/cs/`. After approval, a GPT subagent makes that edit. This session does not. `Locked tests` stays `none` because the acceptance script is the file being edited. The step still gets one independent code review of `git diff` for that file, and Critical or Important findings block. The commit stages only `tests/cs/workspace_selector.py` and `plan/SEC-02.md`.
**Why there is no new locked test:** The acceptance script is the file this step edits. Locking it would stop the fixture change. `Locked tests` stays `none`. The select functions already reject the two traversal ids; this step does not change them. A throwaway exec of the same file with `"namespace": "example"` inserted, not written to the repo, ran the three tests: Ran 3 tests, OK. The maintainer chose `RISE/Example` instead. Selection does not read the string.
**Test first:** The script already fails for the missing field. That run is the baseline above, not a new RED commit.
**Planted fault:** Not applicable. `Locked tests` is `none`. Do not delete a production check to manufacture a failure.
**Validation:** `python3 tests/cs/workspace_selector.py` — Ran 3 tests, OK. `unittest.defaultTestLoader.discover("tests")` still has no `workspace_selector` test.
**Stop if:** the normal id does not select, or either traversal id does not raise `ModelError` from the select function, or the work would need a production change or a Packs v2 field.

- [x] The three fixture dicts include `namespace`, the docstring names the story, and the script is otherwise unchanged.
- [x] `python3 tests/cs/workspace_selector.py` — Ran 3 tests, OK.
- [x] Discover still does not load this script.
- [x] Code review of the fixture diff found no Critical or Important issue.
- [x] `python3 scripts/check_story_plan.py SEC-02 --phase checkpoint` exits 0, and the commit is created.

### Task 2 — close the story

**Files:** `docs/agile/epics/03-ssdf-security/stories/done/SEC-02-confine-pack-selection.md` (status and the Still row), `docs/agile/epics/03-ssdf-security/EPIC.md` (only the SEC-02 table cell that says the fixture still needs `namespace`), and `plan/SEC-02.md` moved to `impl/SEC-02.md`. Then `python3 scripts/check_story_plan.py SEC-02 --phase done`.
**Stop if:** closing would mark the epic done, or would add a symlink check, a POST test, or a change to production code.

- [x] Story status and Still row updated.
- [x] EPIC table cell updated, epic not marked done.
- [x] Plan moved to `impl/SEC-02.md` and the done check passes.

## Work log

- **2026-12-12 / Task 0:** Read the SEC-02 story, `tests/cs/workspace_selector.py`, `validate_pack`, and `scripts/ci/checks/tests.py`. `python3 tests/cs/workspace_selector.py` — Ran 3 tests, FAILED (errors=3). Each is `ModelError` on `namespace` from `save_pack`, so `select_working_copy` and `select_published_pack` are not called. Discover of `tests` — 821 tests, `COLLECTED []` for this script. A throwaway exec added `"namespace": "example"` in memory and did not write the file. That run — Ran 3 tests, OK. No product code written. `python3 scripts/check_story_plan.py SEC-02 --phase draft` — OK.

- **2026-12-12 / Task 0 review:** Plan review (`32926e9f-bdc2-4ff8-9e78-f433f78acb4e`): Approved, no Issue. Recommendations applied here, without a second review: `SEC-R01` is named as the checker's id for story criterion `SEC2-R01`; the docstring may name the story; a GPT subagent makes the fixture edit and the diff is still reviewed; the commit stages only the script and this plan; Task 1 names the checkpoint check.

- **2026-12-12 / Task 0 decision:** The maintainer chose `RISE/Example`. A review for reasons not to approve found none that block. The script stays outside `make test`, and it still only names `house`, `../outside`, and `../external`. Both are the story's 2026-12-11 decision. The two traversal fixtures exist on disk, so if the single-directory check stopped rejecting them the select functions would return those paths and the tests would fail. The symlink case stays out of this story.

- **2026-12-12 / Task 1:** Code model GPT (`gpt-6.3-astra-high`, writer `d6de93df-ebc2-47a2-be44-c96296fac1ed`). It added `'namespace': 'RISE/Example'` to the three `save_pack` dicts in `tests/cs/workspace_selector.py` and one docstring line naming SEC-02 and SEC2-R01. `python3 tests/cs/workspace_selector.py` — Ran 3 tests, OK: three `[PASS]` lines. Discover of `tests` — 821 tests, `COLLECTED []`. `Locked tests` is `none`, so there is no planted fault and no RED commit. Code review (`5263940a-d45f-4a86-86e8-dcdd0743a526`): no Critical or Important. The reviewer removed `_pack_id_name`'s rejection in memory, wrote no file, and both traversal tests then failed with `ModelError not raised`. Minors, not fixed: the new key has a space after the colon and the older keys do not; `assertRaises(ModelError)` does not name the message. The plan forbids any other edit to the script.

- **2026-12-12 / Task 2 close:** Green commit `df431f176850ea9e788682c98236697dc618c7b3`. SEC2-R01 is `python3 tests/cs/workspace_selector.py` — Ran 3 tests, OK, and discover of `tests` — 821 tests, none from this script. The story status and Still row are updated. The EPIC SEC-02 cell no longer says the fixture needs `namespace`. The SEC-01 cell no longer says the script errors before it selects. The epic stays open. No production code changed. No further implementation step remains.

## Open decisions

- **D1 — the namespace string. DECIDED by the maintainer, 2026-12-12, "RISE/Example är ok".** The story says the fixtures gain `namespace` and does not name the string. `validate_pack` requires a non-empty string and selection does not read it. All three dicts use `"RISE/Example"`, the string other tests already use. It is not a new Packs v2 field.
