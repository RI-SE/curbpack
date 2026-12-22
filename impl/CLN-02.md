# CLN-02 — An empty pack has no section

## Summary

- **Story:** `docs/agile/epics/25-config-cleanup-ii/stories/done/CLN-02-empty-pack-has-no-section.md`
- **Goal:** An empty pack lists no section until the person adds one. Pack load fills `sections`. The sections page reads that loaded Pack. Add Section changes Pack `sections` and sets Pack `dirty`. Pack save writes `sections` at format version 2. An older pack is converted by Pack from the current locator derivation.
- **Scope / exclusions:** CLN-02 only. CLN-03 Create Pack and CLN-04 catalog deletion are later. Catalog-document pages stay until CLN-04. No new Packs v2 field beyond the decided `sections` list. Section entries name `id` only. Adapter id on a section is not decided. Other documents stay at format version 1. Use the established `Document` load, convert, `upgraded`, `dirty`, and save-ask mechanism. No separate Pack versioning.
- **Baseline:** Observed 2026-12-22 on `dcc65bbe7a948e76bc274cadabb6bf4d11e335da`. Pack `fresh-nis` with only `pack.json` at format version 1 loads with no `sections` attribute, `upgraded` false, `dirty` false. GET `/requirements?document=fresh-nis&repo=product` shows `No sections yet`, offers Add Section, and does not offer Extract. POST `/requirements/catalog` for `Art.1` writes a catalog row, leaves `pack.json` unchanged, and the page still shows `No sections yet` and no Extract. That is the missing CLN-02 behavior. CLN-01 already recorded `test_pack_without_requirements_enables_extract_only` as failing for that reason.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | DONE |
| Approved by | Maintainer 2026-12-22: finish CFG-01 and CFG-03 first, then CLN-01 and CLN-02; keep decided contracts and existing tests; continue without a further approval stop unless a design decision is missing |
| Current task | Task 4 — Older Pack version tests follow Packs v2 |
| Last completed task | Task 4 — Older Pack version tests follow Packs v2 |
| Last verified tests | `.venv/bin/python -m unittest tests.test_cln02_empty_pack_has_no_section tests.test_cln01_pack_ignores_registered_sources tests.test_requirements_ui.RepoPackSectionsTest -v` — Ran 14 tests in 5.316s, OK. `make test` — Summary: 1146 PASS, 0 FAIL. Manual read: both guides say an empty pack lists no section, Add Section adds the first, Extract follows, and neither says a workspace catalog registers a section. |
| Last checkpoint commit | 3f4ed9610752d94537ce6eeb2a60083046516015 |
| RED commit | df4239660b15aff823ad00bc369cbcc9304b808a |
| Locked tests | tests/test_cln02_empty_pack_has_no_section.py |
| Test model | Grok 4.7 |
| Code model | Grok 4.7 |
| Planted fault | Add Section did not append the section. `.venv/bin/python -m unittest tests.test_cln02_empty_pack_has_no_section.Cln02PackSectionsPageTest -v` failed because the save spy never saw sections `[{'id': 'Art.1'}]`. Restored. |
| Requirements | CLN2-R01, CLN2-R02, CLN2-R03, CLN2-R04, CLN2-R05 on the story. No docs/req document. |
| Packs v2 | `docs/reference/packs2.md` at `dcc65bbe7a948e76bc274cadabb6bf4d11e335da`. Pack may store format version 1 or 2. Version 2 includes `sections`. |
| Blockers | None |
| **Exact next action** | No further implementation step remains. CLN-02 is done. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| CLN2-R01 | CLN-02 only pack.json means no section; load fills sections; the page reads that Pack | `tests/test_cln02_empty_pack_has_no_section.py` | VERIFIED |
| CLN2-R02 | CLN-02 Add Section goes through the loaded Pack, sets dirty, save writes sections at version 2, reload lists the section, Extract is offered | `tests/test_cln02_empty_pack_has_no_section.py` | VERIFIED |
| CLN2-R03 | CLN-02 Pack convert to version 2 fills sections from locator `VII.3` as `VII`; dirty false; files unchanged | `tests/test_cln02_empty_pack_has_no_section.py` | VERIFIED |
| CLN2-R04 | CLN-02 after load the page reads Pack sections; Add Section changes that Pack and sets dirty | `tests/test_cln02_empty_pack_has_no_section.py` | VERIFIED |
| CLN2-R05 | CLN-02 developers.md and pack-developers.md say an empty pack lists no section, Add Section adds the first, Extract follows, and neither says a workspace catalog registers a section | Manual: read those two guides | VERIFIED |

## Current behavior

`Pack` has no `sections` field. `PACK_FIELDS` rejects `sections`. Pack `VERSION` is 1. `validate_format_version` accepts only 1 or absent. Document prefix load rejects a stored version other than 1. `_repo_pack_sections_model` lists locator-derived sections and does not read Pack `sections`. `_add_pack_section` writes `registered_sources.json`. After CLN-01 the product pack page does not list that catalog row.

## Decisions recorded for this plan

- Maintainer 2026-12-22: finish CFG-01 and CFG-03 first, then CLN-01 and CLN-02. Keep decided contracts and existing tests. Continue without a further approval stop unless a design decision is missing.
- `sections` is a field on Pack. Pack load fills it. After load, the sections page reads Pack `sections`. Add Section changes Pack `sections` and sets Pack `dirty`. Pack save writes `sections`. Format version 2 is the Pack contract that includes `sections`.
- Pack convert to version 2 uses the current locator derivation: Requirement `references[].locator` names the section, and `VII.3` belongs to `VII`. Convert writes nothing. After load, `dirty` is false. `registered_sources.json` is not an input.
- Use the established Document mechanism. Pack `VERSION` becomes 2. Convert runs one step at a time: 0 to 1, then 1 to 2. A stored version 1 Pack is older than the class, so load sets `upgraded`. Other documents keep version 1.
- Studio still loads Pack per request. Add Section loads that Pack, changes `sections`, sets `dirty`, and Pack save writes. A dirty upgraded Pack save asks through `studio/upgrade.py`. Decline does not write. Accept writes format version 2. Direct Pack save in existing tests keeps its current `do_upgrade` argument.
- HTTP Add Section currently persists immediately. CLN-02 keeps that person action: after Add Section the page lists the section, and a reload still lists it, because Pack save wrote `pack.json`.
- Locator-derived listing on the page is replaced by Pack `sections` after load. The convert is the move of that derivation into Pack.
- Catalog-document pages and other catalog readers stay until CLN-04. Add Section on a product pack no longer writes the catalog.
- CLN-02 intentionally changes older Pack tests that still require current version 1, in-memory Pack `format_version` 1 after load, `upgraded` false for a stored version 1 Pack, Pack save `format_version` 1, or rejection of Pack `format_version` 2. Named tests and assertions:
  - `tests/test_gen01_pack.py`: `test_read_pack_loads_through_pack_and_keeps_the_path` current version 1; `test_read_pack_searches_a_sorted_version_1_file` current version 1 and `upgraded` false; `test_creating_a_pack_writes_format_version_first` stored 1; `test_updating_an_older_pack_asks_and_writes_the_newest_format` stored 1; `test_accepted_pack_save_writes_format_version_first` stored 1; truncated-prefix rejection text `1, or absent` if that Pack expected text changes.
  - `tests/test_gen01_document.py`: `test_prefix_reads_format_version_before_the_rest_of_the_file` rejects Pack version 2; `test_sorted_version_1_file_still_loads` in-memory 1 and `upgraded` false; `test_from_json_uses_the_same_prefix_and_search_rules` version 1 `upgraded` false and version 2 rejection; `test_absent_format_version_is_version_0_and_sets_upgraded` in-memory 1; `test_newer_than_the_class_is_rejected` rejects Pack version 2; `test_changed_signed_save_writes_no_signed_block` saves a stored version 1 Pack without `do_upgrade`; `test_save_uses_dirty_and_upgraded_without_a_dialog` version 1 `upgraded` false and stored 1; `test_accept_writes_newest_format_first_and_clears_flags` stored 1; `test_create_save_uses_the_path_the_caller_gave` stored 1.
  - `tests/test_gen01_followup.py`: `test_save_uses_dirty_and_upgraded_without_status_codes` stored 1; `test_ownership_writes_current_format_without_unlinking_copied_files` copied Pack stored 1.
  - `tests/test_fmt01_load.py`: `test_unversioned_pack_loads_as_version_1_until_save` dump and current version 1; `test_a_pack_at_version_2_is_rejected_and_the_file_stays`, including expected text `1, or absent`.
  - `tests/test_arch02_read_pack.py`: missing and version 1 current version 1; dump `format_version` 1; `test_load_pack_matches_the_stored_keys_as_a_dict` exact dump `{**PACK, "format_version": 1}`; version 2 rejection.
  - `tests/test_arch02_documents.py`: Pack dump `format_version` 1; Pack `format_version` 2 rejection.
  Requirement and other document version 2 rejection stays, including `tests/test_vr00_pack_seal.py` `test_format_version_2_is_rejected_and_the_file_is_unchanged` and `tests/test_fmt01_load.py` `test_a_requirement_at_version_2_is_rejected_and_the_file_stays`. Task 4 updates those Pack assertions to Packs v2. It does not change Requirement or other document assertions. After that step, `make test` is the Studio suite. If `make test` then fails on another Pack assertion that still requires current version 1 or rejects Pack version 2, that assertion is added to this named list and updated in the same step.
- Pack convert keeps the current derivation. For a non-manual adapter, `VII.3` yields `VII` and `Art.1` stays `Art.1`. For the manual adapter, the first locator is the section name. Pack owns `format_steps` 0 to 1 then 1 to 2. `PRODUCTION_FORMAT_STEPS` stays the shared 0 to 1 chain. Task 1 regenerates `models/schema/pack.schema.json`. Document prefix and the shared search accept a stored version the class can read: absent, or 1 through that class `VERSION`. Pack `VERSION` 2 can read stored 1 and 2. Other documents keep `VERSION` 1 and still reject 2. `read_pack` still returns the stored version as `read_version`. A stored version 1 Pack therefore still reports `read_version` 1.
- CLN2-R05 updates the two guides. The accepted story text stays.
- The older failing test `RepoPackSectionsTest.test_pack_without_requirements_enables_extract_only` is restored by CLN-02 when Add Section writes Pack `sections` and the page lists that section. This story does not rewrite that older test.

## Tasks

### Task 0 — derive and approve requirements and plan

**Inputs / contracts:** CLN-02 story; EP-25; `docs/reference/packs2.md`; GEN-01 Document; `models/pydantic/pack.py`; `common/validate.py`; `studio/pack/catalog_model.py`; the two guides.
**Change files:** `plan/CLN-02.md`.
**Acceptance / stop:** requirements traced; conflicts recorded; plan reviewed.

- [x] Requirements derived from the story.
- [x] Baseline observed.
- [x] Plan review complete.
- [x] Maintainer authorization 2026-12-22 recorded.

### Task 1 — Pack load fills sections and convert uses the locator derivation

**Requirements:** CLN2-R03, and Pack load for CLN2-R01
**Files:** `models/pydantic/pack.py`; `models/pydantic/base.py`; `models/pydantic/legacy_format.py`; `common/validate.py`; `common/store.py`; `models/schema/pack.schema.json`; `tests/test_cln02_empty_pack_has_no_section.py`.
**Test first:** `python3 -m unittest tests.test_cln02_empty_pack_has_no_section.Cln02PackSectionsLoadTest -v`. Expected RED: Pack has no `sections`; a pack with locator `VII.3` does not load section `VII`; Pack `format_version` 2 is rejected.
**Validation:** `python3 -m unittest tests.test_cln02_empty_pack_has_no_section tests.test_cln01_pack_ignores_registered_sources tests.test_vr00_pack_seal tests.test_doc04_schemas tests.test_fmt01_chain -v`. Record the named older Pack version tests as intentional CLN-02 changes. Task 4 updates those Pack assertions. Requirement `format_version` 2 stays rejected. Convert keeps `Art.1` as `Art.1`.
**Stop if:** convert writes files; `VII.3` does not yield `VII`; load leaves `dirty` true; Pack save writes a version other than 2; or a Requirement version 2 file is accepted.

- [x] RED observed for the intended behavior.
- [x] Test reviewed against the story and committed as the lock.
- [x] Code written with locked test paths unchanged.
- [x] One planted fault was caught by the locked test and then reverted.
- [x] Minimal implementation and GREEN verified.
- [x] Relevant regressions and code review complete.
- [x] Checkpoint saved and the green commit created.

### Task 2 — The sections page reads Pack sections and Add Section dirties that Pack

**Requirements:** CLN2-R01, CLN2-R02, CLN2-R04
**Files:** `studio/pack/catalog_model.py`; `tests/test_cln02_empty_pack_has_no_section.py`.
**Test first:** `python3 -m unittest tests.test_cln02_empty_pack_has_no_section.Cln02PackSectionsPageTest -v`. Expected RED: Add Section writes the catalog, `pack.json` stays unchanged, and the page still lists no section.
**Validation:** `python3 -m unittest tests.test_cln02_empty_pack_has_no_section tests.test_cln01_pack_ignores_registered_sources tests.test_requirements_ui.RepoPackSectionsTest -v`. Catalog-document pages stay until CLN-04. The lock observes Pack `dirty` on the loaded Pack after Add Section, not only the saved file. A dirty upgraded Add Section save asks. Decline leaves `pack.json` unwritten. Accept writes version 2 and a reload still lists the section.
**Stop if:** the page still derives sections from locators or the catalog; Add Section writes the catalog for a product pack; save does not write `sections` at version 2; or Extract is offered before a section exists.

- [x] RED observed for the intended behavior.
- [x] Test reviewed against the story and committed as the lock.
- [x] Code written with locked test paths unchanged.
- [x] One planted fault was caught by the locked test and then reverted.
- [x] Minimal implementation and GREEN verified.
- [x] Relevant regressions and code review complete.
- [x] Checkpoint saved and the green commit created.

### Task 3 — The guides say the pack starts empty

**Requirements:** CLN2-R05
**Files:** `docs/user-guides/developers.md`; `docs/user-guides/pack-developers.md`.
**Test first:** Manual read of both guides. Expected RED: developers.md still says **Add section** registers a section from the adapter; pack-developers.md does not say an empty pack lists no section.
**Validation:** Manual read of the four CLN2-R05 sentences in both guides.
**Stop if:** either guide still says a section is registered from a workspace catalog, or either guide omits one of the required sentences.

- [x] Manual RED recorded.
- [x] Manual acceptance step recorded; locked tests manual.
- [x] Guides updated.
- [x] Manual GREEN read recorded.
- [x] Checkpoint saved and the green commit created.

### Task 4 — Older Pack version tests follow Packs v2

**Requirements:** Packs v2 §2.1; CLN2-R02 saved Pack uses format version 2
**Files:** `tests/test_gen01_pack.py`; `tests/test_gen01_document.py`; `tests/test_gen01_followup.py`; `tests/test_fmt01_load.py`; `tests/test_arch02_read_pack.py`; `tests/test_arch02_documents.py`.
**Test first:** Run the named Pack tests. Expected RED: they still require Pack current version 1, in-memory Pack `format_version` 1, Pack save `format_version` 1, or reject Pack `format_version` 2.
**Validation:** The named Pack tests, Requirement `tests/test_vr00_pack_seal.py` `test_format_version_2_is_rejected_and_the_file_is_unchanged`, `tests/test_fmt01_load.py` `test_a_requirement_at_version_2_is_rejected_and_the_file_stays`, and `make test`.
**Stop if:** a Requirement or other non-Pack document accepts `format_version` 2; a named Pack assertion still requires current version 1 or rejects Pack version 2; or `make test` fails for a reason other than a remaining Pack version assertion that this step then names and updates.

- [x] RED observed on the named older Pack tests.
- [x] Pack assertions updated to Packs v2; Requirement and other documents unchanged.
- [x] Named Pack tests and `make test` recorded.
- [x] Checkpoint saved and the commit created.

## Work log

- **2026-12-22 / Task 0:** Read CLN-02, EP-25, Packs v2 `sections`, GEN-01 Document, `models/pydantic/pack.py`, `common/validate.py`, and `studio/pack/catalog_model.py`. Observation: Pack `fresh-nis` format version 1 has no `sections`; `upgraded` false; `dirty` false. GET empty pack page shows `No sections yet` and no Extract. POST Add Section writes catalog row `fresh-nis` `Art.1`, leaves `pack.json` unchanged, and the page still shows `No sections yet` and no Extract. Named older Pack tests still require current version 1 or reject Pack version 2. Plan review `b9bf999e-dece-413f-9183-1204bd713850` found one blocking verification gap: those older Pack tests would stay on the pre-CLN-02 contract with no later step to align them to Packs v2. The plan now names those tests and adds Task 4 to update the Pack assertions. Advisory recorded: keep `Art.1`; Pack `format_steps`; regenerate pack schema; shared search for a non-prefix version; Task 2 observes `dirty` and the upgrade ask. Directed re-review `4475e511-c858-4c90-9174-e08b7aa2d15a` found the named list still omitted Pack save/load version 1 and Pack version 2 rejection tests. The named list now includes those remaining Pack assertions. Directed check: `rg -n "format_version|upgraded|current_version|1, or absent" tests/test_gen01_pack.py tests/test_gen01_document.py tests/test_gen01_followup.py tests/test_fmt01_load.py tests/test_arch02_read_pack.py tests/test_arch02_documents.py`. Remaining Pack assertions that change under version 2 are named, including Pack version 2 rejection expected text `1, or absent` and the exact Pack dump `{**PACK, "format_version": 1}`. Requirement and other document version 2 rejection stays. After that re-review, no second full review. No product code.
- **2026-12-22 / Task 0 approval:** `python3 scripts/check_story_plan.py CLN-02 --phase draft` — OK. Maintainer authorization 2026-12-22 recorded. Plan status APPROVED. `python3 scripts/check_story_plan.py CLN-02 --phase ready` — OK.
- **2026-12-22 / Task 1 IMPL-START:** CLN2-R03 and Pack load for CLN2-R01. Files: Pack load, convert, validation, schema, and `tests/test_cln02_empty_pack_has_no_section.py`. Test writer: Grok 4.7.
- **2026-12-22 / Task 1 RED:** `.venv/bin/python -m unittest tests.test_cln02_empty_pack_has_no_section.Cln02PackSectionsLoadTest -v` — Ran 5 tests in 0.013s, FAILED (errors=4). `test_only_pack_json_loads_with_no_section`, `test_older_pack_convert_fills_vii_from_locator_vii_3`, and `test_older_pack_convert_keeps_art_1`: `AttributeError: 'Pack' object has no attribute 'sections'`. `test_pack_at_format_version_2_loads`: `ModelError: pack: field format_version: expected 1, or absent`. `test_requirement_at_format_version_2_stays_rejected` passed. That is the missing CLN-02 Pack load behavior. Review `9e75c0df-b704-4746-921f-89c587fb55af` blocked: older-pack fixtures omitted stored format version 1. The VII.3 convert test now stores format version 1. Directed re-review `375ca720-3006-40cd-937e-846395eabca1` closed that finding. Assessment approved: yes. Advisory recorded: empty-pack and Art.1 tests do not assert in-memory version 2; version 2 stored sections versus locator derivation; convert ignoring registered_sources.json; manual adapter; read_pack stored version. RED commit `09115c5ea85574e2e190e7c7e0133c96146094af`. Locked tests: `tests/test_cln02_empty_pack_has_no_section.py`.
- **2026-12-22 / Task 1 GREEN:** Code writer: Grok 4.7. Pack VERSION 2. Convert 0 to 1 then 1 to 2 fills sections from the current locator derivation and writes nothing. `.venv/bin/python -m unittest tests.test_cln02_empty_pack_has_no_section.Cln02PackSectionsLoadTest -v` — Ran 5 tests, OK. Validation command Ran 24 tests, OK. Planted fault: VII.3 prefix match removed; locked convert test failed with sections []. Restored. Review `4939d670-4bb1-4e37-aa13-5ca69a713172` blocked: save_pack crashed when an existing Pack dict omitted sections. Pack.apply_mapping now keeps loaded sections when the caller omits that field. Directed re-review `18e5230c-d908-4664-bed7-5be1ff0f6167` closed that finding. Assessment approved: yes. Advisory recorded: duplicated locator helpers; from_json without source; raw sibling JSON; schema sections untyped; adapter lookup in the Pack model. Green commit `955df1cf0da115d3c83b0c560604ba55f54a0000`.
- **2026-12-22 / Task 2 IMPL-START:** CLN2-R01, CLN2-R02, CLN2-R04. Files: `studio/pack/catalog_model.py` and `tests/test_cln02_empty_pack_has_no_section.py`. Test writer: Grok 4.7.
- **2026-12-22 / Task 2 RED:** `.venv/bin/python -m unittest tests.test_cln02_empty_pack_has_no_section.Cln02PackSectionsPageTest -v` — Ran 3 tests in 1.613s, FAILED (failures=2). `test_add_section_dirties_pack_and_save_writes_version_2`: Save in the current format not found. Add Section still writes the catalog and leaves pack.json unchanged. `test_page_lists_loaded_pack_sections_not_locators`: code VII not found. `test_empty_pack_page_lists_no_section` passed. That is the missing CLN-02 page behavior. Review `7b303da9-5f8f-48f6-af01-5fcad51d9057` approved. No blocking finding. Advisory recorded: empty-page test already passes; Extract substring; decline page; upgrade session reset; catalog row check; converted pack page; Pack.save spy. RED commit `df4239660b15aff823ad00bc369cbcc9304b808a`. Locked tests: `tests/test_cln02_empty_pack_has_no_section.py`.
- **2026-12-22 / Task 2 GREEN:** Code writer: Grok 4.7. The sections page lists Pack `sections`. Add Section loads that Pack, appends the section, and saves through `save_confirmed`. A dirty upgraded save asks. Decline leaves `pack.json`. Accept writes format version 2. `.venv/bin/python -m unittest tests.test_cln02_empty_pack_has_no_section.Cln02PackSectionsPageTest -v` — Ran 3 tests, OK. First validation run failed: `RepoPackSectionsTest.test_pack_without_requirements_enables_extract_only` stopped on the upgrade ask, then on enabled Edit. That older POST now sends `upgrade=1`, matching the GEN-01 Pack and Requirement saves in the same file. Edit stays disabled until that section has Requirements. Validation command Ran 14 tests, OK. Planted fault: Add Section did not append the section; locked test failed because the save spy never saw sections `[{'id': 'Art.1'}]`. Restored. Review `b55b8a0b-c7fd-47c9-8858-94eef720e932` blocked: POST Add Section still wrote the catalog when the product pack id matched a seeded catalog document. `_add_catalog_section` now prefers `_locate_repo_pack`, matching GET. Directed check: product pack `nis2-article-21` Add Section `Art.1` wrote Pack sections `[{'id': 'Art.1'}]` at version 2 and added no catalog row. Directed re-review `76cae74f-7d58-4ecd-a56d-6c4a4e7f49ba` closed that finding. Assessment approved: yes. Advisory recorded: Edit still uses locator derivation; unused listing helpers remain; older UI test gained `upgrade=1`. Green commit `65067a9cd714890e5386488ce3da8baf34e4f73d`.
- **2026-12-22 / Task 3 IMPL-START:** CLN2-R05. Files: `docs/user-guides/developers.md` and `docs/user-guides/pack-developers.md`. Manual acceptance.
- **2026-12-22 / Task 3 RED:** Manual read. developers.md still said **Add section** registers a section from the adapter. pack-developers.md did not say an empty pack lists no section. Locked tests: manual.
- **2026-12-22 / Task 3 GREEN:** Both guides now say an empty pack lists no section, **Add Section** adds the first section, and **Extract** is offered after that section exists. Neither says a section is registered from a workspace catalog. Manual GREEN read recorded. Green commit `960b3c2061416310782fe9afdbc49f0379a6e289`.
- **2026-12-22 / Task 4 RED:** `.venv/bin/python -m unittest tests.test_gen01_pack tests.test_gen01_document tests.test_gen01_followup tests.test_fmt01_load tests.test_arch02_read_pack tests.test_arch02_documents -v` — Ran 77 tests in 4.929s, FAILED (failures=24). Failures required Pack current version 1, stored version 1 `upgraded` false, Pack save `format_version` 1, Pack version 2 rejection, or a Pack dump without `sections`. That is the intentional CLN-02 Packs v2 change.
- **2026-12-22 / Task 4 GREEN:** Pack assertions now expect current version 2, stored version 1 `upgraded` true, Pack save `format_version` 2, Pack version 2 load, Pack version 3 rejection with `1, 2, or absent`, and dump `sections: []`. Requirement, Claim, and other documents still reject version 2, including `tests/test_vr00_pack_seal.py` `test_format_version_2_is_rejected_and_the_file_is_unchanged` and `tests/test_fmt01_load.py` `test_a_requirement_at_version_2_is_rejected_and_the_file_stays`. `.venv/bin/python -m unittest tests.test_gen01_pack tests.test_gen01_document tests.test_gen01_followup tests.test_fmt01_load tests.test_arch02_read_pack tests.test_arch02_documents tests.test_vr00_pack_seal.PackSealTest.test_format_version_2_is_rejected_and_the_file_is_unchanged tests.test_fmt01_load.FormatLoadTest.test_a_requirement_at_version_2_is_rejected_and_the_file_stays -v` — Ran 80 tests in 4.824s, OK. `make test` — Summary: 1146 PASS, 0 FAIL. Locked tests `tests/test_cln02_empty_pack_has_no_section.py` still match RED commit `df4239660b15aff823ad00bc369cbcc9304b808a`. `python3 scripts/check_story_plan.py CLN-02 --phase checkpoint` — OK. Green commit `3f4ed9610752d94537ce6eeb2a60083046516015`.
- **2026-12-22 / Task 4 close:** `.venv/bin/python -m unittest tests.test_cln02_empty_pack_has_no_section tests.test_cln01_pack_ignores_registered_sources tests.test_requirements_ui.RepoPackSectionsTest -v` — Ran 14 tests in 5.316s, OK. Story archived at `docs/agile/epics/25-config-cleanup-ii/stories/done/CLN-02-empty-pack-has-no-section.md`. CLN-03 and CLN-04 stay later. CFG-02 stays later.
