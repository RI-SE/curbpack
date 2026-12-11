# DOC-06 — Update the published documents to this repository

**Status:** Updated 2026-12-10 against the repository. The rows marked Already already describe current behavior. The rows marked Still are the remaining edits. The rows marked No longer relevant are not an edit.

**Epic:** [EP-04 Studio documentation truth](../../EPIC.md)

**Starts when:** DOC-01, DOC-02, and DOC-03 are accepted. They are. This story does not reopen them.

**As a reader** who opens the repository README and follows its links, I want each page to describe this repository: Curbpack Studio and curbcheck, in [RI-SE/curbpack](https://github.com/RI-SE/curbpack).

DOC-01–DOC-03 finished the SDD account under `daniel/ny_sdd/`. This story does not merge that tree into `docs/` and does not add a path under `daniel/ny_sdd/`.

The programs are **Curbpack Studio** (`python3 -m app`, or the downloaded `curbpack-studio` / `curbpack-studio-<host>`) and **curbcheck** (`scripts/bin/curbcheck`, which starts `python3 -m checks`, or the downloaded `curbcheck` / `curbcheck-<host>`).

Start links **Pack Editor**, **Discovery & Claims**, and **Verification Workflow**. The third page is headed **Check**. Review and Remediation open from a row under **Checks performed**. The menu is **Start**, **Change-Project**, **Pack-Editor**, **Discovery & Claims**, and **Verification-Workflow**.

The open repository is the one [SYS-03](../../../../01-pack-editor/stories/done/SYS-03-one-repo-door.md) selected. Paths are `packs_dir`, `claims_dir`, `results_dir`, and `reports_dir` in that repository's `curbpack.json`. [Workspace](../../../../../../reference/workspace.md) states those fields. `format_version` is an optional integer. Absent means version 0. The only present value is `1`. A Pack release label such as `1.0.0` is `version` on `pack.json`.

`poc2/` is not a directory in this tree. `curbpack scan`, `curbpack check`, `curbpack share`, and `curbpack init` are not commands. `docs/reference/packs2.md` stays the human/PO-owned Packs v2 contract. [DOC-04](../../../../01-pack-editor/stories/DOC-04-single-persistent-model.md) aligns the implementation. This story does not edit `docs/reference/packs2.md`.

A page is adapted when every command, path, button, and file it presents as something to do now exists in this tree. This story does not add a page that is not already a row.

## How to walk

One **Still** row at a time, in the order below. Skip **Already** and **No longer relevant**. The current row is the first **Still** row.

When the maintainer asks for the next document, read that file against the rule above, propose the edit, and stop. Do not open the following row in the same turn.

## A. Front door

### DOC6-01 — `README.md`

**Already.** The page names Curbpack Studio, curbcheck, and `RI-SE/curbpack`. Install is the downloaded program. Getting Started is the walk through Pack Editor, Discovery & Claims, Check, and Review. The linked guides are in this tree.

### DOC6-02 — `docs/README.md`

**Already.** The page names the two programs and the Start links: Pack Editor, Discovery & Claims, and Verification Workflow. `curbpack.json` holds the product paths. Studio settings are `~/.curbpack/curbpack-studio.json` and the product file. A passing check is not a certification.

### DOC6-03 — `docs/user-guides/install.md`

**Already.** The page leads with the downloaded `curbpack-studio` and `curbcheck`. The menu it names is the menu the application renders. A source checkout is the last installation option and points at Development.

### DOC6-04 — `docs/user-guides/getting-started.md`

**Already.** The walk is the reference product `RI-SE/cyberready-test-product`. Start links Pack Editor, Discovery & Claims, and Verification Workflow. The Check page, the signed review, remediation, and `curbcheck --repo .` are the steps the page gives.

### DOC6-05 — `docs/user-guides/reviewers.md`

**Already.** Check, Review, and Remediation are the round. A person still decides what a green result means. Retire is a remediation action. The signed review and Sign Off are separate seals.

### DOC6-06 — `docs/user-guides/developers.md`

**Still.** The longer procedure uses `packs_dir`, `claims_dir`, Verification-Workflow, and the Check directory under `results_dir`. Two sentences name a control the cover does not have. The project is chosen with **Change-Project**. The project name opens **Current Project**. The cover does not show **Prepare sample workspace**.

### DOC6-07 — `docs/user-guides/ci-cd.md`

**Already.** A product pipeline downloads a pinned `curbcheck` from `RI-SE/curbpack` and runs it with `--repo` and `--out`. Packs and Claims come from `packs_dir` and `claims_dir`. The GitHub, GitLab, and Jenkins examples use that binary. Studio's own workflows are a separate pipeline.

### DOC6-08 — `docs/user-guides/pack-developers.md`

**Already.** The steps are Pack Editor in this Studio: Add Pack Source, Extract, Sign, and export. The product selects the Pack through `curbpack.json`. The related link is Getting Started.

### DOC6-09 — `docs/user-guides/troubleshooting.md`

**Already.** Startup is `curbpack-studio`, or `curbpack-studio-<host>` for a manual download, or `python3 -m app` from a checkout. A Check in CI is `curbcheck`. A dirty tree is not a clean commit. `.curbpack.json` is not the selection file.

### DOC6-10 — `docs/user-guides/README.md`

**Already.** The index matches Getting Started: the reference product, then Pack Editor, Discovery & Claims, and Verification Workflow through a signed review and Sign Off. The root README links those guides.

### DOC6-11 — `CONTRIBUTING.md`

**Already.** The first sentence names this repository, Curbpack Studio, and curbcheck. The suites are `make test` and `make test-curbcheck`. Packs v2 stays the data contract. The page does not give the old CLI as a command.

## B. Next click from the documentation index

`docs/reference/packs2.md` stays out of this story.

### DOC6-12 — `docs/concepts/README.md`

**Already.** The page names `curbpack.json`, `packs_dir`, `claims_dir`, `results_dir`, and `reports_dir`. Start links Pack Editor, Discovery & Claims, and Verification Workflow. The Check programs it names are the ones [curbcheck](../../../../../../reference/curbcheck-cli.md) runs.

### DOC6-13 — `docs/concepts/packs.md`

**Already.** A Claim file is `<claims_dir>/<claim-id>.json`. The created-file default is `curbpack/claims`. The accepted keys are the path fields in Workspace, plus selection and `namespace_base`. Check loads `<packs_dir>/<pack-id>/<pack-version>/pack.json`.

### DOC6-14 — `docs/concepts/evidence.md`

**Still.** The page names curbcheck and a missing file as `fail`. The Check table says this build does not run `dep_ban`. The CLI runs `dep_ban` through `curbcheck-node`. The review paragraphs still describe a replace-report checkbox and Retire as a review decision. Review decisions are Not assessed, Accept, and Must be fixed. Retire is the remediation action in [Reviewing](../../../../../../user-guides/reviewers.md).

### DOC6-15 — `docs/concepts/end-to-end-scenario.md`

**Already.** The first lines say the scenario is historical and not normative, and that Packs v2 wins where the old text disagrees. The body stays as written.

### DOC6-16 — `docs/reference/configuration.md`

**Still.** The four path fields are here, and the page already says there is no single `curbpack` directory key. Workspace also accepts `format_version` as that integer. This page's accepted-key table omits it, so a present `1` would read as an unknown key. The channel table still says to align the CLI later. [curbcheck](../../../../../../reference/curbcheck-cli.md) is that command. The path table still shows only the flat run-result file and a review report under `reports_dir`. Workspace also records a Studio Check as a directory under `results_dir`.

### DOC6-17 — `docs/reference/curbcheck-cli.md`

**Already.** The command is `curbcheck`. A checkout starts it with `scripts/bin/curbcheck`, which runs `python3 -m checks`. The flags are `--defaults`, `--repo`, `--packs`, `--requirements`, `-j`/`--json`, `-o`/`--out`, and `--skip`. The program does not scan, init, heal, export, attest, or prepare a release. The single key `curbpack` is rejected.

### DOC6-18 — `docs/reference/outputs.md`

**Still.** The field lists match the current report, including integer `format_version`. The opening artifact table says the Check page writes `<results_dir>/run-result_<stamp>.json`. Workspace says a Studio Check is the directory `<results_dir>/run-result_<stamp>/`, and a flat file is what `curbcheck -j` writes. The later production table already draws that split. The opening table is the sentence to fix. Do not drop a report field.

### DOC6-19 — `docs/reference/stable-contracts.md`

**Already.** The page is an index of Outputs, Workspace, curbcheck, Packs v2, and Studio-internal. It does not keep a second copy of the schemas.

### DOC6-20 — `docs/reference/README.md`

**Already.** Packs v2, Outputs, Workspace, and Studio-internal are the contracts in this tree. Configuration restates them. curbcheck is the command reference.

## C. Contributor path

### DOC6-21 — `docs/development/README.md`

**Still.** `make test` and `make test-curbcheck` are separate, and the cycle names `python3 -m app` and `scripts/bin/curbcheck`. One sentence says the cover shows Check and Review. The cover shows Pack Editor, Discovery & Claims, and Verification Workflow. The developer routes it names are still unlinked from that cover.

### DOC6-22 — `docs/development/ci.md`

**No longer relevant.** That page is not in this tree. Product pipeline examples are [CI/CD](../../../../../../user-guides/ci-cd.md). This story does not add the missing page.

### DOC6-23 — `docs/development/xml-sources.md`

**Still.** The pinned XML is `requirements/extract/data/official_xml/`. The page tells the reader to `cd poc2` and to read `poc2/requirements/extract/data/official_xml/`. This repository has no `poc2` directory. The commands run in this checkout. The page points at [Adding a regulation adapter](../../../../../../development/regulation-adapter.md). Moved here from DOC-05: that guide drops the sentence that §4.1 describes NIS2 as an empty `adapter.yml` stub, and it drops the sentence that this page still says `cd poc2`. §4.1 stays as written.

### DOC6-24 — `docs/development/cli.md`

**No longer relevant.** The crosswalk of `curbpack scan`, `init`, `check`, and `share` is not in this tree. Those are not commands this repository provides. This story does not add the page. A user guide does not link to it.

### DOC6-25 — `docs/development/pack-authoring-crosswalk.md`

**No longer relevant.** The old `pack.json` crosswalk is not in this tree. This story does not add the page. A user guide does not link to it.

### DOC6-26 — `docs/testing/README.md`

**Already.** The verification run tells the tester not to run `curbpack check` and not to export `CURBPACK_PACKS_DIR`. The command is `curbcheck` with `--repo` and `-o`. `make test-curbcheck` runs that sequence. Pack and Claim directories are `packs_dir` and `claims_dir` on the pinned product's `curbpack.json`.

### DOC6-27 — `docs/testing/` below that README

**Already.** The carried suite stays. Those procedures name the reference product Glucose Log at the pin in `tests/cyberready-test-product.pin`. TST-01 and VER own the catalogue. This story does not edit those files.

### DOC6-28 — `AGENTS.md`

**Already.** The instructions name this checkout and the story workflow. Persistent fields stay in Packs v2. The page has no old CLI command to change.

## D. Architecture, after the guides

These files are contracts. Replace a path that does not exist. Do not move code, and do not draw a target tree the code does not have.

### DOC6-29 — `docs/arch/README.md`

**Already.** The index points at `ARCHITECTURE.md`, the subsystem contracts, `SYSTEM.md`, and `SYSTEM_REQUIREMENTS.md`. It does not send the reader to `poc2/`.

### DOC6-30 — `docs/arch/SYSTEM.md`

**Already.** The page is an index of `ARCHITECTURE.md`, the subsystem contracts, Packs v2, and the inherited requirement ids.

### DOC6-31 — `docs/arch/ARCHITECTURE.md`

**Already.** The header says this is the EP-02 target, and that historical PoC2 layout is not the authority. The body does not draw `poc2/`. The current-implementation paragraph names paths this tree still has, including `app/server.py`. `python3 -m app` still starts that module.

### DOC6-32 — `docs/arch/SYSTEM_REQUIREMENTS.md`

**Still.** The inherited ids stay, including MUST-01 and MUST-02. The closing sentence says the primary path is the six tools. This repository runs Curbpack Studio and curbcheck. That sentence is the edit.

### DOC6-33 — `requirements/ARCHITECTURE.md`

**Already.** The page is the target contract for `studio/pack/`, and that directory is in this tree. It names `requirements/` and `app/server.py` as migration sources. It does not cite `poc2/` as a directory to enter.

### DOC6-34 — `claims/ARCHITECTURE.md`

**Still.** The opening says `poc2/` paths are migration references. A current-limitation sentence still calls the discovery walk PoC2, and a residual says PoC2 may keep `claims/`. The claim directory in this tree is `claims_dir`. The edit names this tree's walk and that field. It does not add a `curbpack` key or a workspace `product/claims` path, and it does not redraw `studio/claim/` into a tree the code does not have.

### DOC6-35 — `checks/ARCHITECTURE.md`

**Still.** The page is the target contract, and `curbcheck/api.py` re-exports `checks.run`. The migration sentence calls `python3 -m checks` old. `scripts/bin/curbcheck` still starts that module, and `checks/` is where it lives. The edit says that. It does not replace the target sketch with a directory layout this repository does not have.

### DOC6-36 — `review/ARCHITECTURE.md`

**Still.** The page flow matches Reviewing, and the historical PoC2 notes already say they are not the current page. Acceptance item 9 points at `poc2/tests/Review_ACCEPTANCE_SCENARIOS.md`. The file in this tree is `tests/Review_ACCEPTANCE_SCENARIOS.md`.

## E. Not on the reader path

Do not open these unless the maintainer names one. This story does not add a row for them.

| Path | Why it stays out |
| --- | --- |
| `docs/reference/packs2.md` | Persistent contract. DOC-04. The tool table still names `curbpack-claims`, `curbpack-scaffold`, `curbpack-compile`, and `curbpack-review`. |
| `daniel/ny_sdd/` | Finished SDD account. An extra file there fails EP-04. |
| `docs/agile/` except the EP-04 row and this story | Backlog. Stories are not the product manual. |
| `docs/agile/future_architecture.md`, `docs/agile/future_cicd.md` | Historical/superseded architecture proposal and separate CI/CD draft, respectively; neither overrides the EP-02 target. |
| `docs/req/` | Derived requirements. Do not invent one to finish a sentence. |
| `docs/ssdf/` | Evidence map, not a user guide. |
| `docs/test/README.md` | Pointer to keep the pilot tests. Not linked from the README. |
| `policies/` | Engineering rules for this repository. |
| `impl/`, `plan/` | Execution records. Do not resume a story from `impl/`. |
| `tests/check/`, `testdata/`, `data/reference/` | Fixtures, catalogues, and provenance. |
| `all-md.md` | Untracked dump. |

## Accept when

- Every **Still** row above is edited, and the pass is a sentence on that row naming what was checked.
- No user guide links to `docs/development/cli.md` or `docs/development/pack-authoring-crosswalk.md`.
- `docs/reference/packs2.md` and `daniel/ny_sdd/` are unchanged by this story.
- No page tells a reader to `cd poc2` or to run `curbpack scan`, `curbpack check`, `curbpack share`, or `curbpack init` as a command this repository provides.

## Stop if

- A true sentence would require a Packs v2 field `docs/reference/packs2.md` does not define.
- A true sentence would bring back the `curbpack` key, a workspace `product/claims` path, a decimal `format_version`, or a second door.
- Rewriting an architecture page would choose a target tree the code does not have.
- The page is historical and already says so.

Record the conflict on the row and stop that row.
