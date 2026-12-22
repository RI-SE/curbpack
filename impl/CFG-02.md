# CFG-02 — curbpack.json has one class

## Summary

- **Story:** `docs/agile/epics/done/22-config-classes/stories/done/CFG-02-curbpack-config-owns-its-file.md`
- **Goal:** `curbpack.json` is the root of the open product repository. Studio and curbcheck read packs, directory paths, namespace, and requirement selection through `CurbpackConfig`. Saves write through that class. The unused `_claim_requirement_catalog` pointer preference is gone, together with the helpers that exist only to serve it. A claim list for the open repository comes from `CurbpackConfig`.
- **Scope / exclusions:** CFG-02 only. GEN-01 already made `CurbpackConfig` the reader and writer of `curbpack.json`, including load convert and upgrade-on-save. CFG-01 and CFG-03 are done. CLN-03 and CLN-04 are later. Do not change `Document` versioning, Pack format version 2, or `CurbpackConfig.VERSION`. No new config key. No Packs v2 field. `selection.json` stays until CLN-08. Pack Editor working-copy selection, `_pack_directory_for_check`, and `_selected_requirement` still read `selection.json` for a working copy; that is CLN-08, not a substitute for `curbpack.json` packs, directory paths, namespace, or requirement selection. Living pages already name the class.
- **Baseline:** `.venv/bin/python -m unittest tests.test_gen01_curbpack tests.test_sys03_door -q` — Ran 43 tests in 11.004s, OK. Observed 2026-12-22 on `dc7b00a8fca3e804666c8b425bf077022156d20f`. `hasattr(app.server, "_claim_requirement_catalog")` is true. `_selected_requirement_ids` and `_requirement_lookup` call that function and have no other production caller. `_selected_pack_requirements` is called only by the catalog and is the only `app/server.py` caller of `ensure_default_selection`. `_curbpack_pack_requirements` is called only by the catalog. `_claims_lookup` already reads `curbpack.json` through `load_curbpack`. The Claims page lists requirement ids from that lookup.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | DONE |
| Approved by | Maintainer 2026-12-22: plan and implement CFG-02 on `DanielFl/config-classes`. Reuse `CurbpackConfig` and GEN-01. Do not change versioning. Continue without a further approval stop unless a design decision is missing. |
| Current task | Task 2 — The unused pointer preference is gone |
| Last completed task | Task 2 — The unused pointer preference is gone |
| Last verified tests | `.venv/bin/python -m unittest tests.test_cfg02_curbpack_config tests.test_gen01_curbpack tests.test_sys03_door -v` — Ran 48 tests in 13.004s, OK. `make test` — Summary: 1151 PASS, 0 FAIL |
| Last checkpoint commit | 2d35a5ac96b8838f948a2683b30f29f497d3a90a |
| RED commit | 1039e3c69c444b8bdb2fff22aca328cf16d7bcbe |
| Locked tests | tests/test_cfg02_curbpack_config.py |
| Test model | Grok 4.7 |
| Code model | Grok 4.7 |
| Planted fault | Restored `_claim_requirement_catalog` as a stub returning `[]`. `.venv/bin/python -m unittest tests.test_cfg02_curbpack_config.Cfg02ClaimListTest -v` — Ran 1 test, FAILED. `AssertionError: True is not false`. Restored the deletion. |
| Requirements | CFG2-R01, CFG2-R02, CFG2-R03 on the story. No docs/req document. |
| Packs v2 | `docs/reference/packs2.md` §2.3. `curbpack.json` stays format version 1. This story adds no field. |
| Blockers | None |
| **Exact next action** | No further implementation step remains. CFG-02 is done. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| CFG2-R01 | CFG-02 Studio and curbcheck read packs, directory paths, namespace, and requirement selection through `CurbpackConfig`; no user-home overlay; no page reads a workspace pointer in place of this file | `tests/test_cfg02_curbpack_config.py` plus existing `tests/test_gen01_curbpack.py` | VERIFIED already present |
| CFG2-R02 | CFG-02 `CurbpackConfig` writes `curbpack.json`; load upgrades; save writes the current format; `app/server.py`, `discovery/door.py`, and the pack editor do not write the file themselves | `tests/test_cfg02_curbpack_config.py` plus existing `tests/test_gen01_curbpack.py` | VERIFIED already present |
| CFG2-R03 | CFG-02 `_claim_requirement_catalog` is gone; a claim list for the open repository comes from `CurbpackConfig`; living pages still name the class | `tests/test_cfg02_curbpack_config.py` | VERIFIED |

## Current behavior

GEN-01 already routes production `curbpack.json` reads through `read_curbpack` / `load_curbpack`, which call `CurbpackConfig.from_file`. Writes go through `save_curbpack`, which calls `CurbpackConfig.write_mapping`. `app/server.py` `_write_curbpack`, `discovery/door.py` `save_directory_fields`, and `studio/pack/documents_model.py` `_save_curbpack_form` call those helpers. They do not `write_json` the file. Load converts an older file in memory. A dirty upgraded save asks. Save writes `format_version` 1 first.

The claims page builds its requirement lookup in `_claims_lookup`, which calls `load_curbpack` and `repo_pack_requirements`. `_claim_requirement_catalog` and the helpers that existed only to serve it are gone. The Claims page lists requirement ids from packs named in `curbpack.json` through `CurbpackConfig`.

`docs/reference/workspace.md` and `docs/reference/configuration.md` already say `CurbpackConfig` owns the file.

## Decisions recorded for this plan

- Maintainer 2026-12-22: plan and implement CFG-02 on `DanielFl/config-classes`. Reuse `CurbpackConfig` and GEN-01. Do not change versioning. Continue without a further approval stop unless a design decision is missing.
- CFG2-R01 and CFG2-R02 reuse the GEN-01 `CurbpackConfig` reader and writer. This story does not add a second load, convert, or save path.
- The workspace pointer named by CFG2-R01 and CFG2-R03 is `selection.json` when a page would use it in place of `curbpack.json` for packs, directory paths, namespace, or requirement selection. The remaining such path is the unused catalog chain. Pack Editor working-copy selection stays until CLN-08.
- Task 1 observes CFG2-R01 on Studio pages and curbcheck, including that a `selection.json` pointing at another pack does not replace the packs named in `curbpack.json`, and that a home `curbpack.json` is not an overlay. If those observations already pass, record the behavior as already present.
- Task 2 removes `_claim_requirement_catalog`. `_selected_requirement_ids` and `_requirement_lookup` exist only to call that function and are removed with it. `_selected_pack_requirements` and `_curbpack_pack_requirements` exist only to serve the catalog and are removed with it. `_claims_lookup` stays and remains the claim list for the open repository.
- If a CFG2-R01 or CFG2-R02 acceptance test already passes, record the behavior as already present and do not manufacture a failing test.

## Tasks

### Task 0 — derive and approve requirements and plan

**Inputs / contracts:** CFG-02 story; EP-22; GEN-01 `CurbpackConfig`; `docs/reference/workspace.md`; `docs/reference/configuration.md`; `docs/reference/packs2.md` §2.3; `app/server.py`; `discovery/door.py`; `studio/pack/documents_model.py`.
**Change files:** `plan/CFG-02.md`.
**Acceptance / stop:** requirements traced; conflicts recorded; plan reviewed.

- [x] Requirements derived from the story.
- [x] Baseline observed.
- [x] Plan review complete.
- [x] Maintainer authorization 2026-12-22 recorded after the plan review.

### Task 1 — Reads and writes of curbpack.json go through CurbpackConfig

**Requirements:** CFG2-R01, CFG2-R02
**Files:** `tests/test_cfg02_curbpack_config.py`. Production files only if a remaining reader, writer, overlay, or page pointer-read is found.
**Test first:** `.venv/bin/python -m unittest tests.test_cfg02_curbpack_config.Cfg02ReaderWriterTest -v`. Expected: PASS if GEN-01 already owns the readers and writers, the file has no user-home overlay, and no Studio page uses `selection.json` in place of `curbpack.json` for packs, directory paths, namespace, or requirement selection. If a remaining raw read, raw write, overlay, or page pointer-read exists, RED for that missing ownership. The test covers Studio pages that need those fields and curbcheck `load_curbpack` / `run_repository`.
**Validation:** `.venv/bin/python -m unittest tests.test_cfg02_curbpack_config tests.test_gen01_curbpack tests.test_sys03_door -v` and `make test`.
**Stop if:** a production `curbpack.json` read or write still bypasses `CurbpackConfig`; a page still reads `selection.json` in place of this file for packs, directory paths, namespace, or requirement selection; a home overlay is applied; a GEN-01 curbpack test fails; or versioning would have to change.

- [x] RED observed for the intended behavior, or already-present PASS recorded.
- [x] When a new test was added and failed: it was reviewed against the story and committed as the lock.
- [x] Code written with locked test paths unchanged, if a lock exists.
- [x] One planted fault was caught by the locked test and then reverted, or not applicable.
- [x] Minimal implementation and GREEN verified, or already present.
- [x] Relevant regressions and code review complete.
- [x] Checkpoint saved and the green commit created, if code changed.

### Task 2 — The unused pointer preference is gone

**Requirements:** CFG2-R03
**Files:** `app/server.py`; `tests/test_cfg02_curbpack_config.py`; `docs/reference/workspace.md`; `docs/reference/configuration.md` only if a living page no longer names the class.
**Test first:** `.venv/bin/python -m unittest tests.test_cfg02_curbpack_config.Cfg02ClaimListTest -v`. Expected RED: `_claim_requirement_catalog` is still present. The same test observes that `_selected_requirement_ids` and `_requirement_lookup` are gone with it, that the Claims page for the open repository lists requirement ids from packs named in `curbpack.json` through `CurbpackConfig`, and that the two living pages still name the class. A `selection.json` that points at a different pack must not change that claim list.
**Validation:** `.venv/bin/python -m unittest tests.test_cfg02_curbpack_config -v`. Do not run `make test` in this step. The full suite runs once after the last CFG-02 step, before DONE.
**Stop if:** `_claim_requirement_catalog`, `_selected_requirement_ids`, or `_requirement_lookup` remains; a remaining helper still prefers `selection.json` for the claim list; the claims page stops reading packs from `CurbpackConfig`; a living page no longer names the class; or a GEN-01 curbpack test fails.

- [x] RED observed for the intended behavior.
- [x] Test reviewed against the story and committed as the lock.
- [x] Code written with locked test paths unchanged.
- [x] One planted fault was caught by the locked test and then reverted.
- [x] Minimal implementation and GREEN verified.
- [x] Relevant regressions and code review complete.
- [x] Checkpoint saved and the green commit created.

## Work log

- **2026-12-22 / Task 0:** Read CFG-02, EP-22, GEN-01 curbpack ownership, `CurbpackConfig`, `load_curbpack` / `save_curbpack`, `app/server.py` catalog helpers, `_claims_lookup`, `discovery/door.py`, and the two living pages. Baseline: `.venv/bin/python -m unittest tests.test_gen01_curbpack tests.test_sys03_door -q` — Ran 43 tests in 11.004s, OK. Observed `_claim_requirement_catalog` still present in `app/server.py`. That is the missing CFG2-R03 behavior. No product code.
- **2026-12-22 / Task 0 plan review:** Independent review returned Issues Found. Blocking: Task 2 did not name the end state of `_selected_requirement_ids` and `_requirement_lookup`; Task 1 could pass without observing CFG2-R01's rule that no page reads a workspace pointer in place of `curbpack.json`. Plan updated: Task 1 observes overlay and page pointer-reads; Task 2 removes the catalog and the helpers that exist only to serve it; `_claims_lookup` stays. Directed re-review next. No product code.
- **2026-12-22 / Task 0 plan re-review:** Directed re-review returned Approved. Both previous findings resolved. No new contract, security, or verification failure from the correction. No product code.
- **2026-12-22 / Task 0 draft check:** `python3 scripts/check_story_plan.py CFG-02 --phase draft` — OK. Maintainer 2026-12-22 authorized plan and implement CFG-02 and to continue without a further approval stop. Plan status APPROVED. No product code.
- **2026-12-22 / Task 0 ready check:** `python3 scripts/check_story_plan.py CFG-02 --phase ready` — OK.
- **2026-12-22 / Task 1 IMPL-START:** CFG2-R01, CFG2-R02. Files: `tests/test_cfg02_curbpack_config.py`. Planned test: `.venv/bin/python -m unittest tests.test_cfg02_curbpack_config.Cfg02ReaderWriterTest -v`. Test model Grok 4.7.
- **2026-12-22 / Task 1 already present:** First run failed for observation defects, not missing ownership: `run_repository` packs are rows, and `_write_curbpack` with the same pack list does not write. Corrected those observations. `.venv/bin/python -m unittest tests.test_cfg02_curbpack_config.Cfg02ReaderWriterTest -v` — Ran 4 tests in 2.325s, OK. Locked tests none. No production code. `.venv/bin/python -m unittest tests.test_cfg02_curbpack_config tests.test_gen01_curbpack tests.test_sys03_door -v` — Ran 47 tests in 13.196s, OK. `make test` — Summary: 1150 PASS, 0 FAIL. CFG2-R01 and CFG2-R02 already present through GEN-01 `CurbpackConfig`. Checkpoint commit `ee914f1fa4f454436fdfd81044f0f59309cb8bb7`.
- **2026-12-22 / Task 2 IMPL-START:** CFG2-R03. Files: `app/server.py`, `tests/test_cfg02_curbpack_config.py`. Planned test: `.venv/bin/python -m unittest tests.test_cfg02_curbpack_config.Cfg02ClaimListTest -v`. Test model Grok 4.7.
- **2026-12-22 / Task 2 RED:** `.venv/bin/python -m unittest tests.test_cfg02_curbpack_config.Cfg02ClaimListTest -v` — Ran 1 test, FAILED. `AssertionError: True is not false` at `hasattr(server, "_claim_requirement_catalog")`. That is the missing CFG2-R03 behavior. Test review found the living-page assertion too weak; corrected to the ownership sentences. Directed re-review Approved. RED still fails for the catalog. RED commit `1039e3c69c444b8bdb2fff22aca328cf16d7bcbe`. Locked tests: `tests/test_cfg02_curbpack_config.py`.
- **2026-12-22 / Task 2 GREEN:** Code writer Grok 4.7. Removed `_claim_requirement_catalog`, `_selected_requirement_ids`, `_requirement_lookup`, `_selected_pack_requirements`, `_curbpack_pack_requirements`, and the unused `ensure_default_selection` import from `app/server.py`. `_claims_lookup` stays. `.venv/bin/python -m unittest tests.test_cfg02_curbpack_config.Cfg02ClaimListTest tests.test_cfg02_curbpack_config.Cfg02ReaderWriterTest -v` — Ran 5 tests in 2.909s, OK. Locked tests unchanged from the RED commit.
- **2026-12-22 / Task 2 planted fault:** Restored `_claim_requirement_catalog` as a stub returning `[]`. `.venv/bin/python -m unittest tests.test_cfg02_curbpack_config.Cfg02ClaimListTest -v` — Ran 1 test, FAILED. `AssertionError: True is not false`. Restored the deletion.
- **2026-12-22 / Task 2 review:** Full review Approved. No blocking finding. Advisory: `_claims_lookup` lists every requirement in the named packs and does not apply include/exclude selection. `.venv/bin/python -m unittest tests.test_cfg02_curbpack_config tests.test_gen01_curbpack tests.test_sys03_door -v` — Ran 48 tests in 13.004s, OK. `make test` — Summary: 1151 PASS, 0 FAIL. Locked tests unchanged from the RED commit.
- **2026-12-22 / Task 2 close:** Green commit `2d35a5ac96b8838f948a2683b30f29f497d3a90a`. `python3 scripts/check_story_plan.py CFG-02 --phase checkpoint` — OK. Story archived at `docs/agile/epics/done/22-config-classes/stories/done/CFG-02-curbpack-config-owns-its-file.md`. EP-22 FINISHED and moved to `docs/agile/epics/done/22-config-classes/`. Affected links resolve. `python3 scripts/check_story_plan.py CFG-02 --phase done` — OK. CLN-03 is next.
