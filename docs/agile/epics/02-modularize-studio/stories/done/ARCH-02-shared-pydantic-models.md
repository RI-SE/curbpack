# ARCH-02 — Shared contract implementation

**Status:** DONE for ARCH2-R01 and ARCH2-R02 (2026-12-15). ARCH2-R03 (JSON Schema generation) is delivered under [DOC-04](../../../done/01-pack-editor/stories/done/DOC-04-single-persistent-model.md) (`models/schema/`, `scripts/generate_document_schemas.py`). Evidence in `impl/ARCH-02.md`.

**Epic:** [EP-02](../../EPIC.md)

**As a developer**, I want shared Pydantic contracts that faithfully implement the approved Packs v2 specification, so that the later FastAPI boundary can validate without changing persisted data.

`docs/reference/packs2.md` stays the persistent contract. This story does not add a field.

Decided 2026-12-14. The shared models in `models/pydantic/` are the saved JSON documents that already have a normative page:

- `docs/reference/packs2.md`: Pack, Requirement, Claim, and `curbpack.json`. Signature, `origin`, and `discovery_hints` are fields of those documents.
- `docs/reference/outputs.md`: the run result, the review report, and the remedy report.
- `docs/reference/studio-internal.md`: `review_items.json`.

Each of those pages stays the norm for its documents. A model implements the page. A difference is reported and is not stored as a new field. Check arguments stay the JSON Schema in `available_checks.json`.

Decided 2026-12-14. All eight are done, one document at a time, in this order: Pack, run result, Claim, Requirement, `curbpack.json`, review report, remedy report, `review_items.json`. The model performs the field checks. The current function stays for every call that has not moved yet. The saved bytes stay as they were. A document the class rejects and the current function accepts stops that document's step and is reported.

Decided 2026-12-15. Each saved document has one Pydantic class, and that class is only the current version. `Pack` is that class for a Pack. The same rule applies to every document named above, in the whole repository. The class owns the upgrade functions. Each function takes a dict and returns a dict. It upgrades one stored version to the next, or raises when that step cannot be done. A missing `format_version` is version 0. A lower version runs those functions, one step at a time, until the dict is the current version. A newer version raises before a function runs. The file is not written. The last act is to construct the class from that modern dict. `from_file` reads the file into a dict and does this. A classmethod that takes a string parses that string into a dict and does this. That string entry is the later FastAPI body. This decision does not start a route. A caller that needs a dict calls `model_dump()`.

Migration is two steps, in this order, one document at a time, Pack first. Step 1 builds the class until the paragraph above holds, and it changes no caller and no existing test. Step 2 switches that document's code and tests to the class. The current validation function stays for every call that has not moved.

Decided 2026-12-14. `read_json` rejects a file larger than 1 MiB before it parses the text. The file is not written. The largest saved document in the tree is under 16 KiB. The pack digest in `common/canonical.py` uses the same bound before it parses a file. A member that is not JSON and is over that bound is refused, so those bytes are not hashed as stored. A file at or under the bound is then checked as already decided.

Decided 2026-12-14. Each model forbids an unknown field and does not coerce a type. The string `"1"` is not the integer `1`. A file the current function accepts still passes. A file it rejects still fails. A disagreement either way stops that step and is reported. A later contract change is a new version, as already decided.

Decided 2026-12-14. When step 2 moves `read_pack`, that call runs `validate_pack` and `Pack` on the same raw dict, with the same `sealed` argument. The upgrade functions run only when both accept. A disagreement either way stops the step and is reported. The file is not written. `signed` is the field. The class exposes `is_signed()` for that field. `sealed` stays the caller's demand that the field be present. The digest stays in `common/canonical.py` and `common/signing.py`. The class calls those functions with the dict from the file. `model_dump()` is not the hashed bytes. The pack seal remains the directory digest. `sign` and `unsign` are not part of this change. The caller that needs a dict calls `model_dump()`.

A FastAPI route validates the body it accepts with a Pydantic model on that router. A model that exists only for that request stays on the router. It is not one of the shared models, and it does not enter `impl/`. This decision does not start the implementation.

### ARCH2-R01 — Shared models

**Already.** `models/pydantic/` holds one class per saved document. Step 1 and step 2 are done for all eight: Pack, RunResult, Claim, Requirement, CurbpackConfig, ReviewReport, RemedyReport, ReviewItems. Readers return the class; `load_*` returns `model_dump()`. Hand-written validators remain for agreement checks inside `_shape`.

**Given** an approved fixture for one saved document named in the 2026-12-14 decision: Pack, Requirement, Claim, `curbpack.json`, run result, review report, remedy report, or `review_items.json`
**When** one public model in `models/pydantic/` replaces one validation use-site
**Then** the fixture round-trips with the same persistent data, signing and digest behavior, and intended defaults
**And** the next use-site waits until that one has been checked
**And** a difference from `packs2.md` is reported
**And** this story does not store that difference as a new field.

### ARCH2-R02 — Invalid payloads

**Already.** The models and readers reject invalid payloads the matching validators reject. `read_json` refuses files over 1 MiB before parse.

**Given** an invalid payload or a bad path or reference
**When** it is validated through the new model
**Then** it is rejected
**And** the existing checks stay in force.

### ARCH2-R03 — JSON Schema

**Already.** The eight Pydantic models exist and can produce JSON Schema.

**Still (deferred).** No checked-in generated schema and no named caller yet. DOC-04 owns generation when that caller is named.

**Given** a caller that needs JSON Schema
**When** the schema is produced
**Then** it is generated from the shared Pydantic models
**And** an OpenAPI document is not the compatibility check.

Private types stay local unless they are shared. FastAPI request objects stay out of `impl/`.

### No longer relevant

Waiting for VR-00 and VL-00 to be approved. Both are DONE. This story still follows those contracts.
