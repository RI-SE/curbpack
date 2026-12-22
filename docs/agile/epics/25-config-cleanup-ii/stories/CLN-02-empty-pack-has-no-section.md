# CLN-02 — An empty pack has no section

**Epic:** [EP-25 Config cleanup II](../EPIC.md)

**Status:** Accepted 2026-12-18. This page is not authorization to implement. On 2026-12-22 the maintainer decided that `sections` is a field on Pack, that Pack's convert to version 2 fills that field with the current locator derivation, and that Add Section changes the loaded Pack and sets Pack `dirty`.

**As a person who has just created a pack,** I want it empty until I add a section, so that Extract runs on a section I chose.

## Acceptance behavior

### CLN2-R01 — Only pack.json means no section

**Given** a pack directory that contains only `pack.json`
**And** that Pack's `sections` lists no section
**When** its sections page is opened
**Then** no section is listed
**And** the page offers Add Section
**And** Extract is not offered
**And** Pack load has filled `sections`
**And** the page reads the sections from that loaded Pack.

### CLN2-R02 — Add Section, then Extract

**Given** that empty pack, loaded
**When** the person adds one section
**Then** that change goes through the loaded Pack
**And** Pack `sections` lists that section
**And** Pack `dirty` is true
**And** the page lists that section
**And** Extract is offered for it
**And** Pack save writes `sections` on `pack.json` in the product repository
**And** reloading the page still lists it
**And** the saved Pack uses format version 2.

### CLN2-R03 — An older pack is converted by Pack

**Given** a pack stored without `sections`
**And** that pack has a Requirement whose locator is `VII.3`
**When** Pack loads that pack
**Then** Pack's convert to version 2 sets `sections` from the current locator derivation
**And** `VII.3` yields section `VII`
**And** the converted Pack in memory has explicit `sections`
**And** Pack `dirty` is false
**And** `pack.json` and the Requirement files are unchanged.

### CLN2-R04 — After load the page reads Pack sections

**Given** a Pack that has been loaded
**When** its sections page is opened
**Then** the listed sections are that Pack's `sections`
**And** Add Section on that page changes the same loaded Pack
**And** that change sets Pack `dirty`.

### CLN2-R05 — The guides say the pack starts empty

**Given** `docs/user-guides/developers.md` and `docs/user-guides/pack-developers.md`
**When** this story is done
**Then** both say an empty pack lists no section
**And** both say **Add Section** is what adds the first section
**And** both say **Extract** is offered after that section exists
**And** neither says a section is registered from a workspace catalog.
