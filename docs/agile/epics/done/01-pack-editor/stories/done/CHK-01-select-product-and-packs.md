# CHK-01 — See what a Check run will use

**Status:** DONE, 2026-12-11. Evidence and completed plan: `impl/CHK-01.md`. Every row below is Already. Nothing is left. The rows were clicked on the restarted Studio against `cyberready-test-product` on 2026-12-11.

The open repository is the one [SYS-03](SYS-03-one-repo-door.md) selected. This story does not open a second door and does not bring back the `curbpack` key. Paths are `packs_dir`, `claims_dir`, `results_dir`, and `reports_dir` in that repository's `curbpack.json`.

Check names the project in the bar. The name opens the Current Project dialog. That dialog is the editor for the four directories. The project page does not keep a second form for the same fields. Check does not add a Pack id that is not in `packs`.

**Epic:** [EP-01 Complete Functional Pilot](../../EPIC.md)

**As a product engineer**, I want Check to show the Pack copy, the Requirements, and the Claims a run will use, so that I can see that before I press Check.

**Implementation note:** Preserve `curbpack.json` and Packs v2. No new Pack inheritance or `requires` schema. Whether the file stores only Pack ids or exact version pins stays the open question on DOC-04. This story does not decide it, and it does not add a version-pin field.

### CHK1-R01 — The file, the ids, and the version

**Already.** The bar names the open repository. The Current Project dialog names `curbpack.json` and shows the four directories. The pack table lists only ids from `packs`. A version directory that cannot be resolved is not replaced with another version. `_pack_version_dir` refuses zero directories and more than one. Each pack row names the version `_pack_version_dir` uses: the version directory it resolves, or the `version` in `pack.json` when it resolves the pack-id directory itself. A row that cannot resolve a version keeps the `missing` mark and names no version. For `cyberready-test-product` the rows read 0.1.0, 0.1.0, and 0.2.0.

**Still.** Nothing.

### CHK1-R02 — The four directories, in the project dialog

**Already.** The Current Project dialog is the editor. The four directory inputs, Packs, Claims, Results, and Reports, are editable and post the existing `/project` handler. The Current Configuration path stays read-only. When `curbpack.json` exists, Save is not shown until one of the four fields changes, and then it is shown. Save writes the four directories into the existing file and leaves its other keys alone. Close does not submit, so Close without Save leaves the file as it was. When `curbpack.json` is absent, the same dialog is filled from `created_curbpack`: `curbpack/packs`, `curbpack/claims`, `.curbpack`, and `curbpack/reports`. Save is shown, because a missing file is a change, and it writes that document where the repository keeps `curbpack.json`. The project page no longer has a Create/Edit card for those fields. For the cyberready test product the packs directory is `external_test/curbpack/packs`. The directory on disk is `external_test`, not `external_tests`.

Save returns to the project page, not to Check. This story does not require staying on Check. The Pack Editor has its own `curbpack.json` dialog for the Pack list. That is a different form and this story does not touch it.

**Still.** Nothing.

### CHK1-R03 — Which Requirements the run will use

**Already.** The run uses `requirements` when that key is in the file, otherwise every Requirement in the loaded Packs except `exclude_requirements`. The two keys are never both set. Check does not say that a selected Pack means the product complies with it. The pack card shows the same selection the run uses: the `requirements` list, or the `exclude_requirements` list, or `Requirements: neither key is set`. Changing those lists stays on the Pack Editor that already writes them. Check has no Save for them and shows no unsaved copy.

**Still.** Nothing.

### CHK1-R04 — Claims for this repository

**Already.** Discover and Check use `claims_dir` from the open repository's `curbpack.json`. A Claim saved for that repository is `<repo>/<claims_dir>/<claim-id>.json`. The path dialog shows the `claims_dir` value. The pack table shows a count of those Claims per Pack. The same pack card lists each Claim file in that `claims_dir`, and says `No Claim files in claims_dir.` when there are none. The page does not show a workspace `product/claims` directory.

**Still.** Nothing.

### CHK1-R05 — The run follows the page

**Already.** Check calls `run_repository`. The run reads `<packs_dir>/<id>/<version>/pack.json`, evaluates the selection in CHK1-R03, and reads Claims only from `claims_dir`. A Claim whose Requirement is not selected is omitted. It does not abort the run. Discover writes a Claim for that same repository into that same directory. The page now shows the version, the selection, and the Claim files this run uses.

**Still.** Nothing. Do not make an omitted Claim abort the run.

### CHK1-R06 — A dirty product tree is not a clean commit

**Already.** The run result stores `commit` and `worktree` as `clean` or `dirty`. Review, the PDF, and the CLI say a dirty tree is not verification of that commit. The Checks performed row shows the time, the pass, fail, and skipped counts, and the commit next to them. A dirty tree reads `(dirty)` after the commit and is not labeled clean. For `cyberready-test-product` the rows read `a51ff1a06b162e2668d2617441d76246f610625b (dirty)`.

**Still.** Nothing.
