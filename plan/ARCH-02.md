# ARCH-02 — Shared contract implementation

## Summary

- **Story:** `docs/agile/epics/02-modularize-studio/stories/ARCH-02-shared-pydantic-models.md`
- **Goal:** `read_json` refuses a file larger than 1 MiB before parsing, and `read_pack` checks that file with both `validate_pack` and the Pack model.
- **Scope / exclusions:** This plan is Task 1 and Task 2. Task 2 changes `read_pack` and `load_pack` and adds `models/pydantic/pack/`. Other callers of `validate_pack` stay. No `sign`, no `unsign`, no `model_dump()` into a digest, no FastAPI route, no JSON Schema generation, no second document. After Task 2 is verified, the run result is written as its own step. `docs/reference/packs2.md` gains no field.
- **Baseline:** `python3 -m unittest tests.test_fmt01_load tests.test_fmt01_chain tests.test_vr00_pack_seal tests.test_story_plan_contract` on 2026-12-14. Ran 44 tests, OK. `requirements.txt` has no pydantic.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | APPROVED |
| Approved by | Maintainer, 2026-12-14 |
| Current task | Task 2 — read_pack returns a Pack model |
| Last completed task | Task 1 — refuse a file larger than 1 MiB before parse |
| Last verified tests | `python3 -m unittest tests.test_arch02_json_bound -v` — Ran 9 tests, OK. `python3 -m unittest tests.test_fmt01_load tests.test_fmt01_chain tests.test_vr00_pack_seal tests.test_story_plan_contract` — Ran 44 tests, OK. |
| Last checkpoint commit | 099b52b11beeb27bfe4ba2141e0d9c8556b8ab27 |
| RED commit | 9432d33a93b385d0cff1ee59eec8857f96ec9724 |
| Locked tests | tests/test_arch02_json_bound.py |
| Test model | Grok |
| Code model | Grok |
| Family waiver | Maintainer, 2026-12-14. Other-model quota empty. Same family writes Task 1. |
| Planted fault | `python3 -m unittest tests.test_arch02_json_bound.JsonBoundTest.test_read_json_reads_a_file_of_exactly_1_mib -v` — `>=` refused a file of exactly 1 MiB. ValueError: file larger than 1 MiB. Ran 1 test, FAILED (errors=1). Comparison restored to `>`. |
| Requirements | Story ARCH2-R01, ARCH2-R02, and ARCH2-R03 in `docs/agile/epics/02-modularize-studio/stories/ARCH-02-shared-pydantic-models.md`. No new `docs/req/` file. |
| Packs v2 | `docs/reference/packs2.md` at 73ce4208cefc1c4833efec4ba6498f511dc565e8 |
| Blockers | None |
| **Exact next action** | Two writers implement Task 2 against the red test, in separate copies. Nothing merges until the result is usable. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| ARCH2-R01 | ARCH-02 | Task 2: one Pack fixture, absent `format_version` and `format_version` 1, round-trips through `read_pack` with the same stored bytes. | DRAFT |
| ARCH2-R02 | ARCH-02 | Task 1 rejects a file larger than 1 MiB before parse. Task 2 rejects a Pack `validate_pack` already rejects (`format_version` 2, the string `"1"`, an unknown field, `sealed=True` without `signed`). The file bytes stay. | DRAFT |
| ARCH2-R03 | ARCH-02 | No caller needs a generated schema in this approval. Schema generation waits until a caller is named. | DEFERRED |

## Tasks

### Task 0 — approve the plan

**Inputs / contracts:** the story decisions of 2026-12-14, `docs/reference/packs2.md`, `common/jsonio.py`, `common/canonical.py`, `common/store.py`, `common/validate.py`.
**Change files:** `plan/ARCH-02.md`
**Acceptance / stop:** human approval recorded. No production code and no new acceptance test in this task.

- [x] Maintainer approval recorded in the checkpoint.
- [ ] Baseline command above remains the recorded result.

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

### Task 2 — `read_pack` checks the raw Pack with the model

**Requirements:** ARCH2-R01, ARCH2-R02
**Files:** `requirements.txt`, `models/pydantic/pack/v0.py`, `models/pydantic/pack/v1.py`, `models/pydantic/pack/__init__.py`, `common/store.py` (`read_pack` and `load_pack`), `tests/test_arch02_read_pack.py`
**Test first:** `python3 -m unittest tests.test_arch02_read_pack`. The whole module is the lock. It imports `read_pack` and `load_pack` from `common.store`, which exist today. A Pack with no `format_version`: the file bytes stay, `upgraded` is true, and `is_signed()` follows whether `signed` is present. A Pack that already has `format_version` 1: the file bytes stay, and `upgraded` is false. `load_pack` returns a dict with the same keys and values as today, and without an `upgraded` key. `format_version` 2, the string `"1"`, an unknown field, and `sealed=True` without `signed` are rejected, and the file bytes stay. Expected RED: the first value is a dict, so reading `is_signed()` or `upgraded` raises `AttributeError`. That is the missing behavior. The other assertions are in the same file. A disagreement between the model and `validate_pack` stops the step and is reported. No saved Pack shows that disagreement today, so it is not a separate red test.
**Validation:** baseline command, plus `python3 -m unittest tests.test_vr00_signature tests.test_fmt01_prompt`.
**Stop if:** the model rejects a Pack `validate_pack` accepts, or accepts a Pack `validate_pack` rejects, on the raw dict. Stop and report. Do not change the fixture or `validate_pack` to hide it. Stop if `read_pack` writes. Stop if a version digest or a pack directory digest changes.

`requirements.txt` gains pydantic v2. `v0` is the Pack whose `format_version` key is absent. `v1` is the Pack whose `format_version` is the integer 1, and it owns the step that sets that integer and changes nothing else. `__init__.py` re-exports the v1 class. Both classes forbid unknown fields and do not coerce types. The `signed` block is a nested model with `at`, `name`, and `signature`. `is_signed()` is true when that block is present. `load` receives `sealed` and passes it to the previous class. `sealed=True` requires the block. `load` on v1 calls v0 when the file is older, then runs the one step. A version other than absent or 1 is rejected before that call. The model carries `upgraded` in memory. `model_dump()` does not emit it.

`read_pack` runs `validate_pack` and the model on that same raw dict and the same `sealed`. Both reject: the existing error, and the file is unchanged. They disagree: `common.errors.ModelError`, and the file is unchanged. Both accept: the v1 step runs only when the file is older than version 1. `read_pack` returns the same triple it returns today. The first value is the model. The second is the version stored in the file, and the third is the current version. The test reads `is_signed()` and `upgraded` on that first value. `load_pack` unpacks the triple and returns a plain dict of the stored keys, the dict its callers get today, with no `upgraded` key. The mark is not a digest input. This task adds no digest call. A later digest call uses `common/canonical.py` and `common/signing.py` with the dict from the file. Callers other than `read_pack` keep `validate_pack`.

- [ ] RED observed as `AttributeError` on `is_signed()` or `upgraded` of the dict that is the first value of `read_pack` today.
- [ ] The new test was reviewed against the story and committed as the lock.
- [ ] Code written by a different model family, with locked test paths unchanged.
- [ ] One planted fault was caught by the locked test and then reverted.
- [ ] The locked file asserts the bytes, `upgraded` true or false, `is_signed()`, the `load_pack` dict, and the four rejections. A disagreement stops the step and is reported.
- [ ] Digest and signature tests in the validation command pass.
- [ ] Checkpoint saved and the green commit created.

## Work log

- **2026-12-14 / Task 0:** Decisions of this date are in the story. `python3 -m unittest tests.test_fmt01_load tests.test_fmt01_chain tests.test_vr00_pack_seal tests.test_story_plan_contract` printed `Ran 44 tests in 0.270s` and `OK`. `scripts/check_story_plan.py` now accepts a requirement id with a digit before `-R`, so `ARCH2-R01` is a real row. That guardrail test is `test_story_ids_with_a_digit_count_as_requirement_rows`. No production code and no acceptance test for Task 1 or Task 2 was written. Plan review found one blocking issue: Task 2's expected RED was a missing import. The task now locks `AttributeError` when the test reads `is_signed()` and the upgraded mark on the dict `read_pack` returns today. Rejections `validate_pack` already makes stay guards. The second plan review still found that contradiction, and no third review was run. Maintainer decision the same day: `read_pack` keeps the triple. The first value is the model. The test reads `is_signed()` and `upgraded` on that value. `load_pack` unpacks the triple and returns today's dict. Plan status returns to DRAFT. Approval of the plan is still required before any test. The same day, the locked test for Task 2 is the whole module: bytes, `upgraded` true or false, `is_signed()`, the `load_pack` dict, and the four rejections. Numbered placeholders for the later documents were removed. This plan is Task 1 and Task 2. The run result is a new step after Task 2 is verified. Maintainer approved the plan on 2026-12-14. IMPL-START Task 1, criterion ARCH2-R02. Test writer family: Grok. `python3 -m unittest tests.test_arch02_json_bound -v` printed `Ran 4 tests in 0.023s` and `FAILED (failures=3)`. The three failures are `AssertionError: ValueError not raised` from `read_json` and from `pack_directory_digest` on a file of 1 MiB + 1 byte. `test_read_json_reads_a_file_of_exactly_1_mib` passed. The failure is the missing bound, not an import error. After the test review, the module also requires a digest of exactly 1 MiB to return, a versioned file over the bound to be refused before parse, and an invalid oversized file to raise `ValueError` whose cause is not `JSONDecodeError`. Rerun: `python3 -m unittest tests.test_arch02_json_bound -v` printed `Ran 5 tests in 0.033s` and `FAILED (failures=3)`. Two failures are `ValueError not raised`. The third is `JSONDecodeError` as the cause of the `read_json` error. The two exact-size tests passed. The second test review still blocked the lock: the `read_json` case uses invalid JSON, so it does not prove a parsable file over 1 MiB is refused. No third review was run. The test is not committed. Production code is unchanged. Maintainer authorized a new test the same day. The module now has a parsable file of 1 MiB + 1 byte for `read_json` and for `pack.json`, an invalid file whose error, cause, and context must not be `JSONDecodeError` or `UnicodeDecodeError`, a non-JSON member over the bound that must be refused, a non-JSON member of exactly 1 MiB that must still be hashed, and the pretty versioned file over the bound. `python3 -m unittest tests.test_arch02_json_bound -v` printed `Ran 9 tests in 0.051s` and `FAILED (failures=6)`. Four failures are `AssertionError: ValueError not raised`: the parsable `read_json` file, the parsable `pack.json`, the non-JSON member, and the versioned file. Two failures are `JSONDecodeError` on the invalid-file probes, one as the `read_json` cause and one as the digest exception itself. The three exact-size tests passed. The failure is the missing bound, not an import error. Production code is unchanged. The rewritten test is not committed. Review [d31cc33f-9641-4fae-88d0-8b4ffcf935e3](d31cc33f-9641-4fae-88d0-8b4ffcf935e3) found one Important issue: every over-bound text fixture was ASCII, so counting characters after decoding passed all 9 tests and still accepted a 1,048,577-byte file of two-byte characters. The parsable `read_json` file and the parsable `pack.json` are now that file: 1,048,577 bytes and 524,293 characters. Minor notes from that review, not changed: the parse-order check is indirect for a file that decodes, the exact-size digest tests check only the hex length, the versioned fixture uses `dump_text`, and the error must contain the full path. Rerun: `python3 -m unittest tests.test_arch02_json_bound -v` printed `Ran 9 tests in 0.047s` and `FAILED (failures=6)`. The four `ValueError not raised` failures and the two `JSONDecodeError` probes are unchanged. The three exact-size tests passed. Production code is unchanged. Re-review [f03e0f65-07b8-4c9f-a181-34a6121c1c2d](f03e0f65-07b8-4c9f-a181-34a6121c1c2d) still blocked the lock. Important: `_assert_refused_before_parse` accepts a `ValueError` raised after the member parser has already run, and that parser catches a decode error and returns the raw bytes. A late size check on the non-JSON member and on the versioned file would pass. The same review's minor note, not changed: a digest of length 64 does not prove the exact-size member was included. No third review was run. The test is not committed. Production code is unchanged. Maintainer authorized one more test edit the same day. Each refusal now records `json.loads` and `Path.read_text`, then calls the real function. The oversized bytes are not an argument to `json.loads`. The two `read_json` refusals also require that the path was not read as text. A small member may still be parsed. `python3 -m unittest tests.test_arch02_json_bound -v` printed `Ran 9 tests in 0.055s` and `FAILED (failures=6)`. Four failures are `AssertionError: ValueError not raised`. Two are `JSONDecodeError` on the invalid-file probes. The three exact-size tests passed. The failure is the missing bound, not an import error. The spy assertions are not reached on those six failures. A separate check called `read_json` on the 1,048,577-byte file under the same watcher: `json.loads` received the decoded text and `read_text` received the path, and the new assertions reject that record. Production code is unchanged. Review [05cbf7fe-f254-4843-b605-3249a6172074](05cbf7fe-f254-4843-b605-3249a6172074) found no Critical or Important issue. Three minor notes, not changed: the digest tests do not spy `read_bytes`, the versioned fixture is ASCII and uses the platform newline, and the exact-size digest tests check only the hex length. The test is the lock. The failure is the missing bound. The red commit is 9432d33a93b385d0cff1ee59eec8857f96ec9724. A code writer from another model family was requested the same day and did not start: the other-model limit was reached, and the call was switched to Auto before any edit. `common/jsonio.py` and `common/canonical.py` are unchanged. Code model stays n/a.
- **2026-12-14 / Task 1:** Maintainer waived the family split the same day because the other-model quota was empty in this chat and in another. Code model: Grok. Test model: Grok. The bound was already an uncommitted diff in `common/jsonio.py` and `common/canonical.py`: `refuse_oversized_file` uses `stat().st_size` and raises `ValueError` naming the path before `read_text` and before either `json.loads`. `python3 -m unittest tests.test_arch02_json_bound -v` printed `Ran 9 tests in 0.072s` and `OK`. `python3 -m unittest tests.test_fmt01_load tests.test_fmt01_chain tests.test_vr00_pack_seal tests.test_story_plan_contract` printed `Ran 44 tests in 0.348s` and `OK`. Planted fault: `>` changed to `>=`. `python3 -m unittest tests.test_arch02_json_bound.JsonBoundTest.test_read_json_reads_a_file_of_exactly_1_mib -v` printed `Ran 1 test in 0.002s` and `FAILED (errors=1)`, `ValueError: file larger than 1 MiB`. Comparison restored to `>`. Locked test was not edited. No independent review was run. `scripts/check_story_plan.py` accepts a same-family lock only when the plan records `Family waiver`. Green commit `099b52b11beeb27bfe4ba2141e0d9c8556b8ab27`.
- **2026-12-14 / Task 2 RED:** ARCH2-R01, ARCH2-R02. Test writer family: Grok. `python3 -m unittest tests.test_arch02_read_pack -v` printed `Ran 5 tests in 0.033s` and `FAILED (errors=3)`. The three errors are `AttributeError: 'dict' object has no attribute 'upgraded'` on a Pack with no `format_version`, on a Pack with a `signed` block, and on a Pack that already has `format_version` 1. `test_load_pack_matches_the_stored_keys_without_upgraded` and `test_rejections_leave_the_bytes` passed. The failure is the missing model, not an import error.
