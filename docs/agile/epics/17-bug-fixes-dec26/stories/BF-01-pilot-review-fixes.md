# BF-01 — Pilot corrections from the December 2026 external review

**Status:** Approved 2026-12-10. Implementation follows `plan/BF-01.md`. Do not re-plan.
**Epic:** [EP-17 Bug fixes, December 2026](../EPIC.md)

**As a person walking the pilot,** I want Discovery, the remedy report, a missing evidence file, and the Check page to match what Check and the review already decided, so that the walk Joakim Eriksson ran does not suggest the wrong next action.

The canonical execution plan is [`plan/BF-01.md`](../../../../../plan/BF-01.md). It is approved. Start at Task 1. The acceptance below is the behavior. The plan is the order, the files, and the sentences. If they ever disagree, the plan wins, and the disagreement is a stop, not a new interpretation.

## Decisions closed on 2026-12-10

Maintainer decision in the conversation that opened this epic. These are not open.

1. **Discovery uses the same selection as Check.** `exclude_requirements` removes those ids. `requirements`, when that key is the one present, keeps only those ids. Pack Editor, the claims editor, and a Pack working copy still list every requirement they list today.
2. **The history line prints a transition once.** Do not invent a shared formatter with the on-screen column. Change the remedy-report lines only.
3. **Check time reads the Studio run directory.** A path whose file name is `run-result.json` and whose parent is `run-result_<YYYYMMDDTHHMMSSZ>` uses that parent stamp. A legacy file named `run-result_<stamp>.json` stays valid. No new run-result field. No Check time row added to the PDF or Markdown report.
4. **A missing file is restored, not re-discovered.** The remedy sentence is exactly `Restore the missing file.` That Check has no Re-Discover control in either renderer. Find stays. A failure that is not an absent file keeps today's sentence and today's Re-Discover control.
5. **The Check page drops one false sentence.** Delete `Reports are not generated yet.` Do not write a replacement sentence about when reports appear.

## Left out on purpose

- The warning `Reports directory … cannot be used` stays. REV-03 scenario 40 requires it. Do not create the directory.
- Studio does not edit a product `.gitignore`. `.curbpack/tmp` stays the temp directory from `docs/reference/workspace.md`. Do not edit `docs/user-guides/`.
- A `contents` Check that fails because a path is absent stays `fail` with the absent detail. That is Packs v2. Do not add a status.
- No PyInstaller change, no pip distribution, no `license_policy`, no `vuln_policy`, no SARIF, no CycloneDX, no VEX.
- Getting started stays with DOC-06. Do not edit it here, including the SSH clone line and the count of deviations.

## Acceptance

### BF-R01 — Discovery honors selection

**Given** a product repository whose `curbpack.json` selects a pack and sets `exclude_requirements` to one requirement id in that pack
**When** Discovery renders that pack's counts and starts a Discover job for that pack
**Then** the excluded id is absent from the count and from the job's requirement list
**And** with `requirements` set to one id instead, only that id is counted and passed to the job
**And** `repo_pack_requirements` still returns the excluded id.

### BF-R02 — History once, and Check time from the run directory

**Given** a remedy history entry whose `remediation` and `transition` are both `must_fix -> pass`
**When** the remedy report renders the history line
**Then** that phrase occurs once
**And** an entry whose note is `Replaced the placeholder.` and whose transition is `must_fix -> pass` still shows the note and the transition.

**Given** technical details for a result path `run-result_20260101T120000Z/run-result.json`
**When** the page renders Check time
**Then** the value is `2026-01-01 12:00:00 UTC`
**And** a path `run-result_20260101T120000Z.json` renders the same clock time
**And** an empty result path still renders `unavailable`.

### BF-R03 — Missing file

**Given** a failed Check whose detail is only paths that are absent
**When** Review or Remediation renders that Check
**Then** the remedy sentence is exactly `Restore the missing file.`
**And** the page has no Re-Discover control for that Check
**And** a Check that failed because forbidden text is present still says `Remove the forbidden text.` and is unchanged otherwise.

### BF-R04 — Check page

**Given** the Check page
**When** it renders
**Then** the body does not contain `Reports are not generated yet.`
**And** the sentences before that clause stay.

## Out of scope

The closed exclusions above. No Packs v2 edit. No new `curbpack.json` key. No user-guide edit.
