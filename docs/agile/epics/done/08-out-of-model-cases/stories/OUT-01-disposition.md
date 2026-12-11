# OUT-01 — One row per id the suite did not carry

**Status:** Updated 2026-12-11 against the code. Each `MUST-*` id in `docs/testing/outside.md` has one disposition in `docs/arch/SYSTEM_REQUIREMENTS.md`. Nothing is left on those rows. `HOUSE-DEP-AXIOS-PIN` is no longer an outside id. The `daniel/ny_sdd` paths are no longer relevant.

`docs/testing/outside.md` lists 60 ids. An id in that file is not a pass. The disposition of a `MUST-*` id is the column in `docs/arch/SYSTEM_REQUIREMENTS.md`. `docs/testing/outside-disposition.md` is not in this tree. `docs/testing/README.md` does not link it.

This story does not assign a status to `HOUSE-SECRET-PATHS`, `R8`, `R9`, `PF-18`, or `PF-19`. It does not add a Packs v2 field.

**Epic:** [EP-08 Cases outside the Studio way](../EPIC.md)

**As a developer**, I want every id the suite did not carry to have one disposition, so a gap is not a pass and a new obligation does not reuse an old `MUST-*`.

### OUT1-R01 — The requirement ids

**Already.** `outside.md` lists 55 `MUST-*` ids. The disposition table has one row for each. The matrix row count is 55 and the count of rows whose id came from that matrix is 55. A disposition is `arrived`, `simplified`, `not implemented`, or `not a curbcheck requirement`. No row says Pass. A row that is not a curbcheck requirement gives the reason. `STUDIO-SEL-01` is new. It does not reuse a `MUST-*` id. `curbpack.json` lists pack ids. The run result records `id`, `version`, and directory digest for the packs loaded in that run. Exit 0 does not compare that set with a previous signature and does not refuse a shorter id list. The row says not to add a version or digest field to `curbpack.json`.

**Still.** Nothing.

### OUT1-R02 — The ids with no disposition row

**Already.** `HOUSE-SECRET-PATHS`, `R8`, `R9`, `PF-18`, and `PF-19` are in `outside.md`. They have no row in the disposition table. `R8`, `R9`, `PF-18`, and `PF-19` stay defined in `../ctam/docs/testing/procedures.md`. The suite does not run them. `R8` changes the reviewed bytes of `src/app.py`. `R9` removes that file. `PF-18` is a context pack whose `pack_versions` differ. `PF-19` is an unanswered buyer question. Each of those four says used by CTAM.

The pin claim `HOUSE-SECRET-PATHS` lists `README.md`, `SECURITY.md`, and `.well-known/security.txt`. That claim is one of the 13 the pin run expects to pass. `contents` fails when a listed path is absent. The claim under `docs/reference/test-packs/claims/` still lists `.env`, `.env.local`, `credentials.json`, `service-account.json`, and `id_rsa`. `docs/testing/procedures/cases.md` still marks the id outside.

**Still.** Nothing.

### OUT1-R03 — The dependency claim

**Already.** `HOUSE-DEP-AXIOS-PIN` is not in `outside.md`. `dep_ban` reads the repository `package.json`. A written version in `banned_versions` fails with detail `banned pin`. The pin claim is one of the 13 the pin run expects to pass.

**Still.** Nothing.

`daniel/ny_sdd/docs/REQUIREMENTS.md` and `daniel/ny_sdd/docs/baseline-delta.md` are no longer relevant. The sentences and the disposition column are `docs/arch/SYSTEM_REQUIREMENTS.md`. The five status names that cited a DOC-02 id or `baseline-delta.md` are no longer the words in that column. `HOUSE-DEP-AXIOS-PIN` as an outside id that fails because `curbcheck-dep-ban` is missing is no longer relevant.
