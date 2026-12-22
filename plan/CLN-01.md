# CLN-01 — A pack ignores registered_sources.json

## Summary

- **Story:** `docs/agile/epics/25-config-cleanup-ii/stories/CLN-01-pack-ignores-registered-sources.md`
- **Goal:** Opening a product pack's sections page does not show a section that exists only in the workspace `registered_sources.json`. The workspace file's bytes stay unchanged. REQ-PE-004 and `docs/user-guides/developers.md` say the pack's sections are that pack's own.
- **Scope / exclusions:** CLN-01 only. CLN-02 owns Pack `sections`, convert to version 2, and Add Section on the loaded Pack. CLN-03 and CLN-04 are later. Locator-derived sections stay until CLN-02. Discovery and other catalog readers stay until CLN-04. No Packs v2 field is added in this story. The uncommitted Pack `sections` contract edits stay.
- **Baseline:** Observed 2026-12-22 on `adfeed77e153e48833a6cd76f2f329951e58ceb3`. A product pack `cra` whose directory contains only `pack.json`, with a workspace catalog row `document_id` `cra`, `adapter_id` `cra-xml`, `section_id` `VII`, currently shows section VII, adapter `cra-xml`, and format `formex`. Catalog bytes stay unchanged. That is the missing CLN-01 behavior.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | APPROVED |
| Approved by | Maintainer 2026-12-22: finish CFG-01 and CFG-03 first, then CLN-01 and CLN-02; keep decided contracts and existing tests; continue without a further approval stop unless a design decision is missing |
| Current task | Task 1 — A pack sections page ignores registered_sources.json |
| Last completed task | Task 0 — derive and approve requirements and plan |
| Last verified tests | `python3 scripts/check_story_plan.py CLN-01 --phase draft` — OK. Observation script GET `/requirements?document=cra&repo=product` showed `<code>VII</code>`, `<code>cra-xml</code>`, and `formex`. Catalog bytes unchanged. |
| Last checkpoint commit | none |
| RED commit | none |
| Locked tests | none |
| Test model | Grok 4.7 |
| Code model | n/a |
| Planted fault | n/a |
| Requirements | CLN1-R01, CLN1-R02, CLN1-R03 on the story. Legacy REQ-PE-004 in `docs/req/pack-editor.md`. |
| Packs v2 | `docs/reference/packs2.md` working tree. CLN-01 does not add `sections`. CLN-02 implements that field. |
| Blockers | None |
| **Exact next action** | Write the CLN-01 RED tests and run them. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| CLN1-R01 | CLN-01 a matching catalog row is not a section; workspace file bytes stay | `tests/test_cln01_pack_ignores_registered_sources.py` | DRAFT |
| CLN1-R02 | CLN-01 REQ-PE-004 says a pack's sections are that pack's `sections`; developers.md says Edit Sections opens that pack's own sections | Manual: read the updated REQ-PE-004 and `docs/user-guides/developers.md` sentences | DRAFT |
| CLN1-R03 | CLN-01 the adapter cell is not a substitute for a section; `formex` stays the adapter `source_format` | `tests/test_cln01_pack_ignores_registered_sources.py` | DRAFT |
| REQ-PE-004 | Opening a pack shows that pack's sections, not workspace catalog rows | same CLN-01 tests and the living requirement | DRAFT |

## Current behavior

`studio/pack/catalog_model.py` `_repo_pack_sections_model` lists locator-derived sections, then adds matching `registered_sources.json` rows whose `document_id` equals the pack id. A pack with only `pack.json` therefore shows a catalog row. Opening does not rewrite an existing catalog file. Add Section still writes that catalog. CLN-02 moves Add Section onto Pack `sections`.

## Decisions recorded for this plan

- Maintainer 2026-12-22: finish CFG-01 and CFG-03 first, then CLN-01 and CLN-02. Keep decided contracts and existing tests. Continue without a further approval stop unless a design decision is missing.
- A product pack's sections page does not list a `registered_sources.json` row. The catalog file stays. CLN-04 deletes it.
- Locator-derived sections stay on this story. Pack `sections` is CLN-02.
- Add Section still writes the catalog until CLN-02. CLN-01 intentionally changes `tests/test_requirements_ui.py` `RepoPackSectionsTest.test_pack_without_requirements_enables_extract_only`: after that catalog POST, the product pack page must not list the catalog row, so Extract is not offered. Task 1 records that failure. It does not keep listing catalog rows after Add Section, and it does not rewrite that older test. `make test` is not reported as passing while that named test fails. CLN-02 then moves Add Section onto Pack `sections`.
- CLN1-R02 updates the living requirement and the developers guide. The accepted story text stays.

## Tasks

### Task 0 — derive and approve requirements and plan

**Inputs / contracts:** CLN-01 story; EP-25; REQ-PE-004; `studio/pack/catalog_model.py`; `docs/user-guides/developers.md`; `docs/reference/packs2.md`.
**Change files:** `plan/CLN-01.md`.
**Acceptance / stop:** requirements traced; conflicts recorded; plan reviewed.

- [x] Requirements derived from the story.
- [x] Baseline observed.
- [x] Plan review complete.
- [x] Maintainer authorization 2026-12-22 recorded.

### Task 1 — A pack sections page ignores registered_sources.json

**Requirements:** CLN1-R01, CLN1-R02, CLN1-R03, REQ-PE-004
**Files:** `studio/pack/catalog_model.py`; `docs/req/pack-editor.md`; `docs/user-guides/developers.md`; `tests/test_cln01_pack_ignores_registered_sources.py`.
**Test first:** `python3 -m unittest tests.test_cln01_pack_ignores_registered_sources -v`. Expected RED: the pack `cra` sections page shows section VII, a row whose adapter is `cra-xml` and whose format is `formex`. Catalog bytes stay unchanged.
**Validation:** `python3 -m unittest tests.test_cln01_pack_ignores_registered_sources tests.test_requirements_catalog -v`. Locator-derived sections stay, for example `kept-nis` still showing `Art.1`. Catalog-document pages such as `/requirements?document=cra-annex-vii` stay until CLN-04. Record `RepoPackSectionsTest.test_pack_without_requirements_enables_extract_only` as the intentional CLN-01 change. Do not report `make test` as passing while that named test fails.
**Stop if:** a catalog row still appears as a pack section; opening rewrites the catalog; REQ-PE-004 still says the catalog is the section list; or a locator-derived section disappears.

- [x] RED observed for the intended behavior.
- [ ] Test reviewed against the story and committed as the lock.
- [ ] Code written with locked test paths unchanged.
- [ ] One planted fault was caught by the locked test and then reverted.
- [ ] Minimal implementation and GREEN verified.
- [ ] Relevant regressions and code review complete.
- [ ] Checkpoint saved and the green commit created.

## Work log

- **2026-12-22 / Task 0:** Read CLN-01, EP-25, REQ-PE-004, `studio/pack/catalog_model.py`, and `docs/user-guides/developers.md`. Observation command: a temporary HTTP fixture for pack `cra` with only `pack.json` and catalog row `document_id` `cra`, `adapter_id` `cra-xml`, `section_id` `VII`, then GET `/requirements?document=cra&repo=product`. Result: page showed `<code>VII</code>`, `<code>cra-xml</code>`, and `formex`. Catalog bytes unchanged. Plan review `1fa0ffe1-2091-4944-bfdb-6fd090f49a3c` found one blocking verification gap: `test_pack_without_requirements_enables_extract_only` will fail after catalog rows are ignored. The plan now names that test as an intentional CLN-01 change. Advisory: name all three RED observations; record CLN1-R02 as a manual read; keep locator-derived sections; leave catalog-document pages until CLN-04. Directed re-review `22010ba7-f285-4752-af0c-b0cfa5a03276` closed that finding. Assessment approved: yes. `python3 scripts/check_story_plan.py CLN-01 --phase draft` — OK. Maintainer authorization 2026-12-22 recorded: finish CFG-01 and CFG-03 first, then CLN-01 and CLN-02; continue without a further approval stop unless a design decision is missing. `python3 scripts/check_story_plan.py CLN-01 --phase ready` — OK. No product code.
- **2026-12-22 / Task 1 IMPL-START:** CLN1-R01, CLN1-R02, CLN1-R03, REQ-PE-004. Test writer: Grok 4.7. Expected files: `tests/test_cln01_pack_ignores_registered_sources.py`. Planned acceptance: GET `/requirements?document=cra&repo=product` does not show section VII or a row whose adapter is `cra-xml` and whose format is `formex`; catalog bytes stay unchanged; `formex` remains the `cra-xml` adapter `source_format`.
- **2026-12-22 / Task 1 RED:** Test writer: Grok 4.7. `.venv/bin/python -m unittest tests.test_cln01_pack_ignores_registered_sources -v` — Ran 2 tests in 0.526s, FAILED (failures=1). `test_matching_catalog_row_is_not_a_pack_section`: `AssertionError: '<code>VII</code>' unexpectedly found`. The page also showed `data-adapter="cra-xml"`, `<code>cra-xml</code>`, and `formex`. `test_formex_stays_the_cra_xml_adapter_source_format` passed. That is the missing CLN-01 behavior. Review `3d4325ee-d3da-4502-a733-7df201b4af44` approved. No blocking finding. Advisory: row observation uses current markup; `formex` is asserted page-wide; locator-derived sections and catalog-document pages stay outside this file. No product code.
