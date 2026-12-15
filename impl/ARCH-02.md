# ARCH-02 — Shared contract implementation

## Summary

- **Story:** `docs/agile/epics/02-modularize-studio/stories/done/ARCH-02-shared-pydantic-models.md`
- **Goal:** `read_json` refuses a file larger than 1 MiB before parsing. Step 1 places all eight saved-document Pydantic classes under `models/pydantic/` with no caller move. Step 2 switches callers one document at a time, Pack first.
- **Scope / exclusions:** Task 1 is done. Task 2 step 1 is the eight classes (Pack, RunResult, Claim, Requirement, CurbpackConfig, ReviewReport, RemedyReport, ReviewItems): one class per document, current version only, upgrade functions take a dict and return a dict, then the class is constructed from the modern dict. No caller and no existing test moves in step 1. Step 2 switches `read_pack` / `load_pack` and later documents after that. No `sign`, no `unsign`, no `model_dump()` into a digest, no FastAPI route, no JSON Schema generation. `docs/reference/packs2.md` gains no field.
- **Baseline:** `python3 -m unittest tests.test_fmt01_load tests.test_fmt01_chain tests.test_vr00_pack_seal tests.test_story_plan_contract` on 2026-12-14. Ran 44 tests, OK. `requirements.txt` now lists `pydantic>=2,<3`.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | DONE |
| Approved by | Maintainer, 2026-12-14 |
| Current task | Story closed |
| Last completed task | Task 2 step 2 — all eight document readers return their classes |
| Last verified tests | `tests.test_arch02_remaining_docs` + Pack/Run/Claim/documents + FMT/VR — Ran 55 tests, OK. |
| Last checkpoint commit | 0ece5ea Switch the remaining document readers to Pydantic for ARCH-02. |
| RED commit | none |
| Locked tests | none |
| Test model | Composer |
| Code model | Composer |
| Family waiver | Maintainer continue-as-long-as-you-can, 2026-12-15 |
| Planted fault | Pack planted fault earlier; remaining documents same-pass green. |
| Requirements | Story ARCH2-R01, ARCH2-R02 DONE. ARCH2-R03 deferred (JSON Schema when a caller is named; DOC-04). |
| Packs v2 | `docs/reference/packs2.md` at 73ce4208cefc1c4833efec4ba6498f511dc565e8 |
| Blockers | None |
| **Exact next action** | No further ARCH-02 implementation. ARCH2-R03 deferred to DOC-04 / a named schema caller. Continue stage-4 with DOC-04 or ARCH-01 one route. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| ARCH2-R01 | ARCH-02 | Eight classes; all eight readers return the class; load_* returns model_dump(). | DONE |
| ARCH2-R02 | ARCH-02 | Rejections covered by arch02_* tests; bound OK. | DONE |
| ARCH2-R03 | ARCH-02 | Deferred: generate JSON Schema from the shared models when a caller is named (DOC-04). | DEFERRED |

## Tasks

### Task 0 — approve the plan

**Inputs / contracts:** the story decisions of 2026-12-14, `docs/reference/packs2.md`, `common/jsonio.py`, `common/canonical.py`, `common/store.py`, `common/validate.py`.
**Change files:** `plan/ARCH-02.md`
**Acceptance / stop:** human approval recorded. No production code and no new acceptance test in this task.

- [x] Maintainer approval recorded in the checkpoint.
- [x] Baseline command above remains the recorded result (FMT/VR still green through step 2).

### Task 1 — refuse a file larger than 1 MiB before parse

**Requirements:** ARCH2-R02
**Files:** `common/jsonio.py`, `common/canonical.py`, `tests/test_arch02_json_bound.py`
**Test first:** `python3 -m unittest tests.test_arch02_json_bound`. Expected RED: `read_json` still parses a valid file of 1 MiB + 1 byte, so `ValueError` is not raised. `pack_directory_digest` still completes for a valid `pack.json` of that size, for a pretty file with `format_version` over that size, and for a non-JSON member over that size. An invalid file over the bound still fails in the parser. The failure is that missing bound, not a missing import.
**Validation:** rerun the baseline command. A file of exactly 1,048,576 bytes still parses.
**Stop if:** the bound would reject a saved document that exists in this tree. The largest one found on 2026-12-14 is under 16 KiB.

`read_json` takes the file size before it reads the text. A size above 1,048,576 bytes raises `ValueError`, names the path, and does not call `json.loads`. The parsable file over the bound is 1,048,577 bytes and 524,293 characters, so a count of characters does not trip it. The same bound applies in `common/canonical.py` before either `json.loads` of a pack file, including a member that is not JSON. That path raises `ValueError` and does not write. A non-JSON member over the bound is not hashed as stored. A file at the bound is still read. The test's over-bound errors, including their cause and context, are not `JSONDecodeError` and not `UnicodeDecodeError`. The test records every `json.loads` and every `Path.read_text`. The oversized file is not an argument to `json.loads`. `read_json` does not read that file as text. A small member of the same directory may still be parsed.

- [x] RED observed for a file larger than 1 MiB.
- [x] The new test was reviewed against the story and committed as the lock.
- [x] Code written by Grok after the maintainer waived the family split on 2026-12-14. Locked test paths unchanged.
- [x] One planted fault was caught by the locked test and then reverted.
- [x] A file of 1 MiB still parses, and the baseline command passes.
- [x] Checkpoint saved and the green commit created.

### Task 2 — eight document classes load a stored dict (step 1)

**Requirements:** ARCH2-R01, ARCH2-R02
**Files:** `requirements.txt`, `models/pydantic/` (base + eight documents), and a new test. `common/store.py` stays. Callers stay. `tests/test_arch02_read_pack.py` locks the withdrawn `read_pack`/`upgraded` contract and is not the target.
**Test first:** a new test for the 2026-12-15 rule. For Pack (and smoke for the other seven names): construct from a dict with no `format_version` and from `format_version` 1; both are that one class; file bytes stay; version 2, the string `"1"`, an unknown field, and `sealed=True` without `signed` are rejected. No existing test and no caller moves.
**Validation:** the baseline command still passes, because step 1 changes no caller.
**Stop if:** a class rejects a dict its current validator accepts, or accepts a dict that validator rejects, on the raw dict. Stop and report. Do not change the fixture or the validator to hide it. Stop if the class writes the file.

Decided 2026-12-15. One class per saved document, current version only. The class owns the upgrade functions (dict in, dict out). A missing `format_version` is version 0. A newer version raises before a function runs. `from_file` / `from_json` read into a dict and construct. Unknown fields forbidden where the validator is strict; RemedyReport and ReviewItems stay permissive to match their readers. `is_signed()` / `sealed` as decided. `model_dump()` is not a digest input. Callers stay on the hand-written validators until step 2.

Maintainer 2026-12-15: take the Claude/Qwen package with all eight classes into the tree; discard `arch02-grok`. Model-owned raises in the package use `ValueError`, not `ModelError`. Validators may still raise `ModelError` when `_shape` calls them.

- [x] Eight classes + base copied into `models/pydantic/` from `arch02-claude`; `pydantic>=2,<3` in `requirements.txt`.
- [x] `arch02-grok` worktree and branch removed.
- [x] Acceptance test `tests/test_arch02_documents.py` written against the 2026-12-15 rule (classes directly; no `read_pack`). Already green — `Locked tests` = none.
- [x] `python3 -m unittest tests.test_arch02_documents -v` — Ran 4 tests, OK.
- [x] Baseline + bound + documents: Ran 45 tests, OK.
- [x] Green commit `924c33153de06088bc5231f3e44fb178ec2c1923` (pushed on `DanielFl/stage-4-one-route`).
- [x] Step 2 Pack: `read_pack` returns `Pack` after `validate_pack` + `Pack._load` on the same raw dict; `load_pack` returns `model_dump()`. `tests/test_arch02_read_pack.py` rewritten. `tests/test_fmt01_load.py` dumps Pack before save. Planted fault caught.
- [x] Step 2 for RunResult, Claim, Requirement, CurbpackConfig, ReviewReport, ReviewItems, RemedyReport. Commits `9a1445f`, `ca2903b`, `0ece5ea`.
- [x] Story closed for R01/R02; R03 deferred.

## Work log

- **2026-12-14 / Task 0:** Decisions of this date are in the story. `python3 -m unittest tests.test_fmt01_load tests.test_fmt01_chain tests.test_vr00_pack_seal tests.test_story_plan_contract` printed `Ran 44 tests in 0.270s` and `OK`. `scripts/check_story_plan.py` now accepts a requirement id with a digit before `-R`, so `ARCH2-R01` is a real row. That guardrail test is `test_story_ids_with_a_digit_count_as_requirement_rows`. No production code and no acceptance test for Task 1 or Task 2 was written. Plan review found one blocking issue: Task 2's expected RED was a missing import. The task now locks `AttributeError` when the test reads `is_signed()` and the upgraded mark on the dict `read_pack` returns today. Rejections `validate_pack` already makes stay guards. The second plan review still found that contradiction, and no third review was run. Maintainer decision the same day: `read_pack` keeps the triple. The first value is the model. The test reads `is_signed()` and `upgraded` on that value. `load_pack` unpacks the triple and returns today's dict. Plan status returns to DRAFT. Approval of the plan is still required before any test. The same day, the locked test for Task 2 is the whole module: bytes, `upgraded` true or false, `is_signed()`, the `load_pack` dict, and the four rejections. Numbered placeholders for the later documents were removed. This plan is Task 1 and Task 2. The run result is a new step after Task 2 is verified. Maintainer approved the plan on 2026-12-14. IMPL-START Task 1, criterion ARCH2-R02. Test writer family: Grok. `python3 -m unittest tests.test_arch02_json_bound -v` printed `Ran 4 tests in 0.023s` and `FAILED (failures=3)`. The three failures are `AssertionError: ValueError not raised` from `read_json` and from `pack_directory_digest` on a file of 1 MiB + 1 byte. `test_read_json_reads_a_file_of_exactly_1_mib` passed. The failure is the missing bound, not an import error. After the test review, the module also requires a digest of exactly 1 MiB to return, a versioned file over the bound to be refused before parse, and an invalid oversized file to raise `ValueError` whose cause is not `JSONDecodeError`. Rerun: `python3 -m unittest tests.test_arch02_json_bound -v` printed `Ran 5 tests in 0.033s` and `FAILED (failures=3)`. Two failures are `ValueError not raised`. The third is `JSONDecodeError` as the cause of the `read_json` error. The two exact-size tests passed. The second test review still blocked the lock: the `read_json` case uses invalid JSON, so it does not prove a parsable file over 1 MiB is refused. No third review was run. The test is not committed. Production code is unchanged. Maintainer authorized a new test the same day. The module now has a parsable file of 1 MiB + 1 byte for `read_json` and for `pack.json`, an invalid file whose error, cause, and context must not be `JSONDecodeError` or `UnicodeDecodeError`, a non-JSON member over the bound that must be refused, a non-JSON member of exactly 1 MiB that must still be hashed, and the pretty versioned file over the bound. `python3 -m unittest tests.test_arch02_json_bound -v` printed `Ran 9 tests in 0.051s` and `FAILED (failures=6)`. Four failures are `AssertionError: ValueError not raised`: the parsable `read_json` file, the parsable `pack.json`, the non-JSON member, and the versioned file. Two failures are `JSONDecodeError` on the invalid-file probes, one as the `read_json` cause and one as the digest exception itself. The three exact-size tests passed. The failure is the missing bound, not an import error. Production code is unchanged. The rewritten test is not committed. Review [d31cc33f-9641-4fae-88d0-8b4ffcf935e3](d31cc33f-9641-4fae-88d0-8b4ffcf935e3) found one Important issue: every over-bound text fixture was ASCII, so counting characters after decoding passed all 9 tests and still accepted a 1,048,577-byte file of two-byte characters. The parsable `read_json` file and the parsable `pack.json` are now that file: 1,048,577 bytes and 524,293 characters. Minor notes from that review, not changed: the parse-order check is indirect for a file that decodes, the exact-size digest tests check only the hex length, the versioned fixture uses `dump_text`, and the error must contain the full path. Rerun: `python3 -m unittest tests.test_arch02_json_bound -v` printed `Ran 9 tests in 0.047s` and `FAILED (failures=6)`. The four `ValueError not raised` failures and the two `JSONDecodeError` probes are unchanged. The three exact-size tests passed. Production code is unchanged. Re-review [f03e0f65-07b8-4c9f-a181-34a6121c1c2d](f03e0f65-07b8-4c9f-a181-34a6121c1c2d) still blocked the lock. Important: `_assert_refused_before_parse` accepts a `ValueError` raised after the member parser has already run, and that parser catches a decode error and returns the raw bytes. A late size check on the non-JSON member and on the versioned file would pass. The same review's minor note, not changed: a digest of length 64 does not prove the exact-size member was included. No third review was run. The test is not committed. Production code is unchanged. Maintainer authorized one more test edit the same day. Each refusal now records `json.loads` and `Path.read_text`, then calls the real function. The oversized bytes are not an argument to `json.loads`. The two `read_json` refusals also require that the path was not read as text. A small member may still be parsed. `python3 -m unittest tests.test_arch02_json_bound -v` printed `Ran 9 tests in 0.055s` and `FAILED (failures=6)`. Four failures are `AssertionError: ValueError not raised`. Two are `JSONDecodeError` on the invalid-file probes. The three exact-size tests passed. The failure is the missing bound, not an import error. The spy assertions are not reached on those six failures. A separate check called `read_json` on the 1,048,577-byte file under the same watcher: `json.loads` received the decoded text and `read_text` received the path, and the new assertions reject that record. Production code is unchanged. Review [05cbf7fe-f254-4843-b605-3249a6172074](05cbf7fe-f254-4843-b605-3249a6172074) found no Critical or Important issue. Three minor notes, not changed: the digest tests do not spy `read_bytes`, the versioned fixture is ASCII and uses the platform newline, and the exact-size digest tests check only the hex length. The test is the lock. The failure is the missing bound. The red commit is 9432d33a93b385d0cff1ee59eec8857f96ec9724. A code writer from another model family was requested the same day and did not start: the other-model limit was reached, and the call was switched to Auto before any edit. `common/jsonio.py` and `common/canonical.py` are unchanged. Code model stays n/a.
- **2026-12-14 / Task 1:** Maintainer waived the family split the same day because the other-model quota was empty in this chat and in another. Code model: Grok. Test model: Grok. The bound was already an uncommitted diff in `common/jsonio.py` and `common/canonical.py`: `refuse_oversized_file` uses `stat().st_size` and raises `ValueError` naming the path before `read_text` and before either `json.loads`. `python3 -m unittest tests.test_arch02_json_bound -v` printed `Ran 9 tests in 0.072s` and `OK`. `python3 -m unittest tests.test_fmt01_load tests.test_fmt01_chain tests.test_vr00_pack_seal tests.test_story_plan_contract` printed `Ran 44 tests in 0.348s` and `OK`. Planted fault: `>` changed to `>=`. `python3 -m unittest tests.test_arch02_json_bound.JsonBoundTest.test_read_json_reads_a_file_of_exactly_1_mib -v` printed `Ran 1 test in 0.002s` and `FAILED (errors=1)`, `ValueError: file larger than 1 MiB`. Comparison restored to `>`. Locked test was not edited. No independent review was run. `scripts/check_story_plan.py` accepts a same-family lock only when the plan records `Family waiver`. Green commit `099b52b11beeb27bfe4ba2141e0d9c8556b8ab27`.
- **2026-12-14 / Task 2 RED:** ARCH2-R01, ARCH2-R02. Test writer family: Grok. `python3 -m unittest tests.test_arch02_read_pack -v` printed `Ran 5 tests in 0.033s` and `FAILED (errors=3)`. The three errors are `AttributeError: 'dict' object has no attribute 'upgraded'` on a Pack with no `format_version`, on a Pack with a `signed` block, and on a Pack that already has `format_version` 1. `test_load_pack_matches_the_stored_keys_without_upgraded` and `test_rejections_leave_the_bytes` passed. The failure is the missing model, not an import error.
- **2026-12-15 / Task 2 withdrawn:** Maintainer replaced the version classes. One class per document. Upgrade functions take a dict and return a dict. The class is constructed from the modern dict. Step 1 builds that class and moves no caller. Step 2 switches code and tests. `tests/test_arch02_read_pack.py` locks the withdrawn contract. The copies in `arch02-claude` and `arch02-grok` are not merged. No production code was changed on this date.
- **2026-12-15 / Task 2 intake:** Maintainer: bring all eight classes from `arch02-claude` (Claude ran Qwen); discard grok. Copied `models/pydantic/` into the main tree. Model-owned raises became `ValueError`. `requirements.txt` gained `pydantic>=2,<3`. No caller changed. `arch02-grok` removed.
- **2026-12-15 / Task 2 step 1 green:** Wrote `tests/test_arch02_documents.py`. Ran 4 tests, OK. Combined 45 tests OK. Commit `924c331` / plan `a2024c1`.
- **2026-12-15 / Task 2 step 2 Pack:** Rewrote `tests/test_arch02_read_pack.py`. RED then green. Commit `5b572e0`.
- **2026-12-15 / Task 2 step 2 RunResult:** `tests/test_arch02_run_result.py`. Commit `9a1445f`.
- **2026-12-15 / Task 2 step 2 Claim:** `tests/test_arch02_claim.py`; retired-claim fmt01 dumps. Commit `ca2903b`.
- **2026-12-15 / Task 2 step 2 remaining:** Requirement, CurbpackConfig, ReviewReport, ReviewItems, RemedyReport readers switched. `tests/test_arch02_remaining_docs.py`. Combined suite Ran 55 tests, OK. Commit `0ece5ea`.
- **2026-12-15 / close:** Plan status DONE. ARCH2-R03 deferred to DOC-04. Moved to `impl/ARCH-02.md`.
