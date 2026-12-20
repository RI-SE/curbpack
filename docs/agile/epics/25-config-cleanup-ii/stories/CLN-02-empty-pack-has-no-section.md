# CLN-02 — An empty pack has no section

**Epic:** [EP-25 Config cleanup II](../EPIC.md)

**Status:** Accepted 2026-12-18. This page is not authorization to implement.

**As a person who has just created a pack,** I want it empty until I add a section, so that Extract runs on a section I chose.

## Acceptance behavior

### CLN2-R01 — Only pack.json means no section

**Given** a pack directory that contains only `pack.json`
**When** its sections page is opened
**Then** no section is listed
**And** the page offers Add Section
**And** Extract is not offered.

### CLN2-R02 — Add Section, then Extract

**Given** that empty pack
**When** the person adds one section
**Then** the page lists that section
**And** Extract is offered for it
**And** reloading the page still lists it
**And** the section is in the product repository
**And** `registered_sources.json` is not the place it was stored.

Remembering that section before any Requirement exists must not add a Packs v2 field. If no existing pack file can hold it, this story stops before code.

### CLN2-R03 — The guides say the pack starts empty

**Given** `docs/user-guides/developers.md` and `docs/user-guides/pack-developers.md`
**When** this story is done
**Then** both say an empty pack lists no section
**And** both say **Add Section** is what adds the first section
**And** both say **Extract** is offered after that section exists
**And** neither says a section is registered from a workspace catalog.
