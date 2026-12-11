# ARCH-05 — Baseline and test every migration step

**Status:** Specified. Updated 2026-12-11 against [MIGRATION_COVERAGE.md](../MIGRATION_COVERAGE.md) and the current modules. The rows marked Already are recorded there and match the files this update opened. The rows marked Still are the rest of this story. This story is not authorization to implement the remaining work.

**Epic:** [EP-02](../EPIC.md)

**As a developer**, I want a verified baseline and a passing gate after each small extraction, move and architecture change, so that a failure points to a single bounded edit.

This update did not re-run `make test`.

### ARCH5-R01 — The baseline and the closed stages

**Already.** `MIGRATION_COVERAGE.md` records the baseline of 2026-11-06 and a gate note for MIG-01 through MIG-122. It marks stage 3 closed. Stages 4, 5, and 6 are recorded as not started. The modules named in that close are the ones in the tree: backend bodies under `studio/*/impl/`, old modules re-exporting them, `app/server.py` still the HTTP server, no `models/pydantic/`, and no FastAPI app. The HTTP and UI columns in that file are not started.

**Still.** Nothing for another baseline of the pilot that file already inventoried.

### ARCH5-R02 — A gate for each later change

**Already.** The extract, move, and separate steps through MIG-122 have gate notes in the coverage file. Those notes are not a FastAPI test and not a browser test.

**Still.**

**Given** one Pydantic use-site, one FastAPI route, or one TypeScript page
**When** that change is made
**Then** the focused tests for that change are run before the next change
**And** a FastAPI route is tried with a valid request, an invalid request, and an unauthorized request before the old handler is removed
**And** a TypeScript page is driven in the browser through REST before the Python page is removed
**And** a failed gate stops the next change.

A file move does not mark a row verified. An import check does not mark a row verified. A static screenshot does not mark a TypeScript page verified.

### ARCH5-R03 — The epic is not complete

**Already.** Required flows still have open HTTP and UI columns. `claims/ui/http.py` stays until a router exists. `checks/__main__.py` stays until the CLI lives in `curbcheck/cli.py`. The old re-export modules stay.

**Still.**

**Given** this epic is called complete
**When** the coverage file and the tests are reviewed
**Then** every required flow is accounted for
**And** no required coverage row is left open
**And** the path Pack, Claim and Discovery, Check, Compile, and Review has been run
**And** the CLI and packaging smoke checks have been run
**And** the old `app/server.py` path and the temporary adapters are removed only after their callers are accounted for.

### No longer relevant

None.
