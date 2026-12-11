# UP-05 — Worklist for affected Claims

**Status:** Updated 2026-12-11 against `claims_unresolved_for_requirement`, Check binding, and Review. The rows marked Already are in the code. The rows marked Still are the rest of this story. This story is not authorization to build them. Nothing in this story is no longer relevant.

The worklist is the Claims whose requirement digest would change under the accepted update. It uses the Claims already stored for the open repository. It does not start a new Claim life cycle.

**Epic:** [EP-15 — Update Pack](../EPIC.md)

**As a product reviewer**, I want the Claims that could need work after the update I accepted, so that the others stay as they are.

**Implementation note:** Preserve Packs v2. A `match` means the Claim's `requirement_digest` is the requirement's `version_digest`. It does not mean the evidence is enough, and it does not mean Check passed. Rebind stays the existing `rebind_requirement`. Discovery, Review, and Later stay the existing links.

### UP5-R01 — Unresolved Claims on the requirement

**Already.** The requirement editor lists each Claim in the open repository's `claims_dir` whose namespace, pack id, and requirement id match, and whose `requirement_digest` is not `version_digest` of the open requirement. It shows the Claim id, the recorded digest, and the current digest. A Claim that still matches is omitted. Review Claim is a GET of `/claims` with the Claim fragment. Discovery opens `/discover/claims/<requirement-id>` for that repository and pack. Later is a link that posts nothing. The editor does not write the Claim. A Claim for another namespace is not included. `claims_affected_by_requirement` returns the Claims bound to the previous digest when the new digest differs, and returns none when the digests are equal. The pages do not call it for an update.

**Still.** Nothing for that per-requirement list. The update worklist is UP5-R02.

### UP5-R02 — Only the Claims the update would touch

**Already.** Check stores `match`, `stale`, or `missing` on the run result. `missing` means that namespace, pack id, and requirement id were not in the packs the run loaded. Review shows those words apart from the Check outcome. There is no list of Claims for an accepted pack update, and there is no hints-only label.

**Still.**

**Given** an accepted update that changes the digest of some requirements
**When** the person opens the affected Claims
**Then** the list names each Claim bound to those requirements
**And** a Claim whose requirement digest is unchanged is not on the list
**And** the page shows how many Claims were read
**And** `match`, `stale`, and `missing` are shown apart from the review label and the Check outcome.

**Given** the accepted change is only `discovery_hints`
**When** the update has been applied
**Then** the Claim file is unchanged
**And** the binding is `stale`
**And** the label may say the review is light
**And** the Claim is not rebound.

**Given** a Claim on that list
**When** the person chooses Review, Rebind and Sign, Discovery, or Later
**Then** the existing page opens with the same repository, namespace, pack id, and requirement id
**And** Later writes nothing.

### UP5-R03 — A removed requirement, and old reports

**Already.** Check stores `missing` when the requirement was not loaded. Rebind and Sign on Review calls `rebind_requirement` and drops `signed` when the binding changes. Update does not delete Claim files, because there is no Update Apply. Historical run results and review reports are separate files. Nothing in pack compare rewrites them.

**Still.**

**Given** an accepted removal of a requirement that has Claims
**When** impact is shown
**Then** those Claims show `missing` for the resulting pack
**And** the page asks for a decision
**And** the Claim files stay on disk.

**Given** signed Claims, run results, and review reports from before the update
**When** the person previews or applies
**Then** those files are unchanged.

**No longer relevant.** None.
