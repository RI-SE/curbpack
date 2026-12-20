# CLN-07 — The remembered adapter is in the product file

**Epic:** [EP-21 Clean up stray configuration files](../EPIC.md)

**Status:** Accepted 2026-12-18. This page is not authorization to implement.

**As a person extracting into a product repository,** I want the last adapter stored in that repository's studio file, so that the workspace file is not a second copy.

The value is the string `source_adapter.json` stores as `adapter_id`. A missing value is `cra`, the same default as a missing file. The product file's allow-list includes this field. The user file does not hold it.

## Acceptance behavior

### CLN7-R01 — A form without an adapter uses the product file

**Given** the product studio file remembers `cra-xml`
**And** the workspace has no `source_adapter.json`
**When** extract is posted without `adapter_id`
**Then** the extract uses `cra-xml`
**And** `source_adapter.json` is not created.

### CLN7-R02 — Choosing an adapter writes the product file

**Given** an open product repository
**When** the person posts an adapter id
**Then** that repository's studio file remembers it
**And** `source_adapter.json` is not written
**And** another product repository's studio file is unchanged.

### CLN7-R03 — An old workspace file is not the source

**Given** `source_adapter.json` remembers `nis`
**And** the product studio file remembers `cra-xml`
**When** extract is posted without `adapter_id`
**Then** the extract uses `cra-xml`
**And** Studio does not write `source_adapter.json`.

### CLN7-R04 — Living pages name the product file

**Given** `docs/reference/workspace.md`, `docs/reference/configuration.md`, and `docs/agile/epics/02-modularize-studio/MIGRATION_COVERAGE.md`
**When** this story is done
**Then** they say the remembered adapter id is in the product studio file
**And** they do not say Studio creates, reads, or writes `source_adapter.json`
**And** finished stories and `impl/` are left as they were.
