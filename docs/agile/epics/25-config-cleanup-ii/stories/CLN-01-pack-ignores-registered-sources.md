# CLN-01 — A pack ignores registered_sources.json

**Epic:** [EP-25 Config cleanup II](../EPIC.md)

**Status:** Accepted 2026-12-18. This page is not authorization to implement.

**As a person opening a pack,** I want its sections to be the pack's own, so that a workspace file cannot attach a section I did not add.

## Acceptance behavior

### CLN1-R01 — A matching catalog row is not a section

**Given** `registered_sources.json` in the Studio workspace has a source with `document_id` `cra`, `adapter_id` `cra-xml`, and `section_id` `VII`
**And** the open product has a pack `cra` whose directory contains only `pack.json`
**When** that pack's sections page is opened
**Then** section VII is not shown
**And** the workspace file's bytes are unchanged.

### CLN1-R02 — The requirement no longer says the catalog is the section list

**Given** `docs/req/pack-editor.md` REQ-PE-004
**When** this story is done
**Then** that requirement says a pack's sections are that pack's
**And** it does not say opening a pack shows its registered sources from the workspace catalog
**And** `docs/user-guides/developers.md` says **Edit Sections** opens that pack's own sections.

### CLN1-R03 — The adapter cell is not a substitute for a section

**Given** the same pack and the same workspace file
**When** that pack's sections page is opened
**Then** the page does not show a row whose adapter is `cra-xml` and whose format is `formex`
**And** `formex` remains the `source_format` of the shipped `cra-xml` adapter, not a section of this pack.
