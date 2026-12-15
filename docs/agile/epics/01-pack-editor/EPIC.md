# EP-01 — Complete Functional Pilot

**Status:** In progress. Functional scope agreed; acceptance is not yet verified.

**Goal:** A user can work through the complete Curbpack Studio pilot: author traceable regulatory Requirements, associate product evidence through Claims, run deterministic Checks, and produce a reviewable, signable report.

The pilot must work **before EP-02 (modularizing Studio)**. This epic is about functional completion and verification, not reorganizing code.

## User journey

1. Pack Sources starts by choosing the repository to work with. [SYS-03](stories/done/SYS-03-one-repo-door.md) is that door. DONE.
   - Starting empty means naming a working folder. Studio writes a new `curbpack.json` in that folder, and the file points at that folder.
   - Otherwise Pack Sources reads the Packs named in that repository's `curbpack.json`, and those rows are the work.
   - Each row shows the document URL and, in that same cell, the pack directory from `curbpack.json`, so it is visible where the Pack is written.
   - The person can add a Pack. Importing a Pack is later, and it is the same write as accepting an extraction.
2. Edit the Pack's existing source list; extract, compare, edit and sign Requirements without losing source references. Export the selected Pack with PE-11. That export is not a published release.
3. Stay on the repository SYS-03 opened. Claims associate Requirements with evidence in that repository's `claims/`. The packs root locates the Pack files.
4. Run the configured Checks against that evidence and inspect PASS, FAIL and justified SKIP outcomes.
5. Compile the actual run results, review them and sign a report. A previous report must never be misrepresented as a report of the latest run.

Preserve existing functioning user flows. Document and verify what the imported pilot already does; implement only missing behavior. Do not infer that an interface screenshot proves a function works.

## Stories

| ID | User goal |
| --- | --- |
| [SYS-03](stories/done/SYS-03-one-repo-door.md) | One repository is the door for Packs, Claims, Check, and Review. DONE. |
| [SYS-04](stories/done/SYS-04-search-hints.md) | Rename the repository key `hunt` to `search_hints`. DONE. |
| [SYS-05](stories/done/SYS-05-simple-installation.md) | Simple Studio installation including curbcheck, a checker-only choice, and a manual alternative. DONE. |
| PE-01–PE-10 | Choose Packs; extract, review, edit and sign Requirements |
| [PE-11](stories/done/PE-11-publish-pack.md) | Export the selected Pack. DONE. |
| [PE-12](stories/done/PE-12-remove-legacy-publish.md) | Remove the legacy Publish page, its seal gate, and `publish_pack`. ZIP export and import stay. DONE. |
| [CHK-01](stories/done/CHK-01-select-product-and-packs.md) | Check shows the Pack version, the Requirement selection, the Claim files, and the commit. The run already follows `curbpack.json`. DONE. |
| [CHK-02](stories/done/CHK-02-run-claims-checks.md) | Run deterministic Checks on configured Claims. DONE. |
| [CHK-03](stories/done/CHK-03-understand-results.md) | Understand PASS, FAIL and SKIP outcomes. DONE. |
| [CHK-04](stories/done/CHK-04-trace-results.md) | Trace each result to the checked evidence and revision. DONE. |
| [CHK-06](stories/done/CHK-06-curbcheck-program.md) | Ship curbcheck as its own program. DONE. |
| [CHK-07](stories/done/CHK-07-curbcheck-workspace.md) | `curbcheck` uses `curbpack.json` path fields; owns `--defaults` / created-file shape; id-list flags; update `curbcheck-cli.md` + existing curbcheck tests. DONE. |
| [CHK-08](stories/done/CHK-08-studio-check-review-curbcheck.md) | Studio Check and Review call the post–CHK-07 curbcheck API. DONE. |
| [REV-01](stories/done/REV-01-compile-run-report.md) | Compile a report from a specific Check run. DONE. |
| [REV-02](stories/done/REV-02-review-sign-report.md) | Review and sign a report without confusing different runs. DONE. |
| [REV-03](stories/done/REV-03-Review-enhancements.md) | Review run results by Requirement. DONE. |
| [REV-04](stories/done/REV-04-compile-pdf.md) | Readable monochrome review PDF. DONE. |
| [REV-05](stories/done/REV-05-management-review-pdf.md) | Management summary with technical appendices. DONE. |
| [REV-06](stories/done/REV-06-item-provenance-and-reuse.md) | One review item per Check, with provenance and reuse. DONE. |
| [REV-07](stories/done/REV-07-one-workspace-per-check.md) | One `review_items.json` per Check, continue or start over. DONE. |
| [REV-08](stories/done/REV-08-sign-the-review-items.md) | Sign the review and the items. DONE. |
| [REV-09](stories/done/REV-09-remediation.md) | Remediation through Sign Off. DONE. |
| [REV-10](stories/done/REV-10-the-next-review.md) | The next review takes in the remedy. DONE. |
| [DOC-04](stories/done/DOC-04-single-persistent-model.md) | One authoritative Packs v2 model and matching JSON Schemas. DONE 2026-12-15. |
| [SYS-01](stories/SYS-01-end-to-end-pilot.md) | Complete and verify the full pilot workflow. Sitting 2026-12-11 recorded; awaiting maintainer OK (`plan/SYS-01-sitting-checklist.md`). |
| [SYS-02](stories/done/SYS-02-one-test-suite.md) | `tests/cs/` stays as the cybersecurity suite. Not a release blocker. DONE. |

Story details: [`stories/`](stories/). PE-11 is Export. SYS-03 is the door those pages share.

## Epic acceptance

- Demonstrate **Requirements → Claims → Checks → Report → Review** on a real test product repository.
- Demonstrate a valid PASS, a missing-evidence FAIL, and a SKIP with a recorded reason where skipping is permitted.
- The output identifies the Pack/version, Requirement, Claim, configured Checks, evidence and product revision, with clear limits on what was verified.
- Re-running Checks does not silently replace an already signed review report or make an old report appear current.
- Previously passing tests continue to pass, and recorded end-to-end acceptance results support the demonstrated behavior. Known pre-existing failures are reported, not hidden.
- Packs v2 is unchanged unless a separate, explicitly reviewed contract decision is made.
- `make package` builds the Studio application and a separate curbcheck program. The Studio file does not contain the check programs. From source, `python3 -m checks` still runs them.

**Not part of EP-01:** splitting up large GUI files, introducing shared Pydantic modules, central database deployment, rewriting the Check engine, extra Check configuration files, or the Git checker. Those belong to later work, including EP-02 and [EP-16](../done/16-check-config/EPIC.md). The development container is [EP-12](../12-development-environment/EPIC.md). **Multi-version Pack grip** (side-by-side releases, pack-exchange, Claim impact, SQLite index) is finished [EP-11](../done/11-pack-version-lifecycle/EPIC.md); the pilot may focus on the single active / latest working copy or selected release.

## Specification status

Pack Editor has draft derived requirements in [`docs/req/pack-editor.md`](../../../req/pack-editor.md). CHK-06 has approved rows CHK-R14–CHK-R17 in [`docs/req/checks.md`](../../../req/checks.md). REV-03 through REV-10 define acceptance in the story and are closed against the behavior already in the code. They live in `stories/done/` and do not add derived requirements in `docs/req/`. CHK-02, CHK-03 and CHK-04 are closed against the 2026-12-08 run and live in `stories/done/`. REV-02 is there too. SYS-04, REV-01, and SYS-02 are closed against the code and live in `stories/done/`. SYS-01 has a 2026-12-11 sitting on the story and waits for maintainer OK before status DONE. CHK-01, PE-02, PE-08 and PE-12 are closed against the behavior in the code and the 2026-12-11 clicks, and live in `stories/done/`. [DOC-04](stories/done/DOC-04-single-persistent-model.md) is DONE. Git provenance and extra Check files are [EP-16](../done/16-check-config/EPIC.md). `tests/Review_ACCEPTANCE_SCENARIOS.md` uses the headings REV-06 through REV-10 for an older Discover flow. Those headings are not these stories.

Open product decisions and provenance rules: [`docs/agile/DECISIONS.md`](../../DECISIONS.md). Packs v2 in the Curbpack repository remains the authoritative persisted data contract.
