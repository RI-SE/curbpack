# CHK-01 — See what a Check run will use

**Status:** Specified. Updated 2026-12-10 against the Check page and `run_repository`. The rows marked Already are in the code. The rows marked Still are the rest of this story.

The open repository is the one [SYS-03](done/SYS-03-one-repo-door.md) selected. This story does not open a second door and does not bring back the `curbpack` key. Paths are `packs_dir`, `claims_dir`, `results_dir`, and `reports_dir` in that repository's `curbpack.json`.

Check names the project in the bar. The name opens the Current Project dialog. That dialog is the editor for the four directories. The project page does not keep a second form for the same fields. Check does not add a Pack id that is not in `packs`.

**Epic:** [EP-01 Complete Functional Pilot](../EPIC.md)

**As a product engineer**, I want Check to show the Pack copy, the Requirements, and the Claims a run will use, so that I can see that before I press Check.

**Implementation note:** Preserve `curbpack.json` and Packs v2. No new Pack inheritance or `requires` schema. Whether the file stores only Pack ids or exact version pins stays the open question on DOC-04. This story does not decide it, and it does not add a version-pin field.

### CHK1-R01 — The file, the ids, and the version

**Already.** The bar names the open repository. The Current Project dialog names `curbpack.json` and shows the four directories. The fields are read-only, and the dialog has Close and no Save. The pack table lists only ids from `packs`. A version directory that cannot be resolved is not replaced with another version. `_pack_version_dir` refuses zero directories and more than one.

**Still.**

**Given** a chosen product repository
**When** Check opens
**Then** each pack row names the version `_pack_version_dir` would use
**And** a row that cannot resolve a version keeps the existing `missing` mark and names no version.

### CHK1-R02 — The four directories, in the project dialog

**Already.** The dialog lists Packs, Claims, Results, and Reports. The project page has a separate card that writes the same four fields. When `curbpack.json` is absent, that card is titled Create and is filled from `created_curbpack`: `curbpack/packs`, `curbpack/claims`, `.curbpack`, and `curbpack/reports`. Save is always on that card, changed or not. For the cyberready test product the packs directory is `external_test/curbpack/packs`. The directory on disk is `external_test`, not `external_tests`.

**Still.** The Current Project dialog is that editor. The project-page card does not remain beside it.

**Given** a repository whose `curbpack.json` exists
**When** the person opens the dialog and has not changed a field
**Then** Save is not shown
**When** they change a directory field
**Then** Save is shown
**And** Save writes the four directories into the existing file
**And** Close without Save leaves the file as it was.

**Given** a repository whose `curbpack.json` is absent
**When** the person opens the project name
**Then** the same dialog is shown, filled with those created defaults
**And** Save is shown, because a missing file is a change
**And** Save writes that document
**And** the path of the file stays where the repository already keeps `curbpack.json`.

### CHK1-R03 — Which Requirements the run will use

**Already.** The run uses `requirements` when that key is in the file, otherwise every Requirement in the loaded Packs except `exclude_requirements`. The two keys are never both set. Check does not say that a selected Pack means the product complies with it. The model builds that selection and the page does not show it. Check does not edit the lists.

**Still.**

**Given** a `curbpack.json` that was read
**When** Check opens
**Then** the pack card shows the same selection the run will use: the `requirements` list, or the `exclude_requirements` list, or that neither key is set
**And** changing those lists stays on the Pack Editor that already writes them
**And** Check does not grow a Save, and it does not show an unsaved copy.

### CHK1-R04 — Claims for this repository

**Already.** Discover and Check use `claims_dir` from the open repository's `curbpack.json`. A Claim saved for that repository is `<repo>/<claims_dir>/<claim-id>.json`. The path dialog shows the `claims_dir` value. The pack table shows a count of those Claims per Pack. The page does not list the files.

**Still.**

**Given** the chosen product repository
**When** the person looks for Claims on Check
**Then** the page lists each Claim file in that `claims_dir`
**And** the list is on the same pack card as the count
**And** the page does not show a workspace `product/claims` directory.

### CHK1-R05 — The run follows the page

**Already.** Check calls `run_repository`. The run reads `<packs_dir>/<id>/<version>/pack.json`, evaluates the selection in CHK1-R03, and reads Claims only from `claims_dir`. A Claim whose Requirement is not selected is omitted. It does not abort the run. Discover writes a Claim for that same repository into that same directory.

**Still.** Nothing, once the page shows the version, the selection, and the Claim files this run already uses. Do not make an omitted Claim abort the run.

### CHK1-R06 — A dirty product tree is not a clean commit

**Already.** The run result stores `commit` and `worktree` as `clean` or `dirty`. Review, the PDF, and the CLI say a dirty tree is not verification of that commit. The Check result row shows the time and the pass, fail, and skipped counts. It does not show the commit.

**Still.**

**Given** a Check run that evaluated a commit
**When** the person reads that run on the Checks performed table
**Then** the row shows that commit next to the existing outcome
**And** a dirty tree is not labeled as a clean commit.
