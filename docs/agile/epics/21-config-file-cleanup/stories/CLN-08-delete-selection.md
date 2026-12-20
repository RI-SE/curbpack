# CLN-08 — Delete selection.json

**Epic:** [EP-21 Clean up stray configuration files](../EPIC.md)

**Status:** Accepted 2026-12-18. This page is not authorization to implement.

**As a person working in a product repository,** I want the workspace pointer gone, so that a pack, its requirements, and its claims come from that repository's `curbpack.json`.

The pointer is `selection.json` in the Studio workspace. It remembers a working copy or a published release by `kind`, `pack_id`, and a timestamp or a version. The dated directories already in the workspace stay on disk. This story does not delete them.

## Acceptance behavior

### CLN8-R01 — The product repository wins

**Given** a product repository whose `curbpack.json` names pack `cra`
**And** the workspace has a dated working copy and a `selection.json` that points at that copy
**When** the pack list, that pack's sections, and the claims for the open repository are opened
**Then** those pages show pack `cra` from the product repository
**And** the bytes of `selection.json` are unchanged.

### CLN8-R02 — The file is not created

**Given** a workspace with no `selection.json`
**When** the pack list is opened, a section extract finishes into the product pack, and a requirement in that pack is saved
**Then** `selection.json` is not created
**And** the section extract is in the product repository.

### CLN8-R03 — The pointer is not a way to choose a pack

**Given** a workspace with no `selection.json`
**When** `POST /select-pack` or `POST /requirements/select` is sent
**Then** `selection.json` is not created
**And** the pack list still comes from the open repository's `curbpack.json`.

### CLN8-R04 — Living pages leave the pointer behind

**Given** `docs/agile/epics/02-modularize-studio/MIGRATION_COVERAGE.md`
**When** this story is done
**Then** it does not say Studio chooses a pack by writing `selection.json`
**And** finished stories and `impl/` are left as they were.
