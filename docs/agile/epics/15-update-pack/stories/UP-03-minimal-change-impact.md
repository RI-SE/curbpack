# UP-03 — Minimal requirement impact

**Status:** Updated 2026-12-11 against `version_digest`, Check binding, and `claims_affected_by_requirement`. The rows marked Already are in the code. The rows marked Still are the rest of this story. This story is not authorization to build them. Nothing in this story is no longer relevant.

Impact is the digest of the requirement that would remain after the person's choices. It is not every difference in the newer pack. The labels are for review. They do not say that a requirement is legally the same, and they do not say that a Claim passes.

**Epic:** [EP-15 — Update Pack](../EPIC.md)

**As a product maintainer**, I want the impact of the choices I am about to keep, so that I do not review a requirement whose bytes would stay the same.

**Implementation note:** Preserve Packs v2. `version_digest` already covers the requirement payload, including `discovery_hints` and `origin`. `signed` and `format_version` stay outside it. Do not add a field that marks a change as legally irrelevant.

### UP3-R01 — The digest, and a Claim that still matches

**Already.** `version_digest` changes when the requirement payload changes. `claims_affected_by_requirement` returns no claims when the two digests are equal. Check stores `match` when the Claim's `requirement_digest` equals the digest of the loaded requirement, and `stale` when it does not. A change to pack fields other than the requirement payload does not change that requirement digest. There is no label that separates law text, discovery hints, and other fields.

**Still.**

**Given** the person's choices leave a requirement's payload unchanged
**When** impact is calculated
**Then** Claims bound to that requirement are not listed for a new rebind
**And** a newer pack version alone does not put them on that list.

### UP3-R02 — What changed, as a review label

**Already.** Any payload change is a new digest. Check then stores `stale` for a Claim that still has the old digest. The page does not call that change hints-only, normative, or metadata.

**Still.**

**Given** an accepted change to `references[].law_text` or another meaning-bearing field
**When** impact is calculated
**Then** that requirement is marked for human review
**And** the mark does not say the product complies.

**Given** an accepted change to `discovery_hints` and the law text is unchanged
**When** impact is calculated
**Then** the digest difference is shown
**And** the Claim binding stays `stale`
**And** the label says the change is hints-only
**And** the Claim is not rebound.

**Given** the field, or which requirement it belongs to, cannot be told
**When** impact is calculated
**Then** the item stays marked for review.

### UP3-R03 — Added and removed requirements

**Already.** `compare_copies` can name an id that is only on one side. Check stores `missing` when the Claim's namespace, pack id, and requirement id were not in the packs the run loaded. That reading is the pack the run loaded.

**Still.**

**Given** the choices add a requirement, or remove one that has Claims
**When** impact is calculated
**Then** an addition is named for Claim coverage
**And** a removal names the Claims that need a decision
**And** the Claim files stay as they are.

### UP3-R04 — The set follows the choices

**Already.** Nothing recomputes impact from a set of field choices. The Extract again form's old and new choices are PE-08.

**Still.**

**Given** the person turns an upstream field change off
**When** impact is calculated again
**Then** the set is the requirements whose digest would change under the new choices
**And** the same choices return the same set.

**No longer relevant.** None.
