# UP-04 — Preview and selectively adopt upstream changes

**Status:** Updated 2026-12-11 against `apply_transfer`, `save_working_requirement`, and the Extract again form. The rows marked Already are in the code. The rows marked Still are the rest of this story. This story is not authorization to build them. Using the Extract again form as this Apply is no longer relevant.

Apply would write the accepted fields into the local pack. That pack is the one directory the open repository loads, decided on [UP-01](UP-01-select-and-identify-versions.md). The older pack and the newer pack stay as they were. Decided 2026-12-11. Taking fields drops `signed` and leaves `origin` as stored, the same write Extract already does. Update also offers taking the whole requirement from the newer pack. That write replaces the local requirement with the publisher requirement, sets `origin` from that pack's namespace, pack id, version, and requirement id, and drops `signed`. The publisher signature stays on the publisher file. The local requirement is unsigned until someone signs it. A requirement that is not taken stays as stored. The Extract again form is [PE-08](../../done/01-pack-editor/stories/done/PE-08-re-extract-and-compare.md).

**Epic:** [EP-15 — Update Pack](../EPIC.md)

**As the owner of a locally adapted Pack**, I want to keep some local fields and take some publisher fields, so that the repository still has one pack to load.

**Implementation note:** Preserve Packs v2. Do not add an origin field. Do not add a second version directory under the pack id. Taking fields leaves `origin` as stored and drops `signed` on the changed requirement. Taking the whole requirement sets `origin` from the newer pack and drops `signed`. The publisher signature is not copied onto the local requirement. A requirement that is not taken keeps its origin and its signature. Do not write Claims, run results, or review reports.

### UP4-R01 — A preview that writes on Apply

**Already.** The Extract again form shows old and new and writes a field only when it is chosen new. That form compares an extraction with the pack. `apply_transfer` writes one named field into a workspace working copy after the source digest and the destination digest still match. It refuses a published destination. It drops `signed` when the payload changes. It does not change `origin`. It does not write Claims, run results, or review reports. `save_working_requirement` refuses a digest that changed since it was read. No current write reads `origin.version` against a newer publisher pack.

**Still.**

**Given** a local field conflicts with the newer pack and the person keeps the local value
**When** Apply finishes
**Then** that field is the local value
**And** another field the person accepted is taken from the newer pack
**And** the origin version and the newer pack are byte for byte as they were
**And** the requirement's stored `origin` stays.

**Given** the newer pack omits a requirement that has Claims
**When** the preview opens
**Then** the requirement stays
**And** removing it takes an explicit action
**And** the preview names the Claims
**And** the Claim files stay as they are.

### UP4-R02 — One loaded copy, or no write

**Already.** `_pack_version_dir` loads one version directory. A second version directory is an error. `take_ownership` and zip import write a new workspace copy through a temporary directory, and remove that directory when the write fails. Those writes are ownership and import.

**Still.**

**Given** a confirmed preview
**When** Apply succeeds
**Then** the local pack holds the accepted result
**And** the origin version and the newer pack are unchanged.

**Given** the source bytes or the local bytes changed after the preview
**When** Apply is requested
**Then** Apply is refused
**And** the files stay as they are
**And** the person can preview again.

**Given** a requirement payload changes
**When** Apply writes it
**Then** the previous signature is not kept on the new bytes
**And** an unchanged payload keeps its bytes.

**Given** the person takes the whole requirement from the newer pack
**When** Apply finishes
**Then** the local requirement is that publisher requirement
**And** `origin` is the namespace, pack id, version, and requirement id from that pack
**And** `signed` is absent
**And** the publisher file still has the publisher signature and no `origin`
**And** the newer pack file is unchanged.

**Given** the person cancels, or the write fails
**When** Apply stops
**Then** the loaded pack is the pack from before Apply
**And** a partial pack is not left as the loaded version.

**No longer relevant.** Treating Extract again, New, Updates, and Apply as this story.
