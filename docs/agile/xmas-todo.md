# Christmas todo

Work that is already specified. One item at a time. Local commits. No push. What is still waiting is listed below.

Behavior changes that remain on this branch follow the locked-test split in [the testing policy](../../policies/testing.md). The bound, recorded before those stories are implemented, is an empty code-writer diff on the locked tests, a recorded red commit, and a planted fault the locked test caught. Status-only items do not write that evidence. Defect counts and time are written down separately.

The Check page already opens the chosen repository. Paths stay `packs_dir`, `claims_dir`, `results_dir`, and `reports_dir`. Do not bring back the old single `curbpack` key. CHK-01 is updated to that page. The rest of the story is the inventory below.

## Do

1. **CHK-01.** DONE 2026-12-11, `impl/CHK-01.md`. On the Check page that already exists:
   - The Current Project dialog edits the four directories. Save appears after a change. A missing `curbpack.json` opens the same dialog filled with the created defaults, and Save is shown because a missing file is a change. The project page does not keep a second form for those fields.
   - Each pack row names the version that would be used. A row that cannot resolve one keeps `missing` and names no version.
   - The pack card shows `requirements`, or `exclude_requirements`, or that neither key is set. Check does not edit those lists.
   - The same card lists the Claim files in `claims_dir`.
   - The Checks performed row shows the commit next to the outcome. A dirty tree is not labeled clean.
2. **SYS-01.** Daniel sits with `../cyberready-test-product`. One run with one passing Claim, one Claim whose file is absent, and one Claim skipped with a reason (`curbcheck -j --skip claim-id=reason`). Then Sign that run and leave the signed report with it. Write down the setup, what was expected, what happened, and any failure. The story is not authorization to add product behavior.
3. **Nästa klick (DOC-06).** One run edits every Still row and does not stop between them: DOC6-06, DOC6-14, DOC6-16, DOC6-18, DOC6-21, DOC6-23, DOC6-32, DOC6-34, DOC6-35, DOC6-36. The inherited requirement ids stay. DOC6-22, DOC6-24, and DOC6-25 are not pages in this tree. Do not add them.
4. **PE-08.** DONE 2026-12-11, `impl/PE-08.md`. On the Requirements list, a requirement that is in the Pack and absent from the latest extract shows a `retired?` button in the Changes cell. The button opens a dialog: the requirement can no longer be found in the legal text. Close writes nothing. The button does not open the compare form. The file beside `pack.json` stays.
5. **PE-02.** DONE 2026-12-11, `impl/PE-02.md`. On Pack Sources, an id in `packs` that cannot resolve to one version shows that id and `missing`. The row does not say `manual` and has no Edit Sections, Edit Pack Source, or Export. The id stays in `curbpack.json`.
6. **PE-12.** DONE 2026-12-11, `impl/PE-12.md`. Remove the legacy Publish page, POST `/requirements/seal`, POST `/requirements/publish`, `publish_pack`, and `list_publication_blockers`. The copy page does not link there. ZIP export and import stay. Signing a Requirement stays. `seal_pack_directory` stays for a caller that seals a directory. Reading an existing `published/` directory stays.
7. **Status only.** Mark done, no new behavior:
   - **SYS-05.** Moved to `epics/01-pack-editor/stories/done/`. The installer is published, including on `2026-12-10-Pilot`. The manual install-guide walk was not run. Closed 2026-12-10.
   - **SYS-03.** Moved to `epics/01-pack-editor/stories/done/`. Extract writes `.curbpack/extract/<pack>/<section>`. Accept writes the Requirement beside `pack.json`. Drop removes only the slot. Evidence: `test_extract_of_a_repo_pack_is_accepted_into_that_pack`, Ran 1 test, OK.
   - **CHK-02, CHK-03, CHK-04.** Moved to `epics/01-pack-editor/stories/done/`. The 2026-12-08 run on `cyberready-test-product` is 13 Claims, `exist` and `contents` with the configured arguments, 15 pass and 4 fail. A missing file fails with a detail (`SECURITY.md is absent`). The run records `curbcheck` 0.0.1a, commit `a51ff1a`, and `worktree: dirty`. Each new run is its own directory. Review shows pass, fail and skipped separately, and a skip without a reason is rejected. A result names the Claim, Requirement, Pack, check arguments and evidence path.
   - **SYS-04.** The key is already `search_hints`. A file that still has `hunt` is rejected. The story was already that text. Not edited 2026-12-10.
   - **SYS-02.** `tests/cs/` stays the cybersecurity suite. `make test` does not collect it. The story was already that text. Not edited 2026-12-10.
   - **FMT-01.** Story updated 2026-12-10 to the integer version in the code. Load does not write. Convert writes version 1 for one older file. Nothing left in the product. A later step 1 to 2 is a new story.
   - **REV-01.** Story updated 2026-12-10. The report is the selected run. Sign writes it in that Check directory. A new Check leaves a signed report in place. Nothing left.
   - **PE-02 resolved row.** A resolved pack is one Pack Sources row. The `missing` mark is item 5.
   - **PE-08 compare form.** The compare form is the review. The 28 October Save popup stays withdrawn. The Retired mark is item 4.

## Waiting on a decision

- **DOC-04.** Implemented on `main` (schemas + authority tests). Status close is Sprint A in `plan/pre-fastapi-sprints.md` — not a second contract.
- **PE-05.** Still draft, not approved. The Sections page meaning is [PE-05](epics/01-pack-editor/stories/done/PE-05-add-source.md). PE-07 is closed as covered by PE-08 and PE-09.
- **Export Pack on an open repository.** Fixed. A Pack Sources row still sends the pack id as `document`. When that id is not a catalog document, export reads the pack in the open repository. A catalog document id still exports the selected working copy. `tests/test_requirements_export.py` `test_open_repository_pack_exports_by_pack_id`.
- **SYS-02.** Decided. `tests/cs/` stays as the cybersecurity suite. Not a release blocker.

## Not this Christmas

EP-02 HTTP migration (**FastAPI / ARCH-01**) is **parked** until after Christmas on branch `DanielFl/arch01-fastapi`. Do not merge it. See [plan/ARCH-01.md](../../plan/ARCH-01.md) and the safe pre-FastAPI sprints in [plan/pre-fastapi-sprints.md](../../plan/pre-fastapi-sprints.md). Stage 4 Pydantic (ARCH-02) is already on `main`.

EP-03, EP-08, EP-09 (beyond status closure), EP-12, EP-14, and EP-15 Update Pack were aligned to the code on 2026-12-11. They are not on the Do list. `open-repo.json` and `product_repos.json` stay in `~/curbpack-studio/workspace` for a checkout and a frozen app. EP-13 is finished. The three leftover sentences are DOC-06 row DOC6-23. The answers from that pass are in the stories. FMT-01 is the only file-format work on the list above (status close in Sprint A).
