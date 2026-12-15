# Christmas todo

Work that is already specified. One item at a time. Local commits. No push. What is still waiting is listed below.

Behavior changes that remain on this branch follow the locked-test split in [the testing policy](../../policies/testing.md). The bound, recorded before those stories are implemented, is an empty code-writer diff on the locked tests, a recorded red commit, and a planted fault the locked test caught. Status-only items do not write that evidence. Defect counts and time are written down separately.

The Check page already opens the chosen repository. Paths stay `packs_dir`, `claims_dir`, `results_dir`, and `reports_dir`. Do not bring back the old single `curbpack` key. CHK-01 is updated to that page. The rest of the story is the inventory below.

Status paperwork for Sprint A–B (and DOC-06 / EP-04 / EP-09 / EP-14 / EP-15 file-format) lives on branch `DanielFl/pre-fastapi-sprints`. Do not commit that paperwork on `main`. FastAPI stays on `DanielFl/arch01-fastapi`.

## Do

1. **CHK-01.** DONE 2026-12-11, `impl/CHK-01.md`. On the Check page that already exists:
   - The Current Project dialog edits the four directories. Save appears after a change. A missing `curbpack.json` opens the same dialog filled with the created defaults, and Save is shown because a missing file is a change. The project page does not keep a second form for those fields.
   - Each pack row names the version that would be used. A row that cannot resolve one keeps `missing` and names no version.
   - The pack card shows `requirements`, or `exclude_requirements`, or that neither key is set. Check does not edit those lists.
   - The same card lists the Claim files in `claims_dir`.
   - The Checks performed row shows the commit next to the outcome. A dirty tree is not labeled clean.
2. **SYS-01.** Sitting 2026-12-11 is recorded on the story. Checklist: [plan/SYS-01-sitting-checklist.md](../../plan/SYS-01-sitting-checklist.md). **Needs your OK** (or one fresh sitting) before Status DONE and move to `stories/done/`. Not authorization to add product behavior.
3. **DOC-06.** DONE 2026-12-11 (Nästa klick). All former Still rows are Checked. Epic EP-04 marked FINISHED 2026-12-15.
4. **PE-08.** DONE 2026-12-11, `impl/PE-08.md`. On the Requirements list, a requirement that is in the Pack and absent from the latest extract shows a `retired?` button in the Changes cell. The button opens a dialog: the requirement can no longer be found in the legal text. Close writes nothing. The button does not open the compare form. The file beside `pack.json` stays.
5. **PE-02.** DONE 2026-12-11, `impl/PE-02.md`. On Pack Sources, an id in `packs` that cannot resolve to one version shows that id and `missing`. The row does not say `manual` and has no Edit Sections, Edit Pack Source, or Export. The id stays in `curbpack.json`.
6. **PE-12.** DONE 2026-12-11, `impl/PE-12.md`. Remove the legacy Publish page, POST `/requirements/seal`, POST `/requirements/publish`, `publish_pack`, and `list_publication_blockers`. The copy page does not link there. ZIP export and import stay. Signing a Requirement stays. `seal_pack_directory` stays for a caller that seals a directory. Reading an existing `published/` directory stays.
7. **Status only.** Mark done, no new behavior:
   - **SYS-05.** Moved to `epics/01-pack-editor/stories/done/`. The installer is published, including on `2026-12-10-Pilot`. The manual install-guide walk was not run. Closed 2026-12-10.
   - **SYS-03.** Moved to `epics/01-pack-editor/stories/done/`. Extract writes `.curbpack/extract/<pack>/<section>`. Accept writes the Requirement beside `pack.json`. Drop removes only the slot. Evidence: `test_extract_of_a_repo_pack_is_accepted_into_that_pack`, Ran 1 test, OK.
   - **CHK-02, CHK-03, CHK-04.** Moved to `epics/01-pack-editor/stories/done/`. The 2026-12-08 run on `cyberready-test-product` is 13 Claims, `exist` and `contents` with the configured arguments, 15 pass and 4 fail. A missing file fails with a detail (`SECURITY.md is absent`). The run records `curbcheck` 0.0.1a, commit `a51ff1a`, and `worktree: dirty`. Each new run is its own directory. Review shows pass, fail and skipped separately, and a skip without a reason is rejected. A result names the Claim, Requirement, Pack, check arguments and evidence path.
   - **SYS-04.** The key is already `search_hints`. A file that still has `hunt` is rejected. The story was already that text. Not edited 2026-12-10.
   - **SYS-02.** `tests/cs/` stays the cybersecurity suite. `make test` does not collect it. The story was already that text. Not edited 2026-12-10.
   - **FMT-01.** DONE 2026-12-15. Moved to `epics/15-file-format-versions/stories/done/`. EP-15 file-format FINISHED. Nothing left in the product. A later step 1 to 2 is a new story.
   - **DOC-04.** DONE 2026-12-15. Moved to `epics/01-pack-editor/stories/done/`. Schemas + authority tests on `main` (`tests/test_doc04_*`, `models/schema/`).
   - **ARCH-02.** DONE. Moved to `epics/02-modularize-studio/stories/done/`. Evidence: `impl/ARCH-02.md`.
   - **EP-09 / TL-01…TL-08.** DONE 2026-12-15. All moved to `stories/done/`. Epic CLOSED.
   - **REV-01.** Story updated 2026-12-10. The report is the selected run. Sign writes it in that Check directory. A new Check leaves a signed report in place. Nothing left.
   - **PE-02 resolved row.** A resolved pack is one Pack Sources row. The `missing` mark is item 5.
   - **PE-08 compare form.** The compare form is the review. The 28 October Save popup stays withdrawn. The Retired mark is item 4.

## Waiting on you

- **SYS-01.** Accept the 2026-12-11 sitting (or re-run the checklist). Then agent closes the paper.
- **PE-05.** Still draft, not approved. The Sections page meaning is [PE-05](epics/01-pack-editor/stories/done/PE-05-add-source.md). PE-07 is closed as covered by PE-08 and PE-09.

## Not this Christmas

EP-02 HTTP migration (**FastAPI / ARCH-01**) is **parked** until after Christmas on branch `DanielFl/arch01-fastapi`. Do not merge it. See [plan/ARCH-01.md](../../plan/ARCH-01.md) and the safe pre-FastAPI sprints in [plan/pre-fastapi-sprints.md](../../plan/pre-fastapi-sprints.md). Stage 4 Pydantic (ARCH-02) is already on `main`.

EP-03 (beyond SEC-02), EP-12 (container), and EP-15 Update Pack remain out of the Christmas Do list. `open-repo.json` and `product_repos.json` stay in `~/curbpack-studio/workspace` for a checkout and a frozen app. EP-13 is finished. EP-14 annex stories AD-01–03 are finished.
