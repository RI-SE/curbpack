# CLN-03 — Create Pack

**Epic:** [EP-25 Config cleanup II](../EPIC.md)

**Status:** Accepted 2026-12-18. This page is not authorization to implement.

**As a person adding a pack to a project,** I want one control called Create Pack, so that I am not also keeping the term Pack Source.

## Acceptance behavior

### CLN3-R01 — The control is Create Pack

**Given** an open product repository
**When** the pack list is shown
**Then** the control that creates a pack says Create Pack
**And** the dialog title says Create Pack
**And** that control does not say Add Pack Source.

### CLN3-R02 — Saving writes an empty pack

**Given** the Create Pack dialog
**When** the person saves a name and an adapter
**Then** the product repository gains `pack.json` for that pack under `packs_dir`
**And** that Pack's `sections` lists no section
**And** the pack id is listed in that repository's `curbpack.json`
**And** the directory contains no Requirement
**And** the sections page for that pack lists no section.

Edit Pack Source is unchanged.

### CLN3-R03 — The guides use the same name

**Given** `docs/user-guides/developers.md` and `docs/user-guides/pack-developers.md`
**When** this story is done
**Then** the step that creates a pack says **Create Pack**
**And** neither page says **Add Pack Source**
**And** both still say the name follows `namespace_base` from `curbpack.json`, the official document name and the URL are entered, saving does not extract, and a second adapter is a second pack
**And** **Edit Pack Source** stays the name of the edit control.
