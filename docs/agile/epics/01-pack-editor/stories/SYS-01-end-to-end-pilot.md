# SYS-01 — Demonstrate the complete pilot

**Status:** Sitting 2026-12-11 recorded below. Awaiting maintainer OK (or one fresh sitting) before DONE. Checklist: [plan/SYS-01-sitting-checklist.md](../../../../plan/SYS-01-sitting-checklist.md). Not authorization to add product behavior.

The sitting is on the sibling checkout `../cyberready-test-product`. Daniel does it. The setup is the Christmas list. One pass, one missing-file fail, one skip with a reason, then report and sign.

The repository is the one [SYS-03](done/SYS-03-one-repo-door.md) opened. Paths stay `packs_dir`, `claims_dir`, `results_dir`, and `reports_dir` in that repository's `curbpack.json`. This story does not add a page, a skip control, or a report format.

**Epic:** [EP-01 Complete Functional Pilot](../EPIC.md)

**As a pilot tester**, I want to walk a Requirement, a Claim, a Check, the report, and the signature on that product, so that the sitting shows one application.

**Boundary:** The sitting records what happened. It does not authorize EP-02 or a new persistence layer.

**No longer relevant.** Publishing a Requirement is not how this sitting starts. The packs are already named in `curbpack.json`. A separate Compile step is not how the report is written. Save writes the decisions. Sign writes the report.

### Already

**Requirement.** Pack-Editor opens a Requirement that belongs to a pack named in `curbpack.json`. On this product those ids are `house-policy`, `cra-baseline`, and `medtech-iec62304`. The packs directory is `external_test/curbpack/packs`. The requirement page is `/requirements/requirement/<id>`.

**Claim.** Discovery & Claims lists those packs and the Claims on them. Edit opens the Claims Editor for a Requirement. A saved Claim is `<repo>/<claims_dir>/<claim-id>.json`. This product already has 13 Claim files under `external_test/curbpack/claims`. Each file names its Requirement, its evidence path, and its checks. `HOUSE-SECURITY-MD` checks `SECURITY.md` with `exist` and `contents`.

**Check.** Verification-Workflow is the Check page. The Check button writes a new directory `run-result_<UTC>/run-result.json` under `results_dir`. On this product that directory is `external_test/curbpack/run_results`. The Checks performed row shows the time and the fail, pass, and skipped counts. The time opens Review. The review column says Create, then Continue, then View after Sign. A later Check is another directory. A signed report in an earlier directory stays where it was. Saving or signing that file again is refused, and the page says the signed report is unchanged. A signed review opens read-only.

**Missing file.** `exist` and `contents` fail when the path is absent. The detail is `<path> is absent`. The status is `fail`. `SECURITY.md` is present in the product today, so this case is part of the sitting.

**Skip.** The Check page has no skip control. `curbcheck --skip claim-id=reason` skips that Claim. With `-j`, the run is written as `run-result_<UTC>.json` under `results_dir`, and Checks performed lists that file. Every check on the Claim is `skipped`, and the detail is the reason. A blank or whitespace reason stops the run, writes nothing, and says a reason for skipped. Review shows pass, fail, and skipped as separate counts. A skip is not a pass. The process exits 1.

**What the result names.** The run names the Pack id and version, the Claim, the Requirement, the check, its arguments, and the evidence path. It records `tool`, `tool_version`, `commit`, and `worktree` as `clean` or `dirty`. Review's technical details show those. A dirty tree is not verification of that commit. The Checks performed row shows that commit beside the outcome, and a dirty tree reads `(dirty)` ([CHK-01](done/CHK-01-select-product-and-packs.md)).

**Report and sign.** Review opens from the Checks performed row. Save writes the decisions to `review_items.json` and writes no report. Sign asks for a signer name, writes `review-report_<stamp>.json`, locks the review, and returns to Check. For a Check-button directory, that report stays in the directory. For a `-j` file, it is written under `reports_dir`. The row then says View. Generate PDF is a separate button once that signed report exists. The Check page does not say that reports are not generated yet.

### Still

The sitting below is the record. It is not authorization to add product behavior.

### Sitting 2026-12-11

Setup: `../cyberready-test-product` was already the open project. `SECURITY.md` was moved aside for the run and put back immediately after. The command was `scripts/bin/curbcheck -j --repo ../cyberready-test-product --skip HOUSE-ANTI-PLACEHOLDER=SYS-01 sitting`.

Expected: one passing Claim, one Claim whose file is absent, one skipped Claim with that reason, exit 1, the file on Checks performed, then Sign, and the signed report kept with that run. For a `-j` file the report belongs under `reports_dir`.

What happened: the command wrote `external_test/curbpack/run_results/run-result_20261211T140836Z.json`, printed `claims 13 exit 1`, and said the worktree was dirty. `HOUSE-SECURITY-TXT` passed. `HOUSE-SECURITY-MD` failed `exist` and `contents` with `SECURITY.md is absent`. `HOUSE-ANTI-PLACEHOLDER` was skipped with the detail `SYS-01 sitting`. `HOUSE-SECRET-PATHS` also failed `contents` with `SECURITY.md is absent`, because that Claim reads the same file. Checks performed showed `3 fail · 15 pass · 1 skipped`. The time opened Review. Sign, with the name `SYS-01 sitting`, wrote `external_test/curbpack/reports/review-report_20261211T141154Z.json` at `2026-12-11T14:11:54Z`. The row then said View, and also Start. `SECURITY.md` was present again after the run.
