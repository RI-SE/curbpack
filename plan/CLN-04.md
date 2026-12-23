# CLN-04 — Delete registered_sources.json

## Summary

- **Story:** `docs/agile/epics/25-config-cleanup-ii/stories/CLN-04-delete-registered-sources.md`
- **Goal:** Studio no longer creates, reads, or writes `registered_sources.json`. Opening the pack list, creating a pack, and adding a section do not create that file or seed CRA Annex VII or NIS2 Article 21. An old file with a matching `document_id` is not a pack section, and Studio does not write it. The four named living pages no longer say Studio creates, reads, writes, or seeds that file. Add Section still goes through the loaded Pack. Every remaining production reader and writer of the file is removed. Discovery, export, `copy_model`, and claim HTTP reuse the pack, curbpack, and working-copy models that already hold the same information.
- **Scope / exclusions:** CLN-04 only. CLN-01, CLN-02, and CLN-03 stay as they are. Do not change Pack format version 2, Pack convert, Create Pack labels, or Edit Pack Source. Do not add a Packs v2 field. Do not rewrite finished stories or `impl/`. `docs/req/pack-editor.md` is named by CLN4-R03 even though that file is a draft. Adapter id on a section stays undecided. Do not add a new Discovery, export, copy, or claim model. Do not rebuild the seeded catalog rows in memory. The unused catalog module may remain; production stops calling its file readers and writers.
- **Baseline:** Observed 2026-12-22 on `b624cc6adb55ebed6ff3984027210035b5542c35`. A workspace with no `registered_sources.json` opens GET `/requirements?repo=product`. The pack list shows Create Pack, and the workspace then contains `registered_sources.json` with documents CRA Annex VII and NIS2 Article 21 and sources VII and Art.21. POST Create Pack `House Pack` leaves that file's bytes unchanged. POST Add Section VII writes Pack `sections` `[{'id': 'VII'}]`. An old catalog whose `document_id` is `cra` does not show section VII on that pack's sections page, and the file bytes stay unchanged. GET `/requirements?document=cra-annex-vii&repo=product` still opens a catalog document page titled from CRA Annex VII. GET `/discover?repo=product` also creates the file. That Discover page lists pack `cra-xml-baseline`, posts `pack_id`, and links `/discover/claims?repo=product&pack=cra-xml-baseline`. It does not show CRA Annex VII or `cra-xml-vii`. GET `/discover/claims?repo=product&pack=cra-xml-baseline` shows REQ-A from that pack. GET `/discover/claims?repo=product&source=cra-xml-vii&timestamp=2026-10-14T080000Z` also shows REQ-A and the catalog name CRA Annex VII. POST `/discover/run` with `pack_id=cra-xml-baseline` starts a job. POST `/discover/run` with `source_id=cra-xml-vii` also starts a job. GET `/requirements/export?document=cra-xml-baseline` exports the repository pack and shows REQ-REPO. GET `/requirements/export?document=cra-annex-vii` exports the selected working copy and shows REQ-COPY and `2026-10-14T080000Z`. GET `/requirements/copy` shows the working-copy requirement and a crumb link to `/requirements?document=cra-annex-vii` named CRA Annex VII. GET `/requirements/copy?repo=product&pack=cra-xml-baseline` shows the pack requirement and a crumb to that pack. `_claims_lookup` without `source_id` returns the repository pack requirements. With `source_id=cra-xml-vii` and a timestamp it returns the same pack requirements after reading the catalog. With `source_id=cra-xml-baseline` it raises `a registered source, not cra-xml-baseline`. An old catalog file's bytes stay unchanged after Discover, pack claims, pack export, pack copy, and the pack list. `.venv/bin/python -m unittest tests.test_cln01_pack_ignores_registered_sources tests.test_cln02_empty_pack_has_no_section tests.test_cln03_create_pack tests.test_cln03_create_pack_save tests.test_requirements_catalog tests.test_cover_navigation -q` — Ran 19 tests in 5.533s, OK.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | APPROVED |
| Approved by | Maintainer 2026-12-23: kör klart CLN-04. Plan approved for implementation. Carry out the story according to the plan and story workflow. Continue autonomously through RED, GREEN, verification, review, and commit. Stop only for a real deviation from accepted requirements or another blocker. |
| Current task | Task 4 — Remaining production readers and writers stop using the file |
| Last completed task | Task 3 — Add Section still belongs to the pack |
| Last verified tests | `.venv/bin/python -m unittest tests.test_cln04_add_section_still_pack.Cln04AddSectionStillPackTest -v` — Ran 1 test, OK. Already present. |
| Last checkpoint commit | Resolve: `git log -1 --format=%H -- plan/CLN-04.md` |
| RED commit | 989e5bad0fa3c9f42835c4f12b4ecd1efc9d049f |
| Locked tests | tests/test_cln04_catalog_not_created.py |
| Test model | Grok 4.7 |
| Code model | Grok 4.7 |
| Planted fault | Restored `_registered_sources` to `ensure_catalog`. `.venv/bin/python -m unittest tests.test_cln04_catalog_not_created.Cln04CatalogNotCreatedTest -v` — Ran 1 test, FAILED. AssertionError: True is not false. Restored `load_catalog`. |
| Requirements | CLN4-R01, CLN4-R02, CLN4-R03, CLN4-R04 on the story. No approved docs/req document. CLN4-R03 names draft `docs/req/pack-editor.md`. |
| Packs v2 | `docs/reference/packs2.md` §2.1. Pack `sections` is the section list. This story adds no field. |
| Blockers | None |
| **Exact next action** | Write the remaining-catalog-readers test, observe RED, review, and lock. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| CLN4-R01 | CLN-04 opening the pack list, creating a pack, and adding a section do not create `registered_sources.json` or seed CRA Annex VII or NIS2 Article 21 | `tests/test_cln04_catalog_not_created.py` | VERIFIED |
| CLN4-R02 | CLN-04 an old catalog row whose `document_id` matches a pack id is not a section, and Studio does not write that file | `tests/test_cln04_old_catalog_not_written.py` | already present |
| CLN4-R03 | CLN-04 the four named living pages no longer say Studio creates, reads, writes, or seeds `registered_sources.json` | Manual: read those four pages after Task 5 | DRAFT |
| CLN4-R04 | CLN-04 Add Section still goes through the loaded Pack, sets dirty, save writes Pack `sections`, and reload lists the section | `tests/test_cln04_add_section_still_pack.py` | already present |
| EP-25 decision 4 | The file is not created, not read, and not written. Seeded rows go with it. | `tests/test_cln04_remaining_catalog_readers.py` plus the R01 and R02 tests | DRAFT |

## Current behavior

`Handler._get` evaluates `sources=_registered_sources(ws)` before the `/requirements` branch. `_registered_sources` calls `ensure_catalog`. A missing `registered_sources.json` is written with the seeded rows CRA Annex VII and NIS2 Article 21. `Handler._post` does the same before Create Pack and Add Section. That evaluation also runs for Discover, claim HTTP, export, and copy. Create Pack does not need that file. Add Section for a product pack already goes through the loaded Pack and writes Pack `sections`. `_add_catalog_section` still calls `ensure_catalog` first, and still writes the catalog when the id is a catalog document and not a product pack. `_catalog_model` still opens a catalog document page when the query id is a catalog document and not a product pack. Pack export still calls `ensure_catalog` and resolves a catalog document before a repository pack. `studio/pack/copy_model.py` still calls `load_catalog` to fill the working-copy crumb. `_discover_model` already lists packs from the open repository's `curbpack.json`. `_start_discover` still looks up a leftover `source_id` in `_registered_sources` when the form has no `pack_id`. Claim HTTP `_context` already uses `_pack_context` when the query names `pack`. When the query names only `source` or `source_id`, it looks up that id in the catalog list. `_claims_lookup` does the same. `_discover_sections` still iterates `_registered_sources`, and the current Discover page does not call it. CLN-01 already keeps a matching catalog row off a product pack's sections page and leaves an existing file's bytes unchanged on that open. Opening the pack list with an old catalog present also leaves those bytes unchanged. `docs/user-guides/developers.md` and `docs/user-guides/pack-developers.md` do not name `registered_sources.json`. `docs/req/pack-editor.md` REQ-PE-001 still says a missing catalog may be created with the pilot's default rows. `docs/agile/epics/02-modularize-studio/MIGRATION_COVERAGE.md` still says `ensure_catalog` writes `registered_sources.json` when the file is missing.

## Remaining-path behavior when the catalog disappears

These four paths were inspected on 2026-12-22. The smallest change reuses a model that already holds the information. No new architecture.

### Discovery

**Current pack path, already present.** GET `/discover` lists packs named in the open repository's `curbpack.json`. The Discover form posts `pack_id`. `_start_pack_discover` loads that pack's requirements from `packs_dir`. The claims link is `/discover/claims?repo=...&pack=...`. SYS-R04 already says Discover offers Requirements from Packs selected in that file. SYS-01 already says Discovery lists those packs.

**Affected when the catalog disappears.** Opening Discover currently creates `registered_sources.json` because the handler evaluates `_registered_sources`. POST `/discover/run` with leftover `source_id=cra-xml-vii` currently resolves that catalog row to adapter pack `cra-xml-baseline` and starts a job. `_discover_sections` would also lose its catalog rows; the current Discover page does not use that function.

**Smallest change.** Stop the handler seed. Keep `_discover_model`, `_discover_pack_rows`, and `_start_pack_discover`. When a Discover POST has `pack_id`, keep that pack path. When a leftover POST has `source_id` and that id is a pack named in the open repository's `curbpack.json`, use `_start_pack_discover`. Do not map `cra-xml-vii` or any other catalog source id. Do not rebuild CRA Annex VII or NIS2 Article 21 from adapters.

### Export

**Current pack path, already present.** Pack Sources **Export Pack** sends `document` equal to the pack id. After a catalog miss, `_export_document` already calls `_locate_repo_pack` and exports that repository pack directory. Observed: `document=cra-xml-baseline` shows the repository requirement REQ-REPO.

**Affected when the catalog disappears.** GET or POST `/requirements/export` currently calls `ensure_catalog`, which creates a missing file. `document=cra-annex-vii` currently finds the catalog document, takes adapter pack id `cra-xml-baseline`, and exports `selected_copy`. Observed: that URL shows working-copy requirement REQ-COPY and timestamp `2026-10-14T080000Z`. PE-11 still requires Export Pack to act on the selected working copy. VL-02 still requires ZIP export of a Pack. Those HTTP tests currently open export with `document=cra-annex-vii`.

**Smallest change.** `_export_document` stops calling `ensure_catalog` and stops reading the catalog. If `document` names a pack in the open repository, keep `_locate_repo_pack` and export that repository pack. That Pack Sources path stays. If `document` names a pack id and `selected_copy` already has a working copy for that pack id, and the open repository does not name that pack, export that selected copy. Catalog document id `cra-annex-vii` is not an export key. The PE-11 and VL-02 HTTP tests that currently open `document=cra-annex-vii` are verifying selected working-copy export. Those assertions stay, and they move to that pack-id selected-copy path. They are not dropped, and they are not retargeted to Pack Sources repository-pack export. Do not add an export model. Do not change Pack Sources **Export Pack** from the repository pack to the working copy.

### copy_model

**Current pack path, already present.** GET `/requirements/copy?repo=product&pack=cra-xml-baseline` uses `_repo_pack_copy_model`. That model sets `document_id` and `document_name` from the pack. It does not read the catalog. Observed: the page shows REQ-A and a crumb to `/requirements?document=cra-xml-baseline`.

**Affected when the catalog disappears.** GET `/requirements/copy` without a pack query currently calls `load_catalog`, and when exactly one catalog document has the selected adapter it fills the crumb. Observed: the working-copy page shows the working-copy requirement and a crumb named CRA Annex VII to `/requirements?document=cra-annex-vii`. The handler seed also creates the file when that page is opened. `load_catalog` itself does not create a missing file.

**Smallest change.** `_copy_document` stops calling `load_catalog`. When no catalog document is available, it already returns empty `document_id` and `document_name`. `_sections_crumb` already omits the crumb when those values are empty. The working-copy requirements stay. The pack copy page stays. The catalog crumb name CRA Annex VII and the catalog document URL are category 1. Opening `/requirements/copy` and seeing the selected working-copy requirements is category 2 and stays. Do not invent a new crumb target.

### Claim HTTP

**Current pack path, already present.** Claim HTTP `_context` uses `_pack_context` when the query names `pack` or `pack_id`. That path loads the pack from the repository's `curbpack.json` and `packs_dir`. Observed: GET `/discover/claims?repo=product&pack=cra-xml-baseline` shows REQ-A. `_claims_lookup` without `source_id` already loads every pack named in that `curbpack.json`.

**Affected when the catalog disappears.** `Handler._get` and `Handler._post` currently evaluate `_registered_sources` for every claim HTTP call, which creates a missing file. GET `/discover/claims?source=cra-xml-vii&timestamp=...` currently looks up that catalog row, takes adapter pack id, and shows the catalog name CRA Annex VII. `_claims_lookup` with `source_id=cra-xml-vii` currently returns the adapter pack's repository requirements. `_claims_lookup` with `source_id` equal to the pack id currently fails, because the pack id is not a catalog source id.

**Smallest change.** The handler stops calling `_registered_sources`. `claim_http.handle_get` and `handle_post` receive `sources=[]`. Claim HTTP keeps `_pack_context` when the query names a pack. When a leftover query names `source` or `source_id` and that id is a pack named in the repository's `curbpack.json`, use `_pack_context`. `_claims_lookup` uses the same pack id when `source_id` names a pack in that file. When `source_id` is absent, keep the existing all-packs lookup. Do not map `cra-xml-vii`. Do not add a claim model. Older HTTP tests that currently open `source=cra-xml-vii` to Discover, list pack claims, save a Claim, or return to Review are category 2. Those assertions stay, and they move to `pack=` or `pack_id=` for the pack named in `curbpack.json`. The catalog source id, catalog section name, and catalog job link are category 1. A leftover claim URL that moves from `source=cra-xml-vii` to a pack uses `pack=` and does not add a working-copy timestamp unless the assertion is actually about working-copy requirements. `_context` treats `pack` plus a timestamp other than the curbpack copy as `_working_copy_context`, which is a different requirement set. SYS-03 currently expects repository requirement REQ-A, not working-copy REQ-COPY, on that leftover catalog URL.

## Decisions recorded for this plan

- The story page is Accepted 2026-12-18. Maintainer message 2026-12-22: the decision to retire `registered_sources.json` stands. Update the plan so every production read and write of the file is removed. Reuse existing models where they already give the corresponding information. For Discovery, export, `copy_model`, and claim HTTP, record the concrete behaviors and the smallest change. Do not change accepted requirements or previously finished functionality. Show the updated plan and any real contract conflict before implementation. That message is authorization to plan CLN-04. Implementation waits for plan approval.
- Acceptance authority is the CLN-04 story. EP-25 decision 4 is the epic rule that the file is not created, not read, and not written. Do not create derived requirements in `docs/req/`. CLN4-R03 still updates the named draft `docs/req/pack-editor.md`.
- CLN4-R02's sections-page observation is already true after CLN-01: a matching catalog row is not a section, and opening that page does not rewrite the file. Opening the pack list with that old file present also leaves the bytes unchanged. If the R02 test already passes, record the behavior as already present and keep any earlier lock.
- CLN4-R04 is already observable after CLN-02. If that test already passes, record it as already present. Keep any earlier lock. Do not manufacture a failing test.
- Each failing task locks its own test file. A later already-present PASS does not drop an earlier lock.
- Maintainer 2026-12-23: CLN-04 may remove catalog-dependent identifiers and seeding. It may not remove working pack or working-copy functionality required by accepted stories. Before an older HTTP test is changed, each assertion is classified. Category 1 is an assertion that explicitly requires the removed catalog: seeded file, catalog document page, catalog document id `cra-annex-vii`, catalog source id `cra-xml-vii`, catalog crumb, or catalog seed bytes. Category 2 is an assertion that verifies an independent product behavior, including working-copy export, working-copy navigation, pack extract, pack claims, Discover of a pack, Claim save, and Review return. Only category 1 may be replaced as part of CLN-04. Category 2 stays, and it is verified through a catalog-independent pack or working-copy path. If an accepted behavior cannot be preserved without the catalog, stop and report that conflict. Do not change the test to get green.
- Older HTTP tests named in Task 4 are not rewritten as a block. Task 4 classifies each assertion before any edit. Do not weaken a locked CLN-01, CLN-02, or CLN-03 test. Do not rewrite a finished story.
- Finished stories and `impl/` stay as they were.
- A document id that is not a pack in the open repository is not opened from `registered_sources.json`. GET `/requirements?document=cra-annex-vii` does not read or write the file, and it does not show CRA Annex VII from the workspace catalog. `_catalog_model` already falls through to the pack sections model when the id is not a catalog document. After the catalog is unread, that pack lookup is the remaining path.

## Contract conflicts

No accepted CLN-04 criterion conflicts with removing every production read and write of the file.

No finished-story acceptance text requires Studio to keep creating, reading, or writing `registered_sources.json`. PE-02 already says a document that exists only in the workspace catalog is not a Pack Sources row. SYS-R04 already says Discover offers Requirements from Packs in `curbpack.json`. PE-12 already says Pack Sources **Export Pack** sends the pack id.

The following are leftover test or living-page contracts. They are not accepted-story conflicts. Task 4 classifies older HTTP assertions before any edit. Task 5 updates the living pages. Finished stories stay unchanged.

- `docs/req/pack-editor.md` REQ-PE-001 still says a missing catalog may be seeded. CLN4-R03 names that page and requires the seed sentence to go.
- PE11-R01 still says Pack Sources **Export Pack** identifies the selected working-copy timestamp. Observed Pack Sources export with the pack id currently shows the repository pack, not that working copy. That split exists before CLN-04. This story does not change Pack Sources **Export Pack**. Selected-copy export stays reachable by pack id and `selected_copy` when the open repository does not name that pack. PE-11 and VL-02 tests that currently reach that selected copy through `document=cra-annex-vii` keep the working-copy export assertions on that pack-id path.

If the maintainer requires catalog document id `cra-annex-vii` or catalog source id `cra-xml-vii` to keep working after the file is gone, that would conflict with EP-25 decision 4, because those ids exist only as catalog rows. This plan does not keep those ids.

No accepted pack or working-copy behavior was found that can be reached only through the catalog. Pack sections, pack extract, `/requirements/copy`, requirement edit and sign, selected-copy export by pack id, Discover by `pack_id`, and claims by `pack=` already exist. If Task 4 finds a category 2 assertion with no such path, that is a stop.

### Older HTTP assertion classification

This classification is the Task 0 record. Task 4 re-reads each file before editing it. A test method may contain both categories.

| File | Category 1 — may be replaced | Category 2 — keep, catalog-independent path |
| --- | --- | --- |
| `tests/test_requirements_catalog.py` | `ensure_catalog` seed rows; HTTP open of `document=cra-annex-vii` as a catalog document page | Create Pack HTTP, pack list, created pack `cra-annex-v`, pack file, `curbpack.json` packs |
| `tests/test_cover_navigation.py` | Existing-catalog fixture bytes as a catalog contract; crumb `CRA Annex VII` to `document=cra-annex-vii`; catalog sections title; extract-dialog `document_id` `cra-annex-vii` | Cover links; empty workspace has no product pack list; pack list for pack `house`; existing catalog file is not rewritten, which is also CLN4-R02; `/requirements/copy` still opens |
| `tests/test_requirements_ui.py` | `document=cra-annex-vii` as the page key | Pack list; Pack Editor extract, signed counts, selected copy timestamp, extract job, requirement edit and sign. The fixture repository pack is `house-policy`, while those working-copy observations currently appear on the catalog document page for `cra-xml-baseline`. Move the working-copy observations to `/requirements/copy` and `/requirements/requirement/`. Pack extract stays on a pack sections page for a pack named in `curbpack.json`. |
| `tests/test_requirements_export.py` | `document=cra-annex-vii` as the export key | PE-11 selected working-copy export, missing selection, overwrite, signature readings, ZIP is not this file. Keep those assertions on `document=cra-xml-baseline` when the open repository does not name that pack. `test_open_repository_pack_exports_by_pack_id` already uses a pack id. `test_pack_sources_row_submits_export_for_that_document` uses pack id `cra-annex-vii` in `curbpack.json`, which is a pack id, not the catalog document |
| `tests/test_vl02_exchange.py` | `document=cra-annex-vii` on the ZIP export HTTP test | ZIP export of the selected working copy. Keep that assertion on the pack-id selected-copy path. Import, compare, and ownership tests already use pack and working-copy URLs |
| `tests/test_sys03_door.py` | Catalog-only document `catalog-only` must not appear; leftover `source=cra-xml-vii` | Empty product views until a repository is open; Discover, claims, Discover run, Claim save, and `claims_dir` isolation. Move leftover GET queries to `pack=cra-xml-baseline` without a working-copy timestamp. Move Discover and Claim-save posts from `source_id=cra-xml-vii` to `pack_id=cra-xml-baseline`. |
| `tests/test_discover_claims_ui.py` | Renderer fixtures that pass catalog `source_id` into a page model, when the assertion is the catalog name or hidden catalog field | HTTP Discover-to-Claim workflow, requirement page, feedback, checks, Claim save. Move HTTP queries to `pack=cra-xml-baseline` without a working-copy timestamp unless the assertion is about working-copy requirements. Move posts to `pack_id=cra-xml-baseline`. |
| `tests/test_claims_binding_ui.py` | Discover POST `source_id=cra-xml-vii` and the finished-job link that still names that catalog source | Discover lists the pack; Discover run finds REQ-A and REQ-B; Claim save; pack claims link already uses `pack=cra-xml-baseline` |
| `tests/test_vl04_claim_binding.py` | Catalog `source_id` on Discover feedback and rebind posts | Claim binding, rebind, and Discover claim page. Move those posts and the claim URL to the pack path |
| `tests/test_review_coverage_ui.py` | Query `source=cra-xml-vii` | Review popup coverage on the claim requirement page. Move the query to `pack=` |
| `tests/test_rev03_review.py` | Query and form `source=cra-xml-vii` | Review return_to, Discover from Review, Claim write. Move to `pack=` |
| `tests/test_review_ux.py` | Query `source=cra-xml-vii` | Re-Discover dialog rules. Move to `pack=` |
| `tests/test_review_discover_again.py` | Query `source=cra-xml-vii` | Re-Discover dialog contents and claim link. Move to `pack=` |
| `tests/test_review_replace_flow.py` | Context `source_id=cra-xml-vii` | Replace Claim, Check, and Sign. Move the context to the pack id |

Not catalog HTTP readers, and not rewritten as catalog tests: `tests/test_discover_feedback.py` and `tests/test_discover_repos.py` store `source_id` as a file key; `tests/test_rel02_update_process.py` and `tests/test_rel02_update_dialog.py` write an unused empty catalog fixture; `tests/test_ad03_cra_annex_viii.py`, `tests/test_cra_vii_compare.py`, and `tests/test_formex_provisions_cra.py` name CRA Annex VII as regulation text; `tests/test_pilot_pack_selection.py` asserts Discover does not show CRA Annex VII. Locked `tests/test_cln01_pack_ignores_registered_sources.py` and `tests/test_cln02_empty_pack_has_no_section.py` stay unchanged.

## Tasks

### Task 0 — derive and approve requirements and plan

**Inputs / contracts:** CLN-04 story; EP-25; `docs/reference/packs2.md` §2.1; `studio/pack/impl/catalog.py`; `studio/pack/catalog_model.py`; `studio/pack/pack_export.py`; `studio/pack/copy_model.py`; `studio/claim/discover_model.py`; `claims/ui/http.py`; `app/server.py`; the four living pages.
**Change files:** `plan/CLN-04.md`.
**Acceptance / stop:** requirements traced; remaining-path behaviors recorded; older HTTP assertions classified; contract conflicts recorded; plan reviewed. Task 1 may proceed after plan approval.

- [x] Requirements derived from the story.
- [x] Baseline observed.
- [x] Remaining-path behaviors and smallest changes recorded.
- [x] Plan review of this updated draft complete.
- [x] Older HTTP assertions classified after the 2026-12-23 maintainer rule.
- [x] Plan review of the 2026-12-23 classification complete.
- [x] Maintainer approval recorded after the plan review.

### Task 1 — The file is not created

**Requirements:** CLN4-R01
**Files:** `tests/test_cln04_catalog_not_created.py`; `app/server.py` `Handler._get` and `Handler._post` evaluation of `_registered_sources`; `_add_catalog_section` `ensure_catalog` and `save_catalog`. Remaining Discovery, export, copy, and claim readers that still open the file wait for Task 4, except the handler seed that runs during the R01 When.
**Test first:** `.venv/bin/python -m unittest tests.test_cln04_catalog_not_created.Cln04CatalogNotCreatedTest -v`. The test opens the pack list, creates a pack, and adds a section. Expected RED: after those actions `registered_sources.json` exists and contains CRA Annex VII and NIS2 Article 21.
**Validation:** `.venv/bin/python -m unittest tests.test_cln04_catalog_not_created tests.test_cln03_create_pack tests.test_cln03_create_pack_save tests.test_cln02_empty_pack_has_no_section -v`. Do not run `make test` in this step.
**Stop if:** the file is created after any of those three actions; the seeded rows are written; or Add Section writes the catalog in place of Pack `sections`.

- [x] RED observed for the intended behavior.
- [x] Test reviewed against the story and committed as the lock.
- [x] Code written with locked test paths unchanged.
- [x] One planted fault was caught by the locked test and then reverted.
- [x] Minimal implementation and GREEN verified.
- [x] Relevant regressions and code review complete.
- [x] Checkpoint saved and the green commit created.

### Task 2 — An old file is not read or written

**Requirements:** CLN4-R02
**Files:** `tests/test_cln04_old_catalog_not_written.py`. Do not edit `tests/test_cln04_catalog_not_created.py`.
**Test first:** `.venv/bin/python -m unittest tests.test_cln04_old_catalog_not_written.Cln04OldCatalogNotWrittenTest -v`. The fixture writes an old catalog whose `document_id` matches pack `cra`. The test opens that pack's sections page. Expected: the matching row is not a section, and the file bytes stay unchanged. Extra checks that later pack-list, Create Pack, or Add Section actions do not rewrite the file are allowed. They do not replace the sections-page observation. If every R02 observation already passes, record already present and keep the Task 1 lock.
**Validation:** `.venv/bin/python -m unittest tests.test_cln04_catalog_not_created tests.test_cln04_old_catalog_not_written tests.test_cln01_pack_ignores_registered_sources -v`. Do not run `make test` in this step.
**Stop if:** the matching catalog row is shown as a section; or Studio writes the old file.

- [x] RED observed for the intended behavior, or already-present PASS recorded.
- [x] When a new test was added and failed: it was reviewed against the story and committed as the lock.
- [x] Code written with locked test paths unchanged, if a lock exists.
- [x] One planted fault was caught by the locked test and then reverted, or not applicable.
- [x] Minimal implementation and GREEN verified, or already present.
- [x] Relevant regressions and code review complete.
- [x] Checkpoint saved and the green commit created, if code changed.

### Task 3 — Add Section still belongs to the pack

**Requirements:** CLN4-R04
**Files:** `tests/test_cln04_add_section_still_pack.py`. Production files only if Add Section no longer goes through the loaded Pack.
**Test first:** `.venv/bin/python -m unittest tests.test_cln04_add_section_still_pack.Cln04AddSectionStillPackTest -v`. Expected: PASS if Add Section already loads the Pack, sets dirty, saves `sections` on `pack.json`, and lists the section after reload. If any of those observations fail, RED for that missing Pack path.
**Validation:** `.venv/bin/python -m unittest tests.test_cln04_add_section_still_pack tests.test_cln02_empty_pack_has_no_section -v`. Do not run `make test` in this step.
**Stop if:** Add Section writes `registered_sources.json` in place of Pack `sections`; dirty stays false; or reload does not list the section.

- [x] RED observed for the intended behavior, or already-present PASS recorded.
- [x] When a new test was added and failed: it was reviewed against the story and committed as the lock.
- [x] Code written with locked test paths unchanged, if a lock exists.
- [x] One planted fault was caught by the locked test and then reverted, or not applicable.
- [x] Minimal implementation and GREEN verified, or already present.
- [x] Relevant regressions and code review complete.
- [x] Checkpoint saved and the green commit created, if code changed.

### Task 4 — Remaining production readers and writers stop using the file

**Requirements:** CLN4-R01, CLN4-R02; EP-25 decision 4
**Files:** `studio/pack/catalog_model.py` `_catalog_model` and `_add_catalog_section`; `studio/pack/pack_export.py` `_export_document`; `studio/pack/copy_model.py` `load_catalog`; `studio/claim/discover_model.py` `_start_discover`; `claims/ui/http.py` catalog `source_id` lookup; `app/server.py` `_registered_sources`, `_discover_sections`, and `_claims_lookup`; `tests/test_cln04_remaining_catalog_readers.py`; older HTTP tests named in the classification table. Do not edit locked CLN-01, CLN-02, CLN-03, or CLN-04 acceptance files. Do not rewrite feedback unit tests that only store `source_id` as a file key.
**Test first:** `.venv/bin/python -m unittest tests.test_cln04_remaining_catalog_readers.Cln04RemainingCatalogReadersTest -v`. The test starts from a workspace with no `registered_sources.json`. It opens Discover, pack claims, pack export, working-copy `GET /requirements/copy`, leftover `POST /discover/run` with `source_id`, leftover claim HTTP `source` or `source_id`, `_claims_lookup` with `source_id`, and a leftover catalog document URL. After those actions the file is still absent. A second observation writes an old `registered_sources.json` whose document is CRA Annex VII and whose source is `cra-xml-vii`. With that old file present, the test opens working-copy `GET /requirements/copy`, leftover `GET /requirements?document=cra-annex-vii`, leftover export `document=cra-annex-vii`, leftover Discover `source_id=cra-xml-vii`, leftover claim `source=cra-xml-vii`, and `_claims_lookup` with that source id. Those catalog identifiers are not resolved from the file. The working-copy crumb does not come from that file. The file bytes stay unchanged. Pack Discover, pack claims, Pack Sources export, pack copy, and selected-copy export by pack id still work. Expected RED: one of those leftover actions creates or reads `registered_sources.json`, a leftover catalog identifier still resolves from the old file, the working-copy crumb still names CRA Annex VII from the old file, or a pack path that already works today stops working. Then run the named older tests and classify each failing assertion as category 1 or category 2 before any older test is edited. Expected: category 1 failures still require the catalog seed, a catalog-document page, `document=cra-annex-vii`, or `source=cra-xml-vii`. Category 2 failures are accepted pack or working-copy behavior that must move to a catalog-independent path.
**Validation:** The remaining-path test, the named older tests, and the earlier CLN-04 acceptance tests. Pack Discover, pack claims, Pack Sources export, pack copy, pack extract, working-copy requirement edit, and selected-copy export by pack id still work. Selected-copy export still works by pack id when the open repository does not name that pack. Do not run `make test` in this step.
**Stop if:** Studio still creates, reads, or writes `registered_sources.json`; a pack Discover, pack claims, Pack Sources export, pack copy, pack extract, or working-copy path required by an accepted story stops working; selected-copy export becomes unreachable when no repository pack is named; a category 2 assertion is dropped or weakened; a category 2 assertion has no catalog-independent path; an older test is changed to keep the file; a locked acceptance test is edited; or a finished story is rewritten.

- [x] RED observed for the intended behavior.
- [x] Test reviewed against the story and committed as the lock.
- [ ] Code written with locked test paths unchanged.
- [ ] One planted fault was caught by the locked test and then reverted.
- [ ] Minimal implementation and GREEN verified.
- [ ] Older HTTP assertions classified as category 1 or category 2 before any older test edit.
- [ ] Category 1 assertions replaced. Category 2 assertions kept on a catalog-independent pack or working-copy path.
- [ ] Relevant regressions and code review complete.
- [ ] Checkpoint saved and the green commit created.

### Task 5 — Living pages no longer name the file

**Requirements:** CLN4-R03
**Files:** `docs/user-guides/developers.md`; `docs/user-guides/pack-developers.md`; `docs/req/pack-editor.md`; `docs/agile/epics/02-modularize-studio/MIGRATION_COVERAGE.md`.
**Test first:** Manual read of those four pages. Expected current state: the two guides already omit the file; REQ-PE-001 still says a missing catalog may be created with the pilot's default rows; MIGRATION_COVERAGE still says `ensure_catalog` writes `registered_sources.json`. After the change, none of the four pages says Studio creates, reads, or writes `registered_sources.json`, and none says a missing file is seeded with CRA Annex VII or NIS2 Article 21. The MIGRATION_COVERAGE read checks every remaining sentence that says Studio creates, reads, writes, or seeds the file. Finished stories and `impl/` stay unchanged.
**Validation:** Manual read recorded in the work log. After this last story step, `make test` once outside the sandbox.
**Stop if:** a named page still says Studio creates, reads, writes, or seeds that file; a remaining reader still contradicts those pages; or a finished story or `impl/` file is rewritten.

- [ ] Manual acceptance step recorded.
- [ ] Living pages updated.
- [ ] Manual read confirms CLN4-R03.
- [ ] Full suite run once after this last story step.
- [ ] Checkpoint saved.

## Work log

- **2026-12-22 / Task 0:** CLN-03 is DONE and archived. Read CLN-04, EP-25, Packs v2 §2.1, `studio/pack/impl/catalog.py`, `studio/pack/catalog_model.py`, `app/server.py` `_registered_sources`, and the four living pages. Observed: GET `/requirements?repo=product` creates `registered_sources.json` with CRA Annex VII and NIS2 Article 21. Create Pack leaves that file. Add Section writes Pack `sections`. An old matching catalog row is not a pack section, and that open leaves the bytes unchanged. Opening the pack list with that old file present also leaves the bytes unchanged. GET `/requirements?document=cra-annex-vii&repo=product` still opens the catalog document page. Baseline: `.venv/bin/python -m unittest tests.test_cln01_pack_ignores_registered_sources tests.test_cln02_empty_pack_has_no_section tests.test_cln03_create_pack tests.test_cln03_create_pack_save tests.test_requirements_catalog tests.test_cover_navigation -q` — Ran 19 tests in 5.533s, OK. OPEN-1 and OPEN-2 recorded. No product code.
- **2026-12-22 / Task 0 plan review:** Independent review [Review CLN-04 draft plan](b7162889-ee6d-4c7e-bbca-5ab7450964ef) returned Issues Found. Blocking: Task 1 test must perform pack list, Create Pack, and Add Section; Task 1 must stop the handler seed that runs during that When, without waiting on OPEN-2; remaining readers need a post-decision task before living pages and `make test`; `make test` must run after that last step, not in Task 4. Plan updated for those four findings. Advisory folded in: Task 2 keeps the sections-page observation; `copy_model.load_catalog` is named; Task 4 reads every remaining MIGRATION_COVERAGE sentence. Directed re-review next. No product code.
- **2026-12-22 / Task 0 plan re-review:** Directed re-review found findings 1, 2, and 4 resolved. Remaining blocking: living pages were still scheduled before remaining readers. Plan updated: Task 4 implements the decided remaining-path behavior; Task 5 updates the living pages and then runs `make test`. No second full review. No product code.
- **2026-12-22 / Task 0 draft check:** `python3 scripts/check_story_plan.py CLN-04 --phase draft` — OK. Waiting for maintainer approval and decisions on OPEN-1 and OPEN-2. No product code.
- **2026-12-22 / Task 0 remaining-path observations:** Maintainer: retirement of `registered_sources.json` stands; remove every production read and write; reuse existing models; report Discovery, export, `copy_model`, and claim HTTP behaviors; propose the smallest change; do not change accepted requirements or finished functionality. Observed on the same HEAD: GET `/discover?repo=product` creates the file; the Discover page lists pack `cra-xml-baseline` and does not show CRA Annex VII. Pack claims URL shows REQ-A. Leftover `source=cra-xml-vii` claims URL shows REQ-A and CRA Annex VII. Pack export shows the repository requirement. Catalog document export shows the working-copy requirement and timestamp. Working-copy copy shows a CRA Annex VII crumb. Pack copy shows a pack crumb. `_claims_lookup` without `source_id` returns repository requirements; with `cra-xml-vii` it reads the catalog; with the pack id it raises. OPEN-1 and OPEN-2 are replaced by the recorded remaining-path changes. No product code.
- **2026-12-22 / Task 0 updated-plan review:** Independent review [Review CLN-04 draft plan](e3ac4c99-48e2-460b-9f48-dbd837c294ee) returned Issues Found. Blocking: Task 4 remaining-path test must observe leftover `source_id` Discover POST, claim HTTP `source`/`source_id`, `_claims_lookup`, and working-copy copy, not only pack paths; Task 4 must keep RED, lock, GREEN, planted fault, review, and commit; Task 4 must name the older HTTP tests that still use catalog document or source ids. Plan updated for those three findings. Advisory folded in: claim HTTP receives `sources=[]`; leftover claim tests that move to `pack=` do not add a working-copy timestamp. Directed re-review next. No product code.
- **2026-12-22 / Task 0 updated-plan re-review:** Directed re-review [Re-review CLN-04 plan fixes](854a46fa-ed8c-4776-8de0-b344a670e53e) found findings 2 and 3 resolved. Remaining blocking: working-copy copy with no file cannot show that `load_catalog` stopped reading, because that call does not create a missing file. Plan updated: Task 4 also opens working-copy copy against an old catalog, requires the crumb not to come from that file, and requires the bytes to stay unchanged. No second full review. No product code.
- **2026-12-22 / Task 0 draft check:** `python3 scripts/check_story_plan.py CLN-04 --phase draft` — OK. Waiting for maintainer approval of `plan/CLN-04.md`. No product code.
- **2026-12-23 / Task 0 classification rule:** Maintainer: CLN-04 may remove catalog-dependent identifiers and seeding, and may not remove working pack or working-copy functionality required by accepted stories. Before older HTTP tests change, distinguish assertions that require the removed catalog from assertions that verify independent product behavior. Only the first category may be replaced. The second stays on a catalog-independent path. If an accepted behavior cannot be preserved without the catalog, report that conflict and do not change the test to get green. Classified the named older HTTP tests against PE-11, VL-02, PE-04, CLN-02, SYS-03, and the current pack, copy, export, and claim paths. No accepted behavior was found that exists only through the catalog. Plan updated. `python3 scripts/check_story_plan.py CLN-04 --phase draft` — OK. No product code.
- **2026-12-23 / Task 0 classification review:** Independent review [Review CLN-04 draft plan](0dd9ec25-3855-490f-bb90-ee18d95e2438) returned Issues Found. Blocking: Task 4 remaining-path test can go GREEN while an old catalog is still read, because leftover catalog ids are observed only when the file is absent. Plan updated: with an old catalog present, leftover document, export, Discover, claim, and `_claims_lookup` identifiers are not resolved from that file, and the bytes stay unchanged. Advisory folded in: `test_requirements_ui.py` working-copy observations move to `/requirements/copy` and the requirement editor; leftover claim queries use `pack=` without a working-copy timestamp unless the assertion is about working-copy requirements; SYS-03 posts use `pack_id=`. Directed re-review next. No product code.
- **2026-12-23 / Task 0 classification re-review:** Directed re-review [Re-review CLN-04 plan fix](75de01e0-7f38-4b07-b404-149cfeb84dc1) found the unread-catalog finding resolved. No correction-caused failure. No second full review. `python3 scripts/check_story_plan.py CLN-04 --phase draft` — OK. Waiting for maintainer approval. No product code.
- **2026-12-23 / Task 0 approval:** Maintainer: kör klart CLN-04. Plan status APPROVED. Next: Task 1 RED. No product code.
- **2026-12-23 / Task 1 RED:** IMPL-START. CLN4-R01. Test writer Grok 4.7. `.venv/bin/python -m unittest tests.test_cln04_catalog_not_created.Cln04CatalogNotCreatedTest -v` — Ran 1 test, FAILED. `AssertionError: True is not false` at `self.assertFalse(catalog.exists())`. The pack list, Create Pack, and Add Section When had already succeeded. The failure is the missing behavior: opening those actions creates `registered_sources.json`. Independent test review [Review CLN-04 RED test](8e791631-cb60-44bc-8c78-721c21daf8ac) found no blocking findings. Advisory: the seeded-row check after `assertFalse(catalog.exists())` is unreachable; file absence already covers that And. Lock next.
- **2026-12-23 / Task 1 lock:** RED commit `989e5bad0fa3c9f42835c4f12b4ecd1efc9d049f`. That commit also included previously staged catalog-archive renames. Locked path `tests/test_cln04_catalog_not_created.py`.
- **2026-12-23 / Task 1 GREEN:** Code writer Grok 4.7. `_registered_sources` loads the catalog and does not seed. Pack Add Section no longer calls `ensure_catalog` first. `.venv/bin/python -m unittest tests.test_cln04_catalog_not_created tests.test_cln03_create_pack tests.test_cln03_create_pack_save tests.test_cln02_empty_pack_has_no_section -v` — Ran 11 tests, OK. Planted fault: restored `ensure_catalog` in `_registered_sources`; locked test FAILED with `AssertionError: True is not false`; restored `load_catalog`. Independent code review [Review CLN-04 Task 1 code](318db156-a4e6-49f6-b164-2e2fbc17c837) found no blocking findings. Advisory: remaining catalog seed and write wait for Task 4. Locked test unchanged. Green commit `739bd16cf6c5ce95a383b2c067c9fa692a609fa9`.
- **2026-12-23 / Task 2 already present:** CLN4-R02. `.venv/bin/python -m unittest tests.test_cln04_old_catalog_not_written.Cln04OldCatalogNotWrittenTest -v` — Ran 1 test, OK. Opening pack `cra` sections with an old matching catalog row does not show VII or CRA Annex VII, and the file bytes stay unchanged. No new lock. Task 1 lock kept. No product code. Evidence commit `fd283bea0f2946804379579888c24fee92a32136`.
- **2026-12-23 / Task 3 already present:** CLN4-R04. `.venv/bin/python -m unittest tests.test_cln04_add_section_still_pack.Cln04AddSectionStillPackTest -v` — Ran 1 test, OK. Add Section still loads Pack, sets dirty, writes `sections` on `pack.json`, and reload lists Art.1. The file is not created. No new lock. No product code. Evidence commit `e4c6e5f345e68f0ee217fd586f925465ef2c6ad3`.
- **2026-12-23 / Task 4 RED:** IMPL-START. EP-25 decision 4. Test writer Grok 4.7. `.venv/bin/python -m unittest tests.test_cln04_remaining_catalog_readers.Cln04RemainingCatalogReadersTest -v` — Ran 1 test, FAILED. `AssertionError: ModelError not raised` at `_claims_lookup` with `source_id=cra-xml-vii`. The failure is the missing behavior: a remaining path still creates or reads `registered_sources.json`, so that catalog source id still resolves. Independent test review [Review CLN-04 Task 4 RED](408560c0-3d07-4863-94ad-f417c2ddf9e3) found no blocking findings. Lock next.
