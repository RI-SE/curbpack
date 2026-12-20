# CLN-05 — The open repository is in the user file

**Epic:** [EP-21 Clean up stray configuration files](../EPIC.md)

**Status:** Accepted 2026-12-18. This page is not authorization to implement.

**As a person opening a product repository,** I want that choice stored with my Studio settings, so that the workspace file is not a second copy.

## Acceptance behavior

### CLN5-R01 — The user file names the open repository

**Given** a user studio file whose open repository id is `product`
**And** the workspace has no `open-repo.json`
**When** the pack list is opened
**Then** the open repository is `product`
**And** `open-repo.json` is not created.

### CLN5-R02 — Switching writes the user file

**Given** the open repository is `product`
**When** the person switches to a repository that is in the repository list
**Then** the user studio file holds that repository id
**And** `open-repo.json` is not written.

### CLN5-R03 — An old workspace file is not the source

**Given** `open-repo.json` names `old`
**And** the user studio file names `product`
**When** the pack list is opened
**Then** the open repository is `product`
**And** Studio does not write `open-repo.json`.

### CLN5-R04 — Living pages name the user file

**Given** `docs/reference/workspace.md`, `docs/reference/configuration.md`, and `docs/agile/epics/02-modularize-studio/MIGRATION_COVERAGE.md`
**When** this story is done
**Then** they say the open repository id is in the user studio file
**And** they do not say Studio creates, reads, or writes `open-repo.json`
**And** finished stories and `impl/` are left as they were.
