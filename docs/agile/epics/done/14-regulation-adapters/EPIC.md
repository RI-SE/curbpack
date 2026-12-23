# EP-14 — Regulation adapters

**Status:** FINISHED 2026-12-15 for the scheduled annex stories. `cra` extracts Annex I, Annex II, Annex V, Annex VII, and Annex VIII. `cra-xml` extracts Annex VII. [AD-01](stories/done/AD-01-cra-annex-ii.md), [AD-02](stories/done/AD-02-cra-annex-v.md), and [AD-03](stories/done/AD-03-cra-annex-viii.md) are DONE. Further annexes or adapters need a new story.

**Starts when:** Scheduled. Does not block EP-01. Does not wait for EP-13.

## Goal

The CRA text adapter can extract Annexes II, V, and VIII. Studio keeps its own pinned Formex packages for official CRA and NIS2 text. This epic does not invent a regulation.

## Why this epic exists

On 2026-10-28 danielfl reviewed PE-04 and found available sections extremely thin. Annexes II, V, and VIII are in scope and not ready. Annexes I and VII are ready on the text adapter.

Studio's `nis` adapter is already Formex, with articles `Art.1`–`Art.46` ready. NIS2 Annexes I and II stay not ready because they contain tables. That limit is in Studio's Formex extractor.

`docs/ssdf/` is the NIST SP 800-218 evidence map.

EP-13 DOC-05 documents how to add an adapter. It does not add sections. This epic adds the three CRA annexes.

## Stories

| ID | User goal | Source |
| --- | --- | --- |
| [AD-01](stories/done/AD-01-cra-annex-ii.md) | CRA text adapter extracts Annex II | locus list in the story |
| [AD-02](stories/done/AD-02-cra-annex-v.md) | CRA text adapter extracts Annex V | locus list in the story |
| [AD-03](stories/done/AD-03-cra-annex-viii.md) | CRA text adapter extracts Annex VIII | locus list in the story |

Draft stories are not permission to implement. AD-02 and AD-03 do not wait on AD-01.

## Not opened

- CRA annexes III, IV, and VI. Annex I is already ready.
- CRA articles 1–71.
- A new CRA Formex story. Studio `cra-xml` already pins the OJ text and is ready for Annex VII only.
- A NIS2 story. Annexes I and II stay not ready because they contain tables.
- Medtech.
- NIST as an extraction adapter.

## Epic acceptance

- `requirements/extract/adapters/cra/` can prepare Annex II, Annex V, and Annex VIII. Each ready section's loci match the locus list in that annex's story.
- Annex VII stays as it is.
- No hunt YAML, claim prompt, or unaccepted claim package is copied in as a Requirement file.
- `requirements/extract/adapters/nis/` and `medtech/` are unchanged.
- Packs v2 files and published bytes are unchanged.

## Out of scope

- Parsing NIS2 annex tables.
- New Packs v2 fields, a plugin registry, or an adapter-editing screen.
- The EP-01 pilot journeys.
