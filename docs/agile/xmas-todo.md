# Christmas todo

Work that is already specified. No new product question. One item at a time. Local commits. No push.

The Check page already opens the chosen repository and reads its `curbpack.json`. CHK-01 still asks for the inventory below. Use `claims_dir` from that file. Do not bring back the old single `curbpack` key.

## Do

1. **CHK-01.** On Check, for the open repository:
   - Name the repository and the path of `curbpack.json`, and say whether that file was read.
   - Each Pack row: the id was in the file, or the page is only offering it. Name the version that would be used, or say it cannot be resolved. Do not swap in another version.
   - Show `requirements` and `exclude_requirements` as loaded, and show what Save would write when the page is dirty.
   - Show `claims_dir` and list the Claim files there.
   - Confirm the run uses that Pack copy, those Requirements, and those Claims, and that a dirty tree is not reported as a clean commit.
2. **FMT-01.** Finish Convert. Open does not ask and does not write. A normal save keeps the old format. Convert writes version 1 for that one file. Then update the story so it matches the code.
3. **REV-01.** The report is the run for the repository just checked, read from that repository's results and claims. A new Check run does not replace a signed report. The October note about `product/` is stale. Close the seam if the current Review already does this.
4. **SYS-01.** Prepare one sitting on the test product: Requirement, Claim, Check, report, sign. One pass, one missing-file fail, one skip with a reason. The sitting is for Daniel. The setup is this list.
5. **DOC-06**, rows DOC6-01 through DOC6-11, one page at a time. Describe this repository as it runs today.
6. **Status only.** Mark done, no new behavior:
   - **SYS-05.** Moved to `epics/01-pack-editor/stories/done/`. The installer is published, including on `2026-12-10-Pilot`. The manual install-guide walk was not run. Closed 2026-12-10.
   - **SYS-03.** Moved to `epics/01-pack-editor/stories/done/`. Extract writes `.curbpack/extract/<pack>/<section>`. Accept writes the Requirement beside `pack.json`. Drop removes only the slot. Evidence: `test_extract_of_a_repo_pack_is_accepted_into_that_pack`, Ran 1 test, OK.
   - **CHK-02, CHK-03, CHK-04.** Moved to `epics/01-pack-editor/stories/done/`. The 2026-12-08 run on `cyberready-test-product` is 13 Claims, `exist` and `contents` with the configured arguments, 15 pass and 4 fail. A missing file fails with a detail (`SECURITY.md is absent`). The run records `curbcheck` 0.0.1a, commit `a51ff1a`, and `worktree: dirty`. Each new run is its own directory. Review shows pass, fail and skipped separately, and a skip without a reason is rejected. A result names the Claim, Requirement, Pack, check arguments and evidence path.
   - **PE-08.** The compare form is the accepted review. The 28 October Save popup is withdrawn.
   - **SYS-04.** The key is already `search_hints`.

## Waiting on a decision

- **EP-16.** Check configuration, three steps: CC-01 formats, CC-02 read the extra files, CC-03 the Git checker. Specified. Not on the Do list. CHK-05 keeps the Git behavior contract.
- **DOC-04.** Draft. It is not authorization to generate a second contract.
- **PE-05 and PE-07.** Still draft, not approved.
- **SYS-02.** Decided. `tests/cs/` stays as the cybersecurity suite. Not a release blocker.
- **DECISIONS.md §8.** Active-copy path, source row versus adapter section, one Extract for several sections, and public publication. Left open.

## Not this Christmas

EP-02, EP-03, EP-08, EP-09, EP-12, EP-13, EP-14, and EP-15 Update Pack. FMT-01 is the only file-format work on the list above.
