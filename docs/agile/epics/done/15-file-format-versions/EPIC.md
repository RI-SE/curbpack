# EP-15 — File format versions

**Status:** FINISHED 2026-12-15. [FMT-01](stories/done/FMT-01-version-and-upgrade-chain.md) matches the code. Integer `format_version`. Nothing left in the product. A later step 1 to 2 is a new story. This page is not authorization for that step.

**Starts when:** Scheduled. Does not block EP-01. Does not wait for EP-11.

## Goal

`curbpack.json`, a Pack, a Requirement, and a Claim each carry a format version. A reader loads an older file up to the version the running code understands, in memory. Saving that result is a separate step.

## Why this epic exists

The contract has already moved once without a version on the file. `unsigned_requirements` was removed and `namespace_base` became required on `curbpack.json`. Packs and Requirements gained `namespace` and `status`. Claims gained `namespace`, `pack_id`, and `requirement_digest`. A file from before that move is rejected. Nothing records which shape it had, and nothing offers a chain of steps up to the current shape.

`upgrade_stored_claim` rewrites a retired `{check, args}` Claim into the current shape in memory. Load does not write that file.

## Rules

- The format version is a property of the file, not the Pack release in `pack.json` `version`, and not the on-disk directory `<packs_dir>/<pack-id>/<pack-version>/`.
- A missing `format_version` is version 0. Version 1 is the current contract plus the key. The production chain is that one step.
- A later contract change is a new story that adds the step 1 to 2. The chain runner applies one function per step and does not skip. Production does not register that later step.
- Load returns version 1 in memory and does not write. Convert writes version 1 for one older file. A normal save of a version-0 Requirement, or of an existing Claim without the key, keeps the key absent.
- The same load and save rule covers `curbpack.json`, `pack.json`, a Requirement, a Claim, a run result, review items, a review report, and a remedy report.

## Stories

| ID | User goal | Depends on |
| --- | --- | --- |
| [FMT-01](stories/done/FMT-01-version-and-upgrade-chain.md) | Read an older file of each kind up to the current format version, in memory, and save only when asked. DONE. | — |

Draft stories are not permission to implement. A later contract change opens its own step story. It does not grow FMT-01.

## Epic acceptance

- The saved JSON kinds in FMT-01 load as version 1 in memory and leave the file unchanged.
- The production chain is the single step 0 to 1.
- Convert writes version 1 for that one file. A normal save of a version-0 file keeps the key absent.
- A version greater than 1, or not an integer, is rejected and the file is unchanged.
- `upgrade_stored_claim` does not write the file on load.

## Out of scope

- A database of versions. Git remains the file history.
- Rewriting the reference product inside this epic. Bringing that tree onto the contract that is current when this epic is written is a direct edit, and it is the baseline the first numbered version describes.
- Changing Check behavior, signatures, or which Pack release a repository selects.
- A screen that edits the version number by hand.

## Relation to other epics

- **EP-11** defines namespace, status, origin, and Claim binding. This epic does not change those meanings. It is how a file from an earlier contract is read after a later one.
- **EP-01** is the pilot. This epic does not gate it. FMT-01 is already the behavior the pilot runs.
