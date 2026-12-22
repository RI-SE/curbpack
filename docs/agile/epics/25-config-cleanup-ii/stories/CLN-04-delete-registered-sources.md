# CLN-04 — Delete registered_sources.json

**Epic:** [EP-25 Config cleanup II](../EPIC.md)

**Status:** Accepted 2026-12-18. This page is not authorization to implement.

**As a person using Studio,** I want the workspace file gone, so that a pack cannot grow a section from it again.

## Acceptance behavior

### CLN4-R01 — The file is not created

**Given** a Studio workspace with no `registered_sources.json`
**When** the pack list is opened, a pack is created, and a section is added
**Then** the file is not created
**And** the seeded rows CRA Annex VII and NIS2 Article 21 are not written.

### CLN4-R02 — An old file is not read

**Given** a workspace that still has `registered_sources.json` with a `document_id` that matches a pack id
**When** that pack's sections page is opened
**Then** those rows are not sections of the pack
**And** Studio does not write the file.

### CLN4-R03 — Living pages no longer name the file

**Given** `docs/user-guides/developers.md`, `docs/user-guides/pack-developers.md`, `docs/req/pack-editor.md`, and `docs/agile/epics/02-modularize-studio/MIGRATION_COVERAGE.md`
**When** this story is done
**Then** none of them says Studio creates, reads, or writes `registered_sources.json`
**And** none of them says a missing file is seeded with CRA Annex VII or NIS2 Article 21
**And** finished stories and `impl/` are left as they were.

### CLN4-R04 — Add Section still belongs to the pack

**Given** CLN-02's empty pack
**When** the person adds a section after this story
**Then** that change goes through the loaded Pack
**And** Pack `dirty` is true
**And** Pack save writes the section in Pack `sections` on `pack.json`
**And** the section is listed after reload.
