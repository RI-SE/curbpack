# AD-02 — CRA text adapter extracts Annex V

**Status:** Updated 2026-12-11 against the code. The rows marked Already are in the code. The rows marked Still are the rest of this story. This story is not authorization to implement.

**Epic:** [EP-14 Regulation adapters](../EPIC.md)

**Starts when:** Scheduled. Does not block EP-01. Does not wait on AD-01.

**As a Pack author**, I want Annex V available on the CRA text adapter, so that the EU declaration of conformity is not only a title in the section list.

The ready CRA extracts are Annex I and Annex VII on `requirements/extract/adapters/cra/`, and Annex VII on `requirements/extract/adapters/cra-xml/`. Annex V is listed on both adapters and is not ready.

The locus list in this story is the oracle. The pinned Formex package is `requirements/extract/data/official_xml/cra/L_202402847EN.007301.fmx.xml`. This story has no accepted Requirement package for this annex.

The oracle has 8 loci, `1`–`8`. The test compares against that list.

### Requirements (Given / When / Then)

#### AD2-R01 — Annex V is ready on the text adapter

**Already.** `requirements/extract/adapters/cra/adapter.json` lists section `V` as `in_scope` and not `ready`. It has no `fixture`. `section_provisions` refuses it. `cra-xml` lists `V` the same way. The pinned file is `requirements/extract/data/official_xml/cra/L_202402847EN.007301.fmx.xml`. `section_provisions` refuses it there too. A direct `extract_section_provisions` call on that package returns loci `1`–`8`. That call is not the adapter. The other sections keep the flags in `adapter.json` now.

**Still.**

**Given** the Studio `cra` adapter
**When** its `adapter.json` is read
**Then** section `V` is `in_scope` and `ready`
**And** its `fixture` is the Annex V text stored under the Studio adapter
**And** this story leaves every other section's ready flag as it is now.

#### AD2-R02 — Provisions match the oracle

**Already.** A direct extract on the pinned Formex package returns loci `1`–`8`. Studio has no Annex V fixture yet, and no test reads one.

**Still.**

**Given** the Annex V fixture stored under the Studio adapter
**When** the Studio text atomizer runs on that fixture
**Then** the loci and `law_text` match the 8 loci named in this story.

**No longer relevant.** A new cutting rule for Annex V. The locus list in this story is the oracle.

### Do not copy

Claim prompts, hunt maps, and an unaccepted claim package. The `cra` adapter directory does not contain those files.

### Out of scope

- Annexes other than V.
- Formex `cra-xml`.
- Packs v2 field changes.

### Stop if

`atomize` no longer matches the locus list in this story. Record the mismatch. Leave the cutting rules as they are.
