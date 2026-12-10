# EP-17 — Bug fixes, December 2026

**Status:** Approved 2026-12-10. One story. Archive this directory under `epics/done/` when that story is verified.

**Starts when:** [BF-01](stories/BF-01-pilot-review-fixes.md) is the only story. There is no second step.

## Goal

The four defects Joakim Eriksson reported on 2026-12-09, from the pilot walk on `cyberready-test-product` and `kokoro-voice-server`, behave as the story says.

The directory name is the archive label. When BF-01 is done, move this directory to `epics/done/17-bug-fixes-dec26/` and point the backlog index at that path.

## Where it sits

EP-01 owns the pilot. This epic corrects four observed defects in that pilot. It does not add a Check, a Pack field, or a report field.

## Stories

| ID | Step | Depends on |
| --- | --- | --- |
| [BF-01](stories/BF-01-pilot-review-fixes.md) | Discovery selection, remedy history, the missing-file remedy, and the Check-page sentence. | — |

## Epic acceptance

- Discovery counts and runs only the requirements Check would run for the same `curbpack.json`.
- A remedy-report history line contains `must_fix -> pass` once when that is both the note and the transition.
- Technical details show Check time from a Studio run directory `run-result_<stamp>/run-result.json`.
- A Check that failed because the file is absent says `Restore the missing file.` and offers no Re-Discover control.
- The Check page does not say that reports are not generated yet.

## Out of scope

Recorded in the story. A later agent does not reopen them.
