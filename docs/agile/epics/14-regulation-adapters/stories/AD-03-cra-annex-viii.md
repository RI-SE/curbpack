# AD-03 — CRA text adapter extracts Annex VIII

**Status:** Updated 2026-12-11 against the code. The rows marked Already are in the code. The rows marked Still are the rest of this story. This story is not authorization to implement.

**Epic:** [EP-14 Regulation adapters](../EPIC.md)

**Starts when:** Scheduled. Does not block EP-01. Does not wait on AD-01 or AD-02.

**As a Pack author**, I want Annex VIII available on the CRA text adapter, so that the conformity assessment procedures are not only a title in the section list.

The ready CRA extracts are Annex I and Annex VII on `requirements/extract/adapters/cra/`, and Annex VII on `requirements/extract/adapters/cra-xml/`. Annex VIII is listed on both adapters and is not ready.

The locus list in this story is the oracle. It prefixes Parts I–IV, from `I-1` through `IV-8`, including `IV-3.2(a)`. The pinned Formex package is `requirements/extract/data/official_xml/cra/L_202402847EN.007601.fmx.xml`. A direct extract on that package returns no provisions.

The oracle has 66 loci. The test compares against that list.

### Requirements (Given / When / Then)

#### AD3-R01 — Annex VIII is ready on the text adapter

**Already.** `requirements/extract/adapters/cra/adapter.json` lists section `VIII` as `in_scope` and not `ready`. It has no `fixture`. `section_provisions` refuses it. `cra-xml` lists `VIII` the same way. The pinned file is `requirements/extract/data/official_xml/cra/L_202402847EN.007601.fmx.xml`. `section_provisions` refuses it there too. A direct `extract_section_provisions` call on that package returns no provisions. The other sections keep the flags in `adapter.json` now.

**Still.**

**Given** the Studio `cra` adapter
**When** its `adapter.json` is read
**Then** section `VIII` is `in_scope` and `ready`
**And** its `fixture` is the Annex VIII text stored under the Studio adapter
**And** this story leaves every other section's ready flag as it is now.

#### AD3-R02 — Provisions match the oracle, including part prefixes

**Already.** The oracle names 66 loci, and a point inside a Part keeps that Part prefix. Studio has no Annex VIII fixture yet, and no test reads one. A direct extract on the pinned Formex package returns no provisions.

**Still.**

**Given** the Annex VIII fixture stored under the Studio adapter
**When** the Studio text atomizer runs on that fixture
**Then** the loci and `law_text` match the 66 loci named in this story
**And** a point inside a Part keeps that Part prefix.

**No longer relevant.** A new cutting rule for Annex VIII. The locus list in this story is the oracle.

### Do not copy

Claim prompts, hunt maps, and an unaccepted claim package. The locus list in this story is the oracle. There is no accepted Requirement package for this annex. The `cra` adapter directory does not contain those files.

### Out of scope

- Annexes other than VIII.
- Formex `cra-xml`.
- Packs v2 field changes.

### Stop if

`atomize` no longer matches a locus in the list in this story. Record the locus. Keep the Part prefix.
