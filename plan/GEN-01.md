# GEN-01 — A document reads its version first

## Summary

- **Story:** `docs/agile/epics/23-versioned-load/stories/GEN-01-versioned-document.md`
- **Goal:** Each of the eight existing document classes is the only reader and the only writer of its file. Load reads `format_version` from a 32-byte prefix, or from one temporary whole-file search when those bytes lack the key, migrates one version at a time, constructs the class, and keeps the load path in memory. Opening does not ask and does not write. Without a change there is no save. A save of a dirty upgraded object asks before it writes the newest format. After a successful save, `dirty` and `upgraded` are false.
- **Scope / exclusions:** The generic load and save pattern for every Pydantic document class. GEN-01 switches the eight that exist, one class at a time: Pack, Requirement, Claim, CurbpackConfig, RunResult, ReviewItems, ReviewReport, RemedyReport. Later classes use the same pattern. The compatibility search lives in one module and is removed in a later story. Out of scope: EP-25, CFG-01 studio class, EP-21 file moves, CLN-02–04, `provisions.json`, `coverage.json`, `CurbpackStudioConfig`, run-files sidecar class, discover-abort flake fix, removing the compatibility function. No EP-02 work. No new Packs v2 field.
- **Baseline:** `python3 -m unittest tests.test_fmt01_load tests.test_fmt01_chain -v` — Ran 23 tests in 0.165s, OK. Observed 2026-12-20 on `dd12cbad4ad8dc3890e9b6549f7d807b982652b1`.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | APPROVED |
| Approved by | Maintainer 2026-12-20: nested change was already covered by the object rule; run the approved plan |
| Current task | Task 4 — Claim |
| Last completed task | Task 3 — Requirement |
| Last verified tests | python3 -m unittest tests.test_gen01_requirement tests.test_gen01_pack tests.test_gen01_document tests.test_fmt01_load tests.test_fmt01_prompt tests.test_vr00_pack_seal tests.test_arch02_remaining_docs — Ran 96 tests in 10.654s, OK. Known later failures: python3 -m unittest tests.test_e2e_annex_vii tests.test_rev03_review tests.test_review_deviations tests.test_vl04_claim_binding — FAILED failures=2 errors=9, Claim digest. |
| Last checkpoint commit | fca278ffcb7b23b7a3ae8ea91d4f574a84609393 |
| RED commit | 15ef35506b217c8225495cbcf38e7b8666bf1e84 |
| Locked tests | tests/test_gen01_requirement.py |
| Test model | Grok 4.7 |
| Code model | Grok 4.7 |
| Planted fault | read_requirement cleared the load path after Requirement.from_file. python3 -m unittest tests.test_gen01_requirement.Gen01RequirementTest.test_read_requirement_loads_through_requirement_and_keeps_the_path -v — FAIL: AssertionError: None != PosixPath. Restored. |
| Requirements | GEN1-R01, GEN1-R02, GEN1-R03, GEN1-R04 on the story. No docs/req document. |
| Packs v2 | docs/reference/packs2.md. Absent format_version means version 0. Present stored value is only integer 1. A JSON boolean is not an integer. A stored format_version is part of the version digest of the saved representation. A saved file that lacks the key is hashed as saved. signed.signature stays out of its own digest. No new field. |
| Blockers | None |
| **Exact next action** | Task 4 IMPL-START: write Claim tests, observe RED, review, and lock. |

## Current behavior

`Document.from_file` in `models/pydantic/base.py` calls `read_json`, which reads the whole file after the 1 MiB check. The path is not kept on the object. `_load` runs `_shape` first. `_shape` calls the current validator, including `validate_format_version`, which accepts only integer 1 or an absent key. `_upgrade` then runs `PRODUCTION_FORMAT_STEPS`. `upgrade_format_0_to_1` sets `format_version` to 1 and changes no other field. The class is constructed after that validator-first path. Assignment does not validate: `Pack.name = 8` currently stores an int.

Production load does not go through `Document.from_file`. `read_pack`, `read_requirement`, `read_claim`, `read_run_result`, `read_curbpack`, `read_review_items`, `read_review_report`, and `read_remedy_report` call `read_json` and then `_load`. `load_pack`, `load_requirement`, `load_claim`, and `load_curbpack` return `model_dump()`, so the caller loses the class instance. Other modules still call `read_json` on `pack.json`, Requirement files, Claim files, `curbpack.json`, run results, review items, review reports, and remedy reports. Claim also runs `upgrade_stored_claim` for the retired `{check, args}` shape.

Opening an older Requirement, Pack, Claim, `curbpack.json`, or review-items file shows the FMT-01 Convert form in `studio/format_prompt.py`. Convert writes `format_version` 1. A normal save of a version-0 Requirement or an existing Claim without the key keeps the key absent.

`write_json` / `dump_text` in `common/jsonio.py` use `sort_keys=True`. A save stamps `format_version` 1, then sorts keys. A Claim file therefore starts with `args`. `curbpack.json` starts with `bind` or `claims_dir`. A Pack with `description` starts with `description`. `2026-12-10-Pilot` already wrote those version-1 files.

Writers still outside the classes: `save_pack`, `save_requirement`, `save_claim`, `save_run_result` in `common/store.py`; `save_curbpack` in `common/validate.py`; `save_review_items`, `write_items`, and `save_remedy_report` in `studio/review/impl/items.py`; `write_report` in `studio/compile/impl/report.py`; `studio/review/impl/decision.py` writes sealed `review-report_*.items.json`; `studio/pack/documents_model.py` writes `pack.json` and `curbpack.json`; `app/server.py` `_write_curbpack`; `app/project_selector.py` writes `curbpack.json` on create; `discovery/door.py` `save_directory_fields`; `checks/schema.py` writes `curbpack.json`; `save_working_requirement` and `write_claim`; `studio/pack/impl/editing.py` writes pending `pack.json` during seal; remediation rollback `write_json` of a Claim snapshot; `studio/format_prompt.py` Convert.

Digests use `canonical.canonical_json`, not disk bytes. Version digest ignores `format_version`, so a signed version-0 object that load converted to version 1 in memory still verifies. Pack directory digest ignores `format_version` on a Requirement file only when the stored bytes equal `dump_text` of that object, which today means `sort_keys=True`. A save that writes `format_version` first will miss that matcher unless `common/canonical.py` accepts both the old sorted pretty JSON and the new pretty JSON with `format_version` first.

The eight Pydantic classes have no `upgraded` or `dirty` flag today. `is_signed()` is true when the `signed` block is present.

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| GEN1-R01 | GEN-01 prefix, compatibility search, version 0, reject non-integer, reject newer than the class constant, 1 MiB, rest of file after the number when the prefix yielded it, class is the only reader | Planned per-class prefix tests: that class loads through `from_file`; prefix integer; whole-file search when the prefix lacks the key; absent key is version 0; sorted version-1 file still loads; non-integer and boolean rejected; file over 1 MiB refused; no remaining production `read_json` of that file | DRAFT |
| GEN1-R02 | GEN-01 convert then construct; `upgraded` after convert; `dirty` false after load; load path kept in memory; flags and path not on the file | Planned per-class convert tests: older dict accepted by the safety check; convert returns a dict; class constructed from that dict; `upgraded` true only after convert; `dirty` false after load; load path present after `from_file` and absent after `from_json`; flags and path absent from `model_dump()` | DRAFT |
| GEN1-R03 | GEN-01 save writes `format_version` first to the kept load path; class is the only writer | Planned per-class save tests: saved bytes start with `format_version`; save writes the kept path; every remaining writer of that file calls the class; a stored `format_version` is part of the digest of the saved representation; `pack.json` key order does not change the directory digest; every other file is hashed as its saved bytes; flags and path stay off the file | DRAFT |
| GEN1-R04 | GEN-01 change goes through the object and sets dirty; create dirty and not upgraded; seal sets dirty and saves every document that receives a seal in that action; Review Sign keeps `review_locked`; retire-sign still updates named Claims; open does not ask or write; no change means no save; save of a dirty upgraded object asks; decline does not write; revert only when a load path exists; accept writes newest format and clears both flags; process checkbox plus accept writes later without asking; process checkbox plus decline skips later asks and writes and logs a warning | Planned per-class save tests plus the save dialog: setter or assignment sets dirty; invalid assignment rejected; open leaves bytes and shows no Convert form; unchanged save leaves bytes; dirty upgraded save asks; decline leaves bytes; revert reloads from the path when a path exists; without a path the object stays; accept writes newest format and both flags are false; checkbox plus accept skips the next ask until restart; checkbox plus decline skips later asks and writes, logs a warning, and asks again after restart | DRAFT |

## Load and save to implement after approval

1. Refuse a file larger than 1 MiB.
2. Read the first 32 bytes. If those bytes contain `format_version` and yield an integer, use that integer and parse nothing else in the prefix. Then read the rest of the file, still within 1 MiB.
3. If those bytes contain `format_version` and do not yield an integer, reject. Do not treat that file as version 0. A JSON boolean is not an integer. Keep `type(value) is not int`.
4. If those bytes do not contain `format_version`, call the one temporary compatibility search of the whole file, still within 1 MiB. The search parses that bounded file and reads the `format_version` key. If the key is absent, the file is version 0. If the key is present and is not an integer, reject.
5. If the version is greater than the class constant, reject. Do not construct the class. Packs v2 still accepts only a present value of integer `1`. A present integer other than `1`, including stored `0`, is rejected. Keep the locked FMT-01 rejection shape: field `format_version`, expected `1, or absent`.
6. Run the safety check without requiring the current schema. The safety check still rejects a non-object. Claim runs `upgrade_stored_claim` after the version is known and before convert, as a shape change. If the version is older, call that class's convert function. Each function owns one step, calls the previous step when the data is still older, and returns a plain dict.
7. Construct the class from that dict. That construction is the current-version validation, including `sealed`, `published`, and Claim `extra_checks`. A current-version file skips convert and still constructs. After load, `upgraded` is true only when a convert function ran, and `dirty` is false. A load from a file keeps that path on the object. `from_json` keeps no disk path. Create starts `dirty` and not `upgraded`. The caller that writes the file to disk gives the path. Seal and any other in-memory change set `dirty`. Change goes through the object. Assignment uses the same setter and validates. Neither flag nor the path is a saved field. `studio/pack/documents_model.py` is a page view-model, not a second Pack or `CurbpackConfig`. Those two classes stay the only document models for `pack.json` and `curbpack.json`.
8. Each class `save` writes the path kept from load, or the path the create caller gave. Opening does not ask and does not write. Without a change there is no save. A save of a dirty upgraded object asks first. The dialog recommends the upgrade. Decline does not write. If the object has a load path, the person can revert, and revert loads the object again from that path. If the object has no load path, revert is not offered and the in-memory object is left as it is. A diff view is later. Accept writes the newest format, with `format_version` first. After that successful save, `dirty` and `upgraded` are false. The dialog may offer a checkbox that stops asking for the rest of the Studio process. If that box is checked and the person accepts, that process asks only once and later dirty upgraded saves write the newest format. If that box is checked and the person declines, later dirty upgraded saves in that process do not ask and do not write, and a warning is logged. A later start of the process asks again. Seal saves every document that receives a seal in that action, each by its own class, in the newest format, by this same save procedure. Pack Seal saves `pack.json` and does not write Requirement files. Review Sign saves the report and `review-report_<tid>.items.json`, and keeps today's `review_locked` write on `review_items.json`. Sign Off keeps today's `remedy_locked` write on that file. When a signed report has `remove_retired_checks` true, Sign still updates the Claim files that report named. Nothing is written in an older format. Remaining keys may stay sorted after `format_version`. Digests stay canonical. A document writer must not send the object through today's `sort_keys=True` dump. `common/canonical.py` must still ignore `format_version` for an old sorted pretty file and for a new prefix-first pretty file. A curbcheck run writes a new run-result file. It does not rewrite Pack, Requirement, or Claim files.
9. A change to a signed object removes `signed`. The object is then dirty and unsigned. Seal adds `signed` and sets `dirty`. A signed converted object stays signed while `dirty` is false.

The compatibility function lives only in `models/pydantic/legacy_format.py`. `Document.from_file` and `Document.from_json` are the only callers. The eight classes do not copy it.

Work is one class at a time. Task 1 puts the shared load, path, setters, and save dialog on `Document`. Each later task takes one class, finds every production read and write of that file, moves those calls onto the class, locks that class's tests, commits, and only then starts the next class.

`read_pack`, `read_requirement`, `read_claim`, `read_run_result`, `read_curbpack`, `read_review_items`, `read_review_report`, and `read_remedy_report` keep returning `(model, read_version, current_version)` so the locked ARCH-02 and FMT-01 load tests stay. `load_pack`, `load_requirement`, `load_claim`, and `load_curbpack` may still return `model_dump()` for a caller that only reads fields. A path that later changes or saves that document keeps the class instance.

## Decisions recorded

- 2026-12-20 maintainer: if `format_version` is not in the first 32 bytes, load calls one temporary compatibility search of the whole file. One module. Later story removes it.
- Missing key everywhere is version 0.
- `format_version` is written and read first when save writes the newest format.
- 2026-12-20 maintainer: the loaded class instance is kept. A change goes through that object. Assignment uses the setter. The setter sets `dirty`.
- 2026-12-20 maintainer: the object keeps the load path in memory. Save writes to that path. The path is not written to the file. A later FastAPI body has no disk path.
- 2026-12-20 maintainer: opening does not ask and does not write. Without a change there is no save. A save of a dirty upgraded object asks first. The dialog recommends the upgrade. Declining does not write. If the object has a load path, the person can revert from that path. If it has no load path, revert is not offered and the in-memory object is left as it is. A diff view is later. After a successful save, `dirty` and `upgraded` are false. The dialog may offer a checkbox that stops asking for the rest of the Studio process. If that box is checked and the person accepts, that process asks only once. If that box is checked and the person declines, later dirty upgraded saves in that process do not ask and do not write, and a warning is logged. A later start of the process asks again.
- 2026-12-20 maintainer: the caller that writes to disk gives the path. `studio/pack/documents_model.py` is not a second document model.
- 2026-12-20 maintainer: seal saves every document that receives a seal in that action, each by its own class, in the newest format, by the same save procedure. Pack Seal saves `pack.json`. Review Sign saves the report and the sealed items snapshot, and keeps today's lock writes on `review_items.json`. Retire-sign still updates the named Claim files.
- 2026-12-20 maintainer: the class is the only reader and the only writer of its file. Remaining raw `read_json` of that file is in GEN-01, not deferred.
- 2026-12-20 maintainer: implement one class at a time, finish that class, commit, then the next.
- 2026-12-20 maintainer: `upgraded` and `dirty` live only on the Pydantic class. Convert sets `upgraded`. Create starts `dirty` and not `upgraded`. Seal sets `dirty`. A signed converted object stays signed while `dirty` is false. A change to a signed object removes `signed`.
- 2026-12-20 maintainer: locked FMT-01 save tests may be updated so they follow GEN-01. Locked FMT-01 prompt tests that still ask on open, or that Convert writes on open, are updated so opening does not ask and a save without change does not write. Each class task updates that class's FMT-01 rows.
- 2026-12-20 maintainer: locked CC-02 `--add-check` tests may be updated so `--add-check` refuses an older `curbpack.json`, writes nothing, and exits non-zero.
- GEN-01 includes `CurbpackConfig` as the only reader and writer of `curbpack.json`. CFG-01 still creates `CurbpackStudioConfig`. CFG-03 still covers studio-config upgrade-on-save after CFG-01.
- 2026-12-20 maintainer: there is no separate headless save rule. A save of an upgraded object asks. A curbcheck run writes a new run-result and does not rewrite Pack, Requirement, or Claim files.
- 2026-12-20 maintainer: `curbcheck --add-check` refuses an older `curbpack.json`. It writes nothing, exits non-zero, and the message says the file must be updated. A format-update command is not decided.
- 2026-12-20 maintainer: a change goes through the object. Assignment and replacing a whole field set `dirty`. Nested in-place mutation of a raw dict is not a change through the object.
- 2026-12-20 maintainer: plan approved. Run GEN-01.
- Task 1 test observation: `Document.save(ask=...)` is the save-dialog seam. The callback receives `recommend_upgrade` and `can_revert`, and returns `upgrade`, `stop_asking`, and `revert`. `Document.reset_save_session()` stands for a later process start. A skipped decline-after-checkbox logs a warning.

## Risks

- A prefix-only reader would reject or mis-version existing pilot files whose `format_version` is not first. The compatibility search is the recorded mitigation.
- Putting `format_version` first changes on-disk bytes. `common/canonical.py` currently recognizes only `dump_text` with sorted keys. The Pack task must update that matcher, or `tests/test_vr00_pack_seal.py` fails and existing seals break.
- Convert-before-validate can accept a dict the current schema would reject, until construction. The safety check must still reject a non-object and a non-integer version.
- Signature verification uses the version digest with `format_version` removed. Adding or moving the key must not break an existing signature.
- Unrelated dirty files stay untouched: `CONTRIBUTING.md`, `docs/development/README.md`, `docs/development/testing.md`, `scripts/ci/pr.py`, `tests/test_ci_pr.py`.

## Tasks

### Task 0 — derive and approve requirements and plan

**Inputs / contracts:** GEN-01 story and EP-23 as amended 2026-12-20; EP-22 pointer; `docs/reference/packs2.md`; current load in `models/pydantic/base.py` and `common/store.py`.
**Change files:** contract pages already updated; `plan/GEN-01.md`.
**Acceptance / stop:** human approval recorded; conflicts resolved. No product code in Task 0.

- [x] Requirements derived from the story, including the 2026-12-20 load path, only-reader rule, and upgrade-on-save.
- [x] Baseline observed. Opening does not ask. Save of an upgraded object asks.
- [x] Maintainer authorized updating the locked FMT-01 save and prompt tests so they follow GEN-01.
- [x] Maintainer authorized updating the locked CC-02 `--add-check` tests so they refuse an older `curbpack.json`.
- [x] Plan approved by the maintainer.

### Task 1 — shared Document load, path, setters, and save dialog

**IMPL-START:** GEN1-R01, GEN1-R02, GEN1-R03, GEN1-R04. Test writer: Grok 4.7. Files: `models/pydantic/legacy_format.py`, `models/pydantic/base.py`, `common/jsonio.py` if needed, the save dialog, `tests/test_gen01_document.py`.
**Files:** `models/pydantic/legacy_format.py`, `models/pydantic/base.py`, `common/jsonio.py` only if a document writer needs a dump that keeps `format_version` first, the save dialog used by `Document.save`, `tests/test_gen01_document.py`. The eight classes do not gain a copy of the search. `PRODUCTION_FORMAT_STEPS` and `apply_format_chain` stay in `common/store.py` so locked `tests/test_fmt01_chain.py` still passes, including `PRODUCTION_FORMAT_STEPS == ((0, 1, upgrade_format_0_to_1),)`. This task does not yet vacuum every caller of Pack or the other classes.
**Test first:** `python3 -m unittest tests.test_gen01_document -v`. Expected RED: `from_file` still reads the whole file before the version is known; the load path is missing after `from_file`; `from_json` keeps a disk path; assignment of an invalid value is accepted; a field change does not set `dirty`; flags or the path appear in `model_dump()`; an unchanged save writes; a dirty upgraded save writes without asking; a successful save leaves `dirty` or `upgraded` true; checkbox plus decline still asks or writes later in the same process; or a document class contains its own search.
**Validation:** `python3 -m unittest tests.test_gen01_document tests.test_fmt01_chain tests.test_arch02_documents -v`.
**Stop if:** the search is copied into a document class; the load path is written to the file; assignment bypasses the setter; a locked FMT-01 chain test must be edited; or locked `tests/test_arch02_documents.py` fails.

- [x] RED observed for the intended behavior.
- [x] When a new test was added: it was reviewed against the story and committed as the lock.
- [x] Code written with locked test paths unchanged.
- [x] One planted fault was caught by the locked test and then reverted.
- [x] Minimal implementation and GREEN verified.
- [x] Relevant regressions and code review complete.
- [x] Checkpoint saved and the green commit created.

### Task 2 — Pack

**Requirements:** GEN1-R01, GEN1-R02, GEN1-R03, GEN1-R04
**Files:** `models/pydantic/pack.py`; every production read and write of `pack.json`, including `read_pack`, `load_pack`, `save_pack`, `studio/pack/documents_model.py`, `studio/pack/impl/editing.py` seal write, `studio/check/check_model.py`, `studio/pack/impl/workspace.py`, and `studio/format_prompt.py` Pack Convert; `common/canonical.py` so pack.json is hashed as canonical JSON and every other file is hashed as its saved bytes; `tests/test_gen01_pack.py`. Find remaining `pack.json` readers and writers before editing.
**Test first:** `python3 -m unittest tests.test_gen01_pack -v`. Expected RED: a production Pack read still bypasses `Pack`; a Pack edit or save still starts from `load_pack()` dict; opening an older `pack.json` asks or writes; an unchanged Pack save writes; a dirty upgraded Pack save writes without asking; seal writes a file other than `pack.json`; `format_version` is not first; a prefix-first Pack file changes the pack directory digest; or a Pack writer still writes the file itself.
**Validation:** Task 1 tests plus `python3 -m unittest tests.test_gen01_pack tests.test_fmt01_load tests.test_fmt01_prompt tests.test_vr00_pack_seal tests.test_arch02_read_pack -v`.
**Stop if:** a production `pack.json` read or write still bypasses `Pack`; opening still asks; an unchanged save writes; or the next class is started before this commit. Locked FMT-01 Pack rows that still save after load with no edit, or still ask on open, are updated in this task under the 2026-12-20 authorization.

- [x] RED observed for the intended behavior.
- [x] When a new test was added: it was reviewed against the story and committed as the lock.
- [x] Code written with locked test paths unchanged.
- [x] One planted fault was caught by the locked test and then reverted.
- [x] Minimal implementation and GREEN verified.
- [x] Relevant regressions and code review complete.
- [x] Checkpoint saved and the green commit created.

### Task 3 — Requirement

**Requirements:** GEN1-R01, GEN1-R02, GEN1-R03, GEN1-R04
**Files:** `models/pydantic/requirement.py`; every production read and write of a Requirement file, including `read_requirement`, `load_requirement`, `save_requirement`, `save_working_requirement`, and `studio/format_prompt.py` Requirement Convert; `tests/test_gen01_requirement.py`. Find remaining Requirement readers and writers before editing.
**Test first:** `python3 -m unittest tests.test_gen01_requirement -v`. Expected RED: a production Requirement read still bypasses `Requirement`; a Requirement edit or save still starts from `load_requirement()` dict; opening an older Requirement asks or writes; `save_working_requirement` still keeps `format_version` absent; a dirty Requirement save writes an older format; or a Requirement writer still writes the file itself.
**Validation:** earlier GEN-01 tests plus `python3 -m unittest tests.test_gen01_requirement tests.test_fmt01_load tests.test_fmt01_prompt tests.test_vr00_pack_seal -v`.
**Stop if:** a production Requirement read or write still bypasses `Requirement`; a save writes an older format; an unchanged save writes; or the next class is started before this commit. Locked FMT-01 Requirement rows that still save after load with no edit, keep an older format, or ask on open, are updated in this task under the 2026-12-20 authorization.

- [x] RED observed for the intended behavior.
- [x] When a new test was added: it was reviewed against the story and committed as the lock.
- [x] Code written with locked test paths unchanged.
- [x] One planted fault was caught by the locked test and then reverted.
- [x] Minimal implementation and GREEN verified.
- [x] Relevant regressions and code review complete.
- [x] Checkpoint saved and the green commit created.

### Task 4 — Claim

**Requirements:** GEN1-R01, GEN1-R02, GEN1-R03, GEN1-R04
**Files:** `models/pydantic/claim.py`; every production read and write of a Claim file, including `read_claim`, `load_claim`, `save_claim`, `write_claim`, Claim snapshot rollback, and `studio/format_prompt.py` Claim Convert; `tests/test_gen01_claim.py`. Find remaining Claim readers and writers before editing. `upgrade_stored_claim` still runs after the version is known and before convert.
**Test first:** `python3 -m unittest tests.test_gen01_claim -v`. Expected RED: a production Claim read still bypasses `Claim`; a Claim edit or save still starts from `load_claim()` dict; opening an older Claim asks or writes; `write_claim` still keeps `format_version` absent; rollback still writes the snapshot itself; or a Claim writer still writes the file itself.
**Validation:** earlier GEN-01 tests plus `python3 -m unittest tests.test_gen01_claim tests.test_fmt01_load tests.test_fmt01_prompt tests.test_arch02_claim -v`.
**Stop if:** a production Claim read or write still bypasses `Claim`; a save writes an older format; an unchanged save writes; or the next class is started before this commit. Locked FMT-01 Claim rows that still save after load with no edit, or still ask on open, are updated in this task under the 2026-12-20 authorization.

- [ ] RED observed for the intended behavior.
- [ ] When a new test was added: it was reviewed against the story and committed as the lock.
- [ ] Code written with locked test paths unchanged.
- [ ] One planted fault was caught by the locked test and then reverted.
- [ ] Minimal implementation and GREEN verified.
- [ ] Relevant regressions and code review complete.
- [ ] Checkpoint saved and the green commit created.

### Task 5 — CurbpackConfig

**Requirements:** GEN1-R01, GEN1-R02, GEN1-R03, GEN1-R04
**Files:** `models/pydantic/curbpack.py`; every production read and write of `curbpack.json`, including `read_curbpack`, `load_curbpack`, `save_curbpack`, `studio/pack/documents_model.py`, `app/server.py`, `app/project_selector.py`, `discovery/door.py`, `checks/schema.py`, `checks/run.py`, `studio/check/check_model.py`, `studio/claim/discover_model.py`, `claims/ui/http.py`, `app/review_model.py`, `studio/review/resolve.py`, and `studio/format_prompt.py` curbpack Convert; `tests/test_gen01_curbpack.py`. Find remaining `curbpack.json` readers and writers before editing.
**Test first:** `python3 -m unittest tests.test_gen01_curbpack -v`. Expected RED: a production `curbpack.json` read still bypasses `CurbpackConfig`; a curbpack edit or save still starts from `load_curbpack()` dict; opening an older `curbpack.json` asks or writes; a writer still writes `curbpack.json` itself; `checks/schema.py` still leaves `format_version` absent on a dirty save; or `--add-check` still rewrites an older `curbpack.json`.
**Validation:** earlier GEN-01 tests plus `python3 -m unittest tests.test_gen01_curbpack tests.test_fmt01_load tests.test_fmt01_prompt tests.test_cc02_check_configs -v`.
**Stop if:** a production `curbpack.json` read or write still bypasses `CurbpackConfig`; `--add-check` writes an older `curbpack.json`; an unchanged save writes; or the next class is started before this commit. Locked FMT-01 curbpack rows and locked CC-02 `--add-check` tests that still expect a rewrite of an unversioned `curbpack.json` are updated in this task under the 2026-12-20 authorization.

- [ ] RED observed for the intended behavior.
- [ ] When a new test was added: it was reviewed against the story and committed as the lock.
- [ ] Code written with locked test paths unchanged.
- [ ] One planted fault was caught by the locked test and then reverted.
- [ ] Minimal implementation and GREEN verified.
- [ ] Relevant regressions and code review complete.
- [ ] Checkpoint saved and the green commit created.

### Task 6 — RunResult

**Requirements:** GEN1-R01, GEN1-R02, GEN1-R03, GEN1-R04
**Files:** `models/pydantic/run_result.py`; every production read and write of a run-result file, including `read_run_result`, `save_run_result`; `tests/test_gen01_run_result.py`. Find remaining run-result readers and writers before editing. The run-files sidecar stays out of this story.
**Test first:** `python3 -m unittest tests.test_gen01_run_result -v`. Expected RED: a production run-result read still bypasses `RunResult`; opening an older run result asks or writes; a run-result save does not write `format_version` first; or a writer still writes the file itself.
**Validation:** earlier GEN-01 tests plus `python3 -m unittest tests.test_gen01_run_result tests.test_fmt01_load tests.test_arch02_run_result -v`.
**Stop if:** a production run-result read or write still bypasses `RunResult`; or the next class is started before this commit.

- [ ] RED observed for the intended behavior.
- [ ] When a new test was added: it was reviewed against the story and committed as the lock.
- [ ] Code written with locked test paths unchanged.
- [ ] One planted fault was caught by the locked test and then reverted.
- [ ] Minimal implementation and GREEN verified.
- [ ] Relevant regressions and code review complete.
- [ ] Checkpoint saved and the green commit created.

### Task 7 — ReviewItems

**Requirements:** GEN1-R01, GEN1-R02, GEN1-R03, GEN1-R04
**Files:** `models/pydantic/review_items.py`; every production read and write of `review_items.json` and sealed `review-report_*.items.json`, including `read_review_items`, `save_review_items`, `write_items`, `studio/review/impl/decision.py`, and `studio/format_prompt.py` review-items Convert; `tests/test_gen01_review_items.py`. Find remaining review-items readers and writers before editing.
**Test first:** `python3 -m unittest tests.test_gen01_review_items -v`. Expected RED: a production review-items read still bypasses `ReviewItems`; opening an older items file asks or writes; `write_items` still keeps `format_version` absent; Review Sign still writes `review-report_*.items.json` itself; or a writer still writes the file itself.
**Validation:** earlier GEN-01 tests plus `python3 -m unittest tests.test_gen01_review_items tests.test_fmt01_load tests.test_fmt01_prompt -v`.
**Stop if:** a production review-items read or write still bypasses `ReviewItems`; or the next class is started before this commit.

- [ ] RED observed for the intended behavior.
- [ ] When a new test was added: it was reviewed against the story and committed as the lock.
- [ ] Code written with locked test paths unchanged.
- [ ] One planted fault was caught by the locked test and then reverted.
- [ ] Minimal implementation and GREEN verified.
- [ ] Relevant regressions and code review complete.
- [ ] Checkpoint saved and the green commit created.

### Task 8 — ReviewReport

**Requirements:** GEN1-R01, GEN1-R02, GEN1-R03, GEN1-R04
**Files:** `models/pydantic/review_report.py`; every production read and write of a review-report file, including `read_review_report` and `write_report`; `tests/test_gen01_review_report.py`. Find remaining review-report readers and writers before editing.
**Test first:** `python3 -m unittest tests.test_gen01_review_report -v`. Expected RED: a production review-report read still bypasses `ReviewReport`; a save does not write `format_version` first; Review Sign does not save the sealed items snapshot through `ReviewItems`; or a writer still writes the file itself.
**Validation:** earlier GEN-01 tests plus `python3 -m unittest tests.test_gen01_review_report tests.test_fmt01_load tests.test_arch02_remaining_docs -v`.
**Stop if:** a production review-report read or write still bypasses `ReviewReport`; or the next class is started before this commit.

- [ ] RED observed for the intended behavior.
- [ ] When a new test was added: it was reviewed against the story and committed as the lock.
- [ ] Code written with locked test paths unchanged.
- [ ] One planted fault was caught by the locked test and then reverted.
- [ ] Minimal implementation and GREEN verified.
- [ ] Relevant regressions and code review complete.
- [ ] Checkpoint saved and the green commit created.

### Task 9 — RemedyReport

**Requirements:** GEN1-R01, GEN1-R02, GEN1-R03, GEN1-R04
**Files:** `models/pydantic/remedy_report.py`; every production read and write of a remedy-report file, including `read_remedy_report` and `save_remedy_report`; `tests/test_gen01_remedy_report.py`. Find remaining remedy-report readers and writers before editing.
**Test first:** `python3 -m unittest tests.test_gen01_remedy_report -v`. Expected RED: a production remedy-report read still bypasses `RemedyReport`; a save does not write `format_version` first; or a writer still writes the file itself.
**Validation:** earlier GEN-01 tests plus `python3 -m unittest tests.test_gen01_remedy_report tests.test_fmt01_load tests.test_fmt01_chain tests.test_fmt01_prompt tests.test_vr00_pack_seal tests.test_vr00_signature -v`. Then `make test`.
**Stop if:** a production remedy-report read or write still bypasses `RemedyReport`; a named writer still writes the file; a flag or the load path is written to the file; or a save writes an older format. Locked FMT-01 save and prompt tests that still expect an old-format write, an ask on open, or Convert writing on open, are updated under the 2026-12-20 authorization.

- [ ] RED observed for the intended behavior.
- [ ] When a new test was added: it was reviewed against the story and committed as the lock.
- [ ] Code written with locked test paths unchanged.
- [ ] One planted fault was caught by the locked test and then reverted.
- [ ] Minimal implementation and GREEN verified.
- [ ] Relevant regressions and code review complete.
- [ ] Checkpoint saved and the green commit created.

## Work log

- **2026-12-20 / Task 0:** Maintainer authorized the temporary compatibility search and the contract pages were updated. Baseline `python3 -m unittest tests.test_fmt01_load tests.test_fmt01_chain -v` — Ran 23 tests in 0.165s, OK. No product code. No implementation tests.
- **2026-12-20 / Task 0 review:** Independent plan review found blocking Issues: production readers bypass `Document.from_file`; prefix read order was unstated; Task 3 omitted writers and `common/canonical.py`; GEN1-R03 conflicts with locked FMT-01 saves. Plan updated. FMT-01 conflict left OPEN. Plan status BLOCKED.
- **2026-12-20 / Task 0 re-review:** Second review still found the OPEN FMT-01 save conflict, two omitted writers (`app/project_selector.py`, `studio/review/impl/decision.py`), and an unstated Task 2 rule that production load leaves `PRODUCTION_FORMAT_STEPS` in place for the locked chain test. Those plan gaps were fixed. The FMT-01 conflict remains OPEN. `python3 scripts/check_story_plan.py GEN-01 --phase draft` — OK.
- **2026-12-20 / Task 0 maintainer flags:** Maintainer locked in-memory `upgraded` and `dirty`, signature kept until a dirty object is saved, and save-time warning or upgrade offer. Contract pages updated. A normal save that keeps an older format still leaves `format_version` absent. Plan status DRAFT. No product code.
- **2026-12-20 / Task 0 save rule:** Maintainer replaced the warning and upgrade-offer save path. Save writes the newest format only when `dirty` and `upgraded` are both true. Otherwise save does not write. Contract pages and this plan updated. No product code.
- **2026-12-20 / Task 0 review after save rule:** Independent plan review found blocking Issues: GEN1-R04 conflicts with locked FMT-01 saves in `tests/test_fmt01_load.py` and `tests/test_fmt01_prompt.py`; dict writers have no recorded way to keep `dirty` and `upgraded`; create and seal writes are not covered by the two-flag rule. Those findings need a maintainer decision. Plan status BLOCKED. `python3 scripts/check_story_plan.py GEN-01 --phase draft` was OK before this status change.
- **2026-12-20 / Task 0 create and seal:** Maintainer said create starts dirty and not upgraded, seal sets dirty, convert sets upgraded, nothing is saved in an older format, and a dirty change is saved as the newest format or given up. A dirty signed object must be signed again. Callers keep the loaded class instance until save. Contract pages updated. Locked FMT-01 save tests still need authorization before they can change. Plan status BLOCKED. No product code.
- **2026-12-20 / Task 0 FMT-01 tests:** Maintainer authorized updating the locked FMT-01 save tests so they follow GEN-01. Plan status DRAFT. `python3 scripts/check_story_plan.py GEN-01 --phase draft` — OK. No product code.
- **2026-12-20 / Task 0 delayed review:** A delayed review still described the earlier two-flag save rule. That rule was replaced: create is dirty, seal sets dirty, dirty save writes the newest format, and locked FMT-01 save tests may be updated. Task 1 RED no longer uses the already-rejected newer-version case. Plan status remains DRAFT. No product code.
- **2026-12-20 / Task 0 object, path, and save ask:** Maintainer said the loaded object is kept, changes go through setters, the load path stays on the object and save writes to that path, opening does not ask, a save of an upgraded object asks, a session checkbox may stop asking, the class is the only reader and writer, and work proceeds one class at a time. Contract pages and this plan updated. No product code.
- **2026-12-20 / Task 0 review after object rule:** Independent plan review found blocking Issues: changing `load_*` to stop returning dicts would break locked ARCH-02 tests; `read_*` must keep the current tuple; Task 1 omitted locked `tests/test_arch02_documents.py`; seal and headless writes have no recorded answer to the upgrade ask. The first three were fixed in the plan. The headless ask stays OPEN. Plan status BLOCKED. `python3 scripts/check_story_plan.py GEN-01 --phase draft` — OK. No product code.
- **2026-12-20 / Task 0 save ask decided:** Maintainer said a save of an upgraded object asks, the session checkbox means the session asks only once and then updates for the rest of the session, and there is no separate headless save rule. A curbcheck run writes a new run-result. Plan status DRAFT. `python3 scripts/check_story_plan.py GEN-01 --phase draft` — OK. No product code.
- **2026-12-20 / Task 0 add-check refuses older file:** Maintainer said `--add-check` refuses an older `curbpack.json`. Contract pages and this plan updated. Locked `tests/test_cc02_check_configs.py` still expects that rewrite of an unversioned file. Plan status BLOCKED until those tests may be updated. No product code.
- **2026-12-20 / Task 0 CC-02 tests:** Maintainer authorized updating the locked CC-02 `--add-check` tests so they follow GEN-01. Those tests are updated in the CurbpackConfig step, after plan approval. Plan status DRAFT. No product code.
- **2026-12-20 / Task 0 save, path, seal, process, revert:** Maintainer said without a change there is no save; the caller that writes to disk gives the path; `documents_model.py` is not a second document model; seal saves only the seal file in the newest format and touches no other file; the session is the Studio process; decline may ask to revert from the load path; a diff view is later. Contract pages and this plan updated. Plan status DRAFT. No product code.
- **2026-12-20 / Task 0 revert, flags, checkbox decline:** Maintainer said revert is offered only when the object has a load path, otherwise the in-memory object is left as it is; a successful save sets `dirty` and `upgraded` false; checkbox plus decline declines later dirty upgraded saves in that process without asking and logs a warning. Contract pages and this plan updated. Plan status DRAFT. No product code.
- **2026-12-20 / Task 0 signed change:** Maintainer said a signed object cannot stay signed after a change. Change removes `signed`. Contract pages and this plan updated. Plan status DRAFT. No product code.
- **2026-12-20 / Task 0 seal files:** Maintainer accepted that seal saves every document that receives a seal in that action. Review Sign keeps today's lock write on `review_items.json`. Retire-sign still updates the named Claim files. Contract pages and this plan updated. Plan status DRAFT. No product code.
- **2026-12-20 / Task 0 approved:** Maintainer said nested change was already solved by the object rule and to run. Plan status APPROVED. `python3 scripts/check_story_plan.py GEN-01 --phase ready` — OK. No product code.
- **2026-12-20 / Task 1 IMPL-START:** GEN1-R01–R04. Test writer: Grok 4.7. `python3 -m unittest tests.test_gen01_document -v` — Ran 25 tests in 0.025s, FAILED (failures=2, errors=17). Failures: truncated prefix `ModelError not raised`; `legacy_format.py` missing. Errors: missing `upgraded`, `dirty`, `load_path`, or `save`. That is the missing Document behavior. Guards already present: 1 MiB refuse, newer version reject, non-integer reject, stored 0 reject.
- **2026-12-20 / Task 1 lock:** `8ef17a476cf03a158fa7972ce0a0184b0233a597` locked `tests/test_gen01_document.py`.
- **2026-12-20 / Task 1 observation correction:** `read_pack_seal` returns `verifiable`, not `status`. The locked assertion `reading.get("status") == "valid"` could not observe a successful pack seal. Story criterion unchanged: a signed converted document stays signed while dirty is false. Correction: `self.assertTrue(reading.get("verifiable"))`. Corrected test passed: `python3 -m unittest tests.test_gen01_document.Gen01DocumentTest.test_signed_converted_pack_still_verifies -v` — Ran 1 test, OK. Negative control: `from_file` wrote `{}` after load; same command FAILED: `AssertionError: b'{}' != b'{\n  "id": "pack",\n  "name": "pack",\n  "[250 chars]n}\n'`. Implementation restored. Full suite: `python3 -m unittest tests.test_gen01_document -v` — Ran 25 tests in 0.031s, OK. Replacement lock `bb44d0a0e2065ef47bdc43751890fe3eb3a50709`.
- **2026-12-20 / Task 1 GREEN:** Code writer: Grok 4.7. Files: `models/pydantic/base.py`, `models/pydantic/legacy_format.py`, `common/jsonio.py`, `models/pydantic/claim.py`, `models/pydantic/requirement.py`, `models/pydantic/review_items.py`, `models/pydantic/remedy_report.py`. `is_signed()` treats a missing or null `signed` as unsigned. Review fixes kept in scope: extra-allow PrivateAttr writes, prefix key detection, nested dump order, `_load` flags, extra-allow revert, omit null `signed` from dump. A prefix that names `format_version` and does not yield the integer inside 32 bytes is rejected, matching GEN1-R01 and the locked truncated-prefix test. Compact `{"items": [], "format_version": 1}` is that same shape and is rejected. Production `read_*` / `save_*` stay for later class tasks. `python3 -m unittest tests.test_gen01_document tests.test_fmt01_chain tests.test_arch02_documents -v` — Ran 35 tests in 0.087s, OK.
- **2026-12-20 / Task 1 planted fault:** `_construct_current` set `_upgraded` false after convert. `python3 -m unittest tests.test_gen01_document.Gen01DocumentTest.test_absent_format_version_is_version_0_and_sets_upgraded -v` — FAIL: `AssertionError: False is not true`. Restored. Validation suite then OK.
- **2026-12-20 / Task 1 review:** Independent reviews found extra-allow path loss, substring prefix match, `_load` dirty/upgraded, nested dump order, checkbox revert, dump of underscore extras, prefix value `"format_version"`, extra-allow revert leftovers, and dump of `signed: null`. Those were fixed in the shared Document path. Remaining review notes are later class tasks: vacuum `read_*`/`save_*`, Claim `upgrade_stored_claim` on `from_file`, Studio dialog wiring, and the locked 32-byte truncated-prefix reject. No contract change.
- **2026-12-20 / Task 1 green commit:** `e02ececdbedaeba3af8ff1d9cbc4c3bc655979d6`. `python3 scripts/check_story_plan.py GEN-01 --phase checkpoint` — OK.
- **2026-12-20 / Task 2 IMPL-START:** GEN1-R01–R04 for Pack. Test writer: Grok 4.7. Production `pack.json` reads still include `read_pack` via `read_json`, `documents_model.py`, `check_model.py`, `workspace.py`, and `app/server.py`. Writers still include `save_pack`, `documents_model.py`, seal `write_json`, and Pack Convert.
- **2026-12-20 / Task 2 RED:** `python3 -m unittest tests.test_gen01_pack -v` — Ran 17 tests in 3.148s, FAILED (failures=16). Failures: `read_pack` keeps no load path; `read_pack` still accepts a truncated `format_version` prefix; Pack Sources still shows Convert and still lists a Pack-rejected `pack.json`; Pack Editor still lists a Pack-rejected `pack.json`; Check still reads a Pack-rejected `pack.json`; export still copies a Pack-rejected `pack.json`; create still writes without `format_version` first; update still writes without asking; unchanged `save_pack` writes; dirty upgraded `save_pack` and seal write without asking; prefix-first Requirement bytes change the pack directory digest. `test_accepted_pack_save_writes_format_version_first` already passed through Task 1 `Pack.save`. That is the missing Pack behavior.
- **2026-12-20 / Task 2 test review:** Independent reviews required production-path observations, Pack Editor coverage, truncated-prefix fixtures, create that actually writes, seal decline, and `read_pack` prefix/search cases. Those were fixed in the test. Last review: Ready to lock. Minor notes: rejected-file pages accept either a rendered page or a Pack rejection; revert and checkbox stay on the Task 1 Document tests.
- **2026-12-20 / Task 2 lock:** 5ed0012cfccd22739935526d1b4c7b596acf2942. Locked tests tests/test_gen01_pack.py.
- **2026-12-20 / Task 2 GREEN attempt:** Pack readers and writers moved onto Pack. Update no longer writes source null. python3 -m unittest tests.test_gen01_pack -v — Ran 17 tests, OK. python3 -m unittest tests.test_gen01_pack tests.test_gen01_document tests.test_fmt01_load tests.test_fmt01_prompt tests.test_vr00_pack_seal tests.test_arch02_read_pack -v — FAILED (failures=1): test_adding_format_version_to_an_unversioned_pack_keeps_the_seal. Seal of that unversioned pack.json asks; with no ask callback Pack.save does not write; read_pack_seal is not verifiable. Other vr00, vl00, vl01, vl02, m1, and e2e seal tests use save_pack first, so those packs are version 1 and seal does not ask. Copied docs/reference/test-packs/cra-baseline without save_pack stays unsigned after seal_pack_directory when the process ask is unset. Plan status BLOCKED. No Task 2 green commit.
- **2026-12-21 / digest contract:** Maintainer decided format_version is part of the version digest and the pack directory digest. signed.signature stays out of its own digest. common/canonical.py no longer strips the key. packs2.md and the tests that required the old exception were updated. The locked tests/test_gen01_pack.py assertion that prefix-first Requirement bytes keep the directory digest was changed with that decision. python3 -m unittest tests.test_vr00_pack_seal tests.test_vr00_signature tests.test_gen01_pack tests.test_gen01_document — those digest and Pack tests passed, including an unchanged signed version-0 pack. A wider run of fmt01, vl00–vl02, m1, and review deviations then failed where an object digest is taken from the loaded object: read_requirement and compile see format_version that the saved digest did not cover. Pack directory seals of unchanged files still verify. No commit.
- **2026-12-21 / Task 2 replacement lock:** EP-23 now says a stored format_version is part of the version digest of the saved representation. A saved file that lacks the key is hashed as saved. The locked assertion that prefix-first Requirement bytes keep the directory digest contradicted that decision. Story criteria are unchanged. The corrected test keeps pack.json key order on one digest and shows that different saved Requirement bytes change the directory digest. python3 -m unittest tests.test_gen01_pack.Gen01PackTest.test_prefix_first_requirement_bytes_change_the_directory_digest -v — Ran 1 test, OK. Negative control: non-pack files were hashed as canonical JSON. Same command FAILED: AssertionError 'aad94fd9049c79c10d744102bb9aeb6bd6262d0fe3641d3266e0670e6321356a' == 'aad94fd9049c79c10d744102bb9aeb6bd6262d0fe3641d3266e0670e6321356a'. Raw-byte hashing restored. tests/test_fmt01_load.py test_an_older_review_matches_its_run_and_compile_leaves_nested_copies_unstamped expected a claim with format_version added to still match the run digest. That contradicts the same decision. The test now expects compile to refuse that claim and to leave the saved files unchanged. That fmt01 file is not part of this lock.
- **2026-12-21 / Task 2 review:** First review found Studio Pack update of an older pack.json reported saved and wrote nothing, because production never answered the upgrade ask. Studio now asks on Pack Sources and writes only after accept. tests/test_requirements_ui.py posted that update with no answer; the fixture pack has no format_version, so the post now answers the ask. outputs.md digest sentences that still removed format_version were aligned with packs2. Export lets a Pack ModelError keep its own reason. Second review still named Requirement and Claim digest failures. Those are Task 3 and Task 4, not a Pack bypass. save_pack still returns the path when a declined upgraded save does not write, because the locked decline test calls save_pack and requires the file to stay. Demo seal of a pack written by save_pack is version 1 and still seals. An older pack seal with no answer does not write.
- **2026-12-21 / Task 2 validation:** python3 -m unittest tests.test_gen01_pack tests.test_gen01_document tests.test_fmt01_load tests.test_fmt01_prompt tests.test_vr00_pack_seal tests.test_arch02_read_pack -v — Ran 81 tests in 9.247s, OK. python3 -m unittest tests.test_requirements_ui.RepoPackSectionsTest.test_pack_row_shows_url_or_manual_content_and_edit_saves_pack_info tests.test_requirement_demo_seal -v — OK. Wider failures left for later tasks: python3 -m unittest tests.test_vl02_exchange tests.test_e2e_annex_vii tests.test_review_deviations -v — FAILED failures=2 errors=1.
- **2026-12-21 / Task 2 green commit:** fca278ffcb7b23b7a3ae8ea91d4f574a84609393. python3 scripts/check_story_plan.py GEN-01 --phase checkpoint — OK.
- **2026-12-21 / Task 3 IMPL-START:** GEN1-R01–R04 for Requirement. Test writer: Grok 4.7. Production Requirement reads still include `read_requirement` via `read_json` then `Requirement._load`, `load_pack_directory`, the Requirement editor `read_json` digest and signature, and `studio/format_prompt.py`. Writers still include `save_requirement`, `save_working_requirement` (older files keep `format_version` absent), Requirement Convert, and `studio/pack/impl/workspace.py`. Opening an older Requirement still shows Convert.
- **2026-12-21 / Task 3 RED:** `python3 -m unittest tests.test_gen01_requirement -v` — Ran 14 tests in 2.129s, FAILED (failures=12). Failures: create still writes without `format_version` first; `read_requirement` keeps no load path; truncated prefix is accepted; sorted version-1 file keeps no load path; opening still shows Convert; the editor still loads a Requirement-rejected file; dirty upgraded `save_requirement` writes without asking; `save_working_requirement` writes without asking; unchanged `save_requirement` writes; editor save writes without asking. `test_accepted_requirement_save_writes_format_version_first` already passed through Task 1 `Requirement.save`. `test_signed_converted_requirement_still_verifies` already passed because the editor hashes the saved file. That is the missing Requirement behavior.
- **2026-12-21 / Task 3 test review:** First review required the signed converted case to observe the editor `data-signature="valid"` and required POST errors not to be swallowed. Those observations were added. `python3 -m unittest tests.test_gen01_requirement -v` — Ran 14 tests in 2.104s, FAILED (failures=12). Same missing Requirement behavior. Second review: Ready to lock. Minor notes: search fixture is insertion order rather than sorted keys; rejected editor requires the substring `format_version`; unchanged save compares bytes.
- **2026-12-21 / Task 3 lock:** `15ef35506b217c8225495cbcf38e7b8666bf1e84`. Locked `tests/test_gen01_requirement.py`.
- **2026-12-21 / Task 3 GREEN:** Requirement is the reader and writer. `load_requirement` validates through `Requirement.from_file` and returns `Requirement.saved_object`, so a digest or signature of the loaded dict matches the saved file, including a version-0 file that lacks `format_version`. Opening does not ask or write. Unchanged save does not write. Dirty upgraded save asks. `publish_requirement` and `approve_working_copy` stamp `format_version` 1 before `sign_object`. `sign_object` itself does not stamp, because the locked signed-converted test writes a version-0 signed file. A content change does not restore the previous `signed` block. Studio editor, sign, demo, Compare, Consolidate, and extract review ask before an older Requirement is saved, honor a process-wide decline, and do not report Saved or Published when the file was not written. Compare field lists ignore stored `format_version`.
- **2026-12-21 / Task 3 traceable test updates:** Locked FMT-01 Requirement rows follow GEN-01 under the 2026-12-20 authorization. `tests/test_vl02_exchange.py` and `tests/test_requirements_export.py` include `format_version` 1 before sign-then-save, because save now writes the key and would otherwise invalidate a signature made without it. `tests/test_m1_requirement.py` expects `format_version` 1 after save. `tests/test_requirements_ui.py` posts `upgrade=1` for an older Requirement save. Compare and consolidate tests hash the saved or loaded Requirement after `save_requirement`. `tests/test_vl03_compare_form.py` hashes `load_requirement` of the saved files. Locked `tests/test_gen01_requirement.py` is unchanged versus `15ef35506b217c8225495cbcf38e7b8666bf1e84`.
- **2026-12-21 / Task 3 planted fault:** `read_requirement` cleared `_load_path` after `Requirement.from_file`. `python3 -m unittest tests.test_gen01_requirement.Gen01RequirementTest.test_read_requirement_loads_through_requirement_and_keeps_the_path -v` — FAIL: `AssertionError: None != PosixPath(...)`. Restored. `python3 -m unittest tests.test_gen01_requirement -v` — Ran 14 tests in 2.215s, OK.
- **2026-12-21 / Task 3 review:** Earlier reviews required saved-file digests, refusal when an older dirty upgraded save did not write, Studio ask on Compare/Consolidate/demo, session-decline without a second ask, demo decline without a false Saved/Published report, ask payload kept on the POST response, and no restore of a stale `signed` block after a content change. Those were fixed in scope. Final review: Ready to merge Yes. Minor leftovers: Requirement copies Document load so `published=` can reach `_shape`; `read_requirement` infers stored version from `upgraded`; ownership create-saves newest format after unlinking the copied files; `save_requirement` still returns the path when a declined upgraded save does not write, same as Task 2 `save_pack`.
- **2026-12-21 / Task 3 validation:** `python3 -m unittest tests.test_gen01_requirement tests.test_gen01_pack tests.test_gen01_document tests.test_fmt01_load tests.test_fmt01_prompt tests.test_vr00_pack_seal tests.test_arch02_remaining_docs` — Ran 96 tests in 10.654s, OK. `python3 -m unittest tests.test_vl03_compare_form tests.test_requirements_compare tests.test_requirements_compare_apply tests.test_requirements_consolidate tests.test_requirements_consolidate_apply tests.test_requirement_demo_post tests.test_requirement_demo_seal tests.test_requirements_ui tests.test_m1_requirement tests.test_vl02_exchange tests.test_requirements_export tests.test_requirements_publish` — OK when m1 runs alone or after those modules without `tests.test_requirements_publish`. `python3 -m unittest tests.test_e2e_annex_vii tests.test_rev03_review tests.test_review_deviations tests.test_vl04_claim_binding tests.test_requirements_compare.CompareCopiesTest.test_changed_hint_and_source_args_are_listed -v` — Ran 63 tests in 22.547s, FAILED (failures=2, errors=9). The compare field-list test passed. Remaining failures are Claim digest mismatches for Task 4. `tests.test_m1_requirement.ExtractRequirementTest.test_annex_vii_point_3_is_an_unsigned_draft` fails after `tests.test_requirements_publish` because that test mutates the shared extract hints; isolated m1 passes.
