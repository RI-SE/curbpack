# CLN-06 — The repository list is in the user file

**Epic:** [EP-21 Clean up stray configuration files](../EPIC.md)

**Status:** Accepted 2026-12-18. This page is not authorization to implement.

**As a person with several product repositories,** I want that list stored with my Studio settings, so that the workspace file is not a second copy.

The row stays `id`, `name`, `path`, and `last_status`. An empty list still scans the workspace for a child directory that has `curbpack.json`, and that scan writes the user file.

## Acceptance behavior

### CLN6-R01 — The project page reads the user file

**Given** a user studio file whose repository list has one row, id `product`
**And** the workspace has no `product_repos.json`
**When** the project page is opened
**Then** the page lists `product`
**And** `product_repos.json` is not created.

### CLN6-R02 — Adding a repository writes the user file

**Given** the user file lists `product`
**When** the person adds a repository that is an existing directory
**Then** the user file lists both rows
**And** `product_repos.json` is not written.

### CLN6-R03 — An old workspace file is not the source

**Given** `product_repos.json` lists `old`
**And** the user studio file lists `product`
**When** the project page is opened
**Then** the page lists `product`
**And** Studio does not write `product_repos.json`.

### CLN6-R04 — Living pages name the user file

**Given** `docs/reference/workspace.md`, `docs/reference/configuration.md`, and `docs/agile/epics/02-modularize-studio/MIGRATION_COVERAGE.md`
**When** this story is done
**Then** they say the repository list is in the user studio file
**And** they do not say Studio creates, reads, or writes `product_repos.json`
**And** finished stories and `impl/` are left as they were.
