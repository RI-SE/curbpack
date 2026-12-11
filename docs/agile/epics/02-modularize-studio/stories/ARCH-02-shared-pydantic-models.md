# ARCH-02 — Shared contract implementation

**Status:** Specified. Updated 2026-12-11 against the tree. The rows marked Already are in the code. The rows marked Still are the rest of this story. This story is not authorization to implement the remaining work.

**Epic:** [EP-02](../EPIC.md)

**As a developer**, I want shared Pydantic contracts that faithfully implement the approved Packs v2 specification, so that the later FastAPI boundary can validate without changing persisted data.

`docs/reference/packs2.md` stays the persistent contract. This story does not add a field.

### ARCH2-R01 — Shared models

**Already.** There is no `models/pydantic/` package. Persistent checks stay the hand-written functions in `common/validate.py`, including `validate_requirement`, `validate_pack`, `validate_claim`, `validate_run_result`, and `validate_curbpack_config`. VR-00 and VL-00 are DONE under EP-11. Their contracts are already the approved ones. This story has not turned them into Pydantic models.

**Still.**

**Given** an approved Pack, Requirement, Claim, Run Result, or Review Report fixture
**When** one public model in `models/pydantic/` replaces one validation use-site
**Then** the fixture round-trips with the same persistent data, signing and digest behavior, and intended defaults
**And** the next use-site waits until that one has been checked
**And** a difference from `packs2.md` is reported
**And** this story does not store that difference as a new field.

### ARCH2-R02 — Invalid payloads

**Already.** The hand-written validators still reject the cases they already reject.

**Still.**

**Given** an invalid payload or a bad path or reference
**When** it is validated through the new model
**Then** it is rejected
**And** the existing checks stay in force.

### ARCH2-R03 — JSON Schema

**Already.** JSON Schema is not generated from Pydantic. No Pydantic models exist to generate it from.

**Still.**

**Given** a caller that needs JSON Schema
**When** the schema is produced
**Then** it is generated from the shared Pydantic models
**And** an OpenAPI document is not the compatibility check.

Private types stay local unless they are shared. FastAPI request objects stay out of `impl/`.

### No longer relevant

Waiting for VR-00 and VL-00 to be approved. Both are DONE. This story still follows those contracts.
