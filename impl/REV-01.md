# REV-01 — Compile a Check report

## Summary

- **Story:** `docs/agile/epics/done/01-pack-editor/stories/done/REV-01-compile-run-report.md`
- **Goal:** Compile a report from a specific Check run. Every Still row is already Nothing. No new behavior.
- **Scope / exclusions:** Close the card against Review and compile. No new Packs v2 field. No second compile path. Do not edit product code.
- **Baseline:** The story's four criteria were already Already, with Still = Nothing, on 2026-12-10. `compile_report` returns the report. Check writes `run-result_<UTC>/run-result.json` through `new_check_run_path`.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | DONE |
| Approved by | Maintainer, 2026-12-12, "ok kör" |
| Current task | REV-01 complete |
| Last completed task | Task 0 |
| Last verified tests | `python3 -m unittest tests.test_review_compile.CompileReportTest.test_compile_embeds_the_run_and_omits_stored_sentences tests.test_review_compile.CompileReportTest.test_compile_keeps_pass_fail_and_explicit_skip tests.test_chk07_curbcheck.OutputChannelsTest.test_second_json_run_leaves_the_first_file` — Ran 3 tests, OK, inside the six-test run that was Ran 6 tests, OK |
| Last checkpoint commit | none before this close |
| RED commit | none |
| Locked tests | none |
| Test model | n/a |
| Code model | n/a |
| Planted fault | n/a |
| Requirements | Story criteria REV1-R01, REV1-R02, REV1-R03, and REV1-R04 in `docs/agile/epics/done/01-pack-editor/stories/done/REV-01-compile-run-report.md`. No new `docs/req/` document. |
| Packs v2 | Not applicable. The report stays the review report in `docs/reference/outputs.md`. This close edits no Pack, Requirement, Claim, signature, or result field. |
| Blockers | None |
| **Exact next action** | No further implementation step remains. REV-01 is complete. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| REV-R01 | REV-01 criterion REV1-R01. The plan id is `REV-R01` because the checker accepts `[A-Z]+-R` and rejects the digit in `REV1-R01` | `new_check_run_path` writes `run-result_<UTC>/run-result.json`. `_compile_review` accepts that path only under the repository `results_dir`. `compile_report` stores the run, the matching Claims, and the Requirement versions those Claims recorded | evidenced |
| REV-R02 | REV-01 criterion REV1-R02 | `tests.test_review_compile.CompileReportTest.test_compile_keeps_pass_fail_and_explicit_skip` keeps pass, fail, and the skip detail | evidenced |
| REV-R03 | REV-01 criterion REV1-R03 | `compile_report` returns the report and writes nothing. The story records that Sign writes the report and leaves Pack files and evidence files as they were | evidenced |
| REV-R04 | REV-01 criterion REV1-R04 | `tests.test_chk07_curbcheck.OutputChannelsTest.test_second_json_run_leaves_the_first_file`. A later run leaves the earlier file | evidenced |

## Tasks

### Task 0 — close against the code

**Inputs / contracts:** REV-01 story; `studio/compile/impl/report.py`; `studio/check/check_model.py`; `app/review_model.py`.
**Change files:** the story, this plan, and the EP-01 story row. No product code.
**Acceptance / stop:** The Still rows stay Nothing. The story moves to `stories/done/`.

- [x] REV1-R01 through REV1-R04 are already in the code.
- [x] Existing tests named above passed.
- [x] No new behavior and no new test.

## Work log

- **2026-12-12 / Task 0:** No product code. The story already said Still = Nothing on all four criteria. `python3 -m unittest` of `test_compile_embeds_the_run_and_omits_stored_sentences`, `test_compile_keeps_pass_fail_and_explicit_skip`, and `test_second_json_run_leaves_the_first_file`, together with three SYS-04 tests — Ran 6 tests, OK. `compile_report` returns the report. `new_check_run_path` returns `<results_dir>/run-result_<UTC>/run-result.json`. No further implementation step remains.
