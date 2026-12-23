# Implementation authorization

Recorded 2026-12-23 from the maintainer.

A story selected into an active sprint is authorized for implementation when its acceptance criteria are approved, all required product decisions are recorded, and genuine prerequisites are satisfied.

No additional maintainer approval is required for implementation plans, test design, RED/GREEN transitions, reviews, or commits within the approved scope.

The agent implements, tests, reviews, fixes, and completes the story autonomously.

The agent must not change accepted requirements, weaken tests to match implementation, or introduce unapproved product behavior.

Stop only when a genuine product decision is missing, an accepted contract conflicts with another, or an action exceeds the authorized scope.

## Active sprint

The active sprint is **sprint1 config-homes** in [BACKLOG.md](BACKLOG.md): CLN-05 and CLN-06 as one user-file format update with two plan steps, then CLN-07.

Saved-document load, convert, and save follow [policies/serialized-data.md](../../policies/serialized-data.md).

CLN-04 is DONE. ARCH stays paused. A story outside the active sprint is not authorized by this page.

## Current gate

CLN-05 and CLN-06 acceptance criteria are approved. The recorded decisions are in [questions/CLN-05.md](questions/CLN-05.md) and [questions/CLN-06.md](questions/CLN-06.md). The user file holds one `target_repo` object: `open_repository` is the open repository id as a string, and `repos` is the list of `id`, `name`, `path`, and `last_status`. A missing `open_repository` means no open repository. The product `curbpack-studio.json` cannot set those keys. Adding the keys follows `policies/serialized-data.md`: one bump of the user-file format version, and one convert from the previous format.

CLN-07 waits for that format update. CLN-07 has no extra product question.
