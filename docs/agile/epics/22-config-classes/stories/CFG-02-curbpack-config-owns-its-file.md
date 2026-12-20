# CFG-02 — curbpack.json has one class

**Epic:** [EP-22 A configuration is a class](../EPIC.md)

**Status:** Accepted 2026-12-18. This page is not authorization to implement. On 2026-12-20 GEN-01 took the rule that `CurbpackConfig` is the only reader and the only writer of `curbpack.json`. This story still owns the remaining configuration work that GEN-01 does not name.

**As a person working in a project,** I want `curbpack.json` to be the root of that repository, so that packs, claims, results, and reports come from that file and nowhere else.

## Acceptance behavior

### CFG2-R01 — The class is the only reader

**Given** an open product repository with `curbpack.json`
**When** Studio or curbcheck needs the packs, the directory paths, the namespace, or the requirement selection
**Then** that read goes through `CurbpackConfig`
**And** the file has no user-home overlay
**And** no page reads a workspace pointer in place of this file.

### CFG2-R02 — The class is the only writer

**Given** a change to the product configuration
**When** that change is saved
**Then** `CurbpackConfig` writes `curbpack.json`
**And** the class applies its own format upgrade on load and writes the current format version on save
**And** `app/server.py`, `discovery/door.py`, and the pack editor do not write the file themselves.

### CFG2-R03 — The unused pointer preference is gone

**Given** `_claim_requirement_catalog` in `app/server.py`
**When** this story is done
**Then** that function is gone
**And** a claim list for the open repository comes from `CurbpackConfig`
**And** `docs/reference/workspace.md` and `docs/reference/configuration.md` still say this class owns the file.
