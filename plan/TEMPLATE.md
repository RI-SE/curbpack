# <STORY-ID> — <Story title>

## Summary

<!-- Based on the existing PoC2 resumable execution plan in impl/pilot/REQUIREMENTS_IMPLEMENTATION_PLAN.md.
     Execution rules remain in AGENTS.md and the existing story-workflow Skill. -->

- **Story:** `docs/agile/epics/.../stories/<STORY-ID>-...md`
- **Goal:** <observable user result>
- **Scope / exclusions:** <minimal scope, no EP-02 unless explicitly selected>
- **Baseline:** <test command, actual result and known failures>

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | DRAFT |
| Approved by | Pending human approval of requirements and plan |
| Current task | Task 0 — derive requirements and get plan approval |
| Last completed task | None |
| Last verified tests | Not run; baseline to be established |
| Last checkpoint commit | Resolve: `git log -1 --format=%H -- plan/<STORY-ID>.md` (none if uncommitted) |
| RED commit | none |
| Locked tests | none |
| Test model | n/a |
| Code model | n/a |
| Planted fault | n/a |
| Requirements | `docs/req/<area>.md` — draft IDs / approved IDs |
| Packs v2 | Local verified path and Git commit; or `not applicable` with reason |
| Blockers | <specific missing decision, or None> |
| **Exact next action** | <one concrete action for a fresh agent> |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| REQ-... | <ID> | <test path / acceptance action> | DRAFT |

## Tasks

### Task 0 — derive and approve requirements and plan

**Inputs / contracts:** <source files and revision>
**Change files:** `docs/req/...`, `plan/<STORY-ID>.md`
**Acceptance / stop:** human approval recorded; conflicts resolved.

- [ ] Requirements derived, traceable, reviewed and approved.
- [ ] Baseline observed; risk/contract conflicts recorded.
- [ ] Plan approved in Cursor Plan Mode (record approver).

### Task 1 — <one small independently verifiable behavior>

**Requirements:** REQ-...
**Files:** <expected code and tests>
**Test first:** <exact test command and expected RED; or already-implemented PASS>
**Validation:** <the story's new or locked tests. Do not run `make test` here; the full suite runs once after the last story step.>
**Stop if:** <condition that would require decision>

- [ ] RED observed for the intended behavior (or existing PASS demonstrated).
- [ ] When a new test was added: it was reviewed against the story and committed as the lock.
- [ ] Code written with locked test paths unchanged. The same model family may write the tests and the code.
- [ ] One planted fault was caught by the locked test and then reverted (or not applicable).
- [ ] Minimal implementation and GREEN verified.
- [ ] Relevant regressions and code review complete.
- [ ] Checkpoint saved and the green commit created.

## Work log

- **<date> / Task 0:** <actual commands, results, decisions, tests, review findings>. No invented evidence.

<!-- After the red test is reviewed, commit only the test files and a work-log line.
     The RED commit hash is written into the checkpoint after that commit, so it
     lands in the later green commit. A commit cannot record its own hash.
     The green commit contains the code and the checkpoint, not edits to locked tests.
     A verified observation correction is its own replacement lock: pass on the correct implementation, fail on an intentional fault, restore, then commit. Record that newer hash as RED commit. -->
