# UP-02 — Three-way upstream and local comparison

**Status:** Updated 2026-12-11 against `compare_copies` and the Extract again form. The rows marked Already are in the code. The rows marked Still are the rest of this story. This story is not authorization to build them. Nothing in the comparison itself is no longer relevant.

The open repository loads one pack version, as [UP-01](UP-01-select-and-identify-versions.md) says. `compare_copies` reads two directories. The Extract again form is [PE-08](../../done/01-pack-editor/stories/done/PE-08-re-extract-and-compare.md). This story is the third snapshot: the published version named by `origin`, the local requirement, and the newer pack.

**Epic:** [EP-15 — Update Pack](../EPIC.md)

**As a local Pack maintainer**, I want to see what the publisher changed and what I changed, so that an incoming pack does not overwrite the local text.

**Implementation note:** Preserve Packs v2. Match a requirement by namespace, pack id, and requirement id. Do not add a diff store. Do not pair requirements by similar law text. Field choices are whole editable fields. Subfield blending stays on the Extract again form.

### UP2-R01 — Two directories, by requirement id

**Already.** `compare_copies` reads two directories and writes nothing. It matches requirement ids. It returns unchanged ids, changed field names, ids only on the left, ids only on the right, possible split, possible consolidation, and ambiguous. A split or consolidation edge needs the same source identifier and the same locator. More than one candidate is ambiguous. `/requirements/compare` shows that result for two workspace copies of one pack id. The same inputs return the same result. The Extract again form shows the old value and the new value for one requirement.

**Still.** Nothing for that two-directory reading. The three packs are UP2-R02.

### UP2-R02 — Publisher change, local change, and conflict

**Already.** The two-directory reading has no third snapshot, so it does not name a field as publisher-only, local-only, or a conflict.

**Still.**

**Given** the origin version and the local requirement agree on a field, and the newer pack changes it
**When** the comparison runs
**Then** that field is a publisher change
**And** the local requirement is left as it is.

**Given** the local requirement differs from the origin version, and the newer pack equals the origin version
**When** the comparison runs
**Then** the field is shown as a local change
**And** the local value stays the one that is kept.

**Given** the local requirement and the newer pack both differ from the origin version, and they differ from each other
**When** the comparison runs
**Then** the field is shown as a conflict
**And** the local value is left as it is.

**Given** the local requirement and the newer pack carry the same new value
**When** the comparison runs
**Then** the field is not a conflict
**And** namespace and origin stay as they are on each requirement.

### UP2-R03 — Added, removed, and ambiguous ids

**Already.** `compare_copies` lists ids that are only on one side. Leftover ids can be a possible split or a possible consolidation when the source identifier and the locator match. More than one candidate is ambiguous. The Extract again list keeps a requirement that is only in the pack, and that cell is PE-08.

**Still.**

**Given** the newer pack adds a requirement, or the origin version has a requirement the newer pack does not
**When** the comparison runs
**Then** the page names the id as added or removed
**And** an id change that could be a split or a merge stays ambiguous
**And** similar law text is not used as a match
**And** the files are unchanged.

**No longer relevant.** None.
