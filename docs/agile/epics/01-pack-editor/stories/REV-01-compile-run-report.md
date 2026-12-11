# REV-01 — Compile a Check report

**Status:** Specified. Updated 2026-12-10 against Review and compile. The rows marked Already are in the code. The rows marked Still are the rest of this story.

The open repository is the one [SYS-03](done/SYS-03-one-repo-door.md) selected. This story uses that repository's `results_dir`, `claims_dir`, and `packs_dir`. Check writes the run there. Review reads that run and that repository's Claims. The October paths `<repository>/curbpack/run-result.json` and `<repository>/curbpack/reports/review-report.json` are no longer relevant. The October note that Review compiles the workspace `product/` sample is no longer relevant.

**Epic:** [EP-01 Complete Functional Pilot](../EPIC.md)

**As a reviewer**, I want to compile a report from a specific Check run, so that I can inspect and share what was actually checked.

**Implementation note:** The report stays the review report in `docs/reference/outputs.md`. No new Packs v2 field. No second compile path. Save stores the working review. Sign writes the report.

### REV1-R01 — The report is the run for the repository just checked

**Already.** Check writes `<results_dir>/run-result_<UTC>/run-result.json` through `new_check_run_path` and `run_and_write`. A row on Checks performed opens Review on that file. The Review form posts `/review/compile` with that path. `_compile_review` accepts the path only when it sits under that repository's `results_dir`. Claims come from `repo_claims_dir`. Requirements come from `_report_sources_for_repo`, the Packs named in `curbpack.json`. `compile_report` stores that run as `run_result`, the Claim files that match the run rows, and the Requirement versions those Claims recorded. A current Requirement with a different digest is left unused. Each Check keeps its `args`, so the evidence paths stay with the Check. The report's `appendix` names Claims whose signatures do not verify. A missing Claim file, or a Claim file that has changed since the run, stops the write. The workspace `product/` sample is left unread and unwritten for this run. Sign writes `review-report_<UTC>.json` in the Check directory. An older flat `run-result_<UTC>.json` still compiles, and that report is written under `reports_dir`. Save, with no signer name, writes `review_items.json` and leaves the report unwritten.

**Still.** Nothing.

### REV1-R02 — Pass, fail, and a justified skip stay as recorded

**Already.** The stored run keeps each Claim and Check status as `pass`, `fail`, or `skipped`. A failed or skipped Check keeps its `detail`. The skip reason is that `detail`. The report has no field that records the run as a pass. `commit` and `worktree` stay as Check recorded them. A dirty worktree stays `dirty`. Technical details use `worktree_sentence` and say that result is not verification of that commit's content.

**Still.** Nothing.

### REV1-R03 — Published Packs and product evidence stay put

**Already.** `compile_report` returns the report and writes nothing. Sign writes the report and the sealed items file beside it, `review-report_<UTC>.items.json`. Pack files stay as they were. The evidence files the Checks read stay as they were. The verdicts posted from this page are Not assessed, Accept, and Must be fixed. That Sign does not set `remove_retired_checks`, so Claim files stay as they were.

**Still.** Nothing.

### REV1-R04 — A new Check does not replace a signed report

**Already.** A new Check creates a new `run-result_<UTC>` directory and writes that directory's `run-result.json`. The earlier directory stays, including a signed report inside it. A signed report that still lives under `reports_dir` also stays. A later Check leaves those bytes in place. A review that is already locked does not get a second report written over the first. The page writes a new file. The October rule that one report file is replaced only after an explicit choice is no longer relevant.

**Still.** Nothing.
