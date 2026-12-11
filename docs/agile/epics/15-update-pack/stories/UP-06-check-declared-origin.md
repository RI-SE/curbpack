# UP-06 — Check declared origin against a nominated source

**Status:** Updated 2026-12-11 against the requirement page and `read_digest`. The rows marked Already are in the code. The rows marked Still are the rest of this story. This story is not authorization to build them. Nothing in this story is no longer relevant.

`origin` records the published pack and version that were copied. A signature verifies the bytes it covers. The two readings stay separate. `origin` has no digest. This story does not add one.

**Epic:** [EP-15 — Update Pack](../EPIC.md)

**As a recipient of a third-party Pack**, I want to point at the pack a requirement says it came from, so that the stored origin is not read as proved history.

**Implementation note:** Preserve Packs v2. Use `read_digest` and the keys already configured locally. Do not fetch a certificate. Do not add a predecessor digest. Decided 2026-12-11 on [UP-04](UP-04-preview-and-selective-apply.md). Taking the whole requirement from the newer pack sets `origin` on that requirement and drops `signed`. Taking fields leaves `origin` as stored. This story checks origin. It does not rewrite it.

### UP6-R01 — Origin and signature, as stored

**Already.** The requirement page shows the origin keys that are set, and signature status as valid, invalid, or unsigned. `read_digest` reports unsigned when there is no signed block. It reports not verifiable when the named key is absent. It reports invalid when the bytes are not the signed digest. `publish_requirement` refuses a requirement that has `origin`. `approve_working_copy` requires `origin` and signs that local payload. A publisher signature does not verify the local payload, because `origin` is part of the digest. The page does not say the derivation was verified. There is no action that takes a nominated predecessor directory and compares it with `origin`.

**Still.**

**Given** a requirement whose origin names a pack, a version, and a requirement id, and the person supplies that signed pack plus a trusted key
**When** Check origin runs
**Then** the page reports whether the namespace, pack id, version, and requirement id match
**And** it reports the predecessor signature from `read_digest`
**And** it shows a read-only difference against the local requirement
**And** the origin relationship is described as what the requirement asserts
**And** the files are unchanged.

**Given** origin names one namespace and pack, and the supplied pack is another
**When** Check origin runs
**Then** the mismatch is shown
**And** the page does not say the origin was verified.

**Given** the person supplies no pack, or a signature whose key is not in the local trust
**When** Check origin runs
**Then** a missing pack is reported as missing
**And** an unknown key is reported as not verifiable
**And** neither result is shown as verified.

**Given** a signed predecessor whose bytes no longer match the signature
**When** Check origin runs
**Then** the result is invalid
**And** that result is distinct from unsigned.

**Given** a requirement whose origin names a publisher, and an intermediate copy also exists
**When** the person checks the requirement against that publisher pack
**Then** the page reports the supplied pack and the stored origin
**And** it does not say the intermediate copy never existed.

### UP6-R02 — The check writes nothing

**Already.** `read_digest` and the requirement page do not write the pack, the signature, or the Claims.

**Still.** Nothing, once UP6-R01 leaves the source, the local requirement, the signature, and the Claims unchanged.

**No longer relevant.** None.
