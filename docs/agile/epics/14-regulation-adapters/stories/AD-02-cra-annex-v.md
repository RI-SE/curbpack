# AD-02 — CRA text adapter extracts Annex V

**Status:** Updated 2026-12-11 against the code. The rows marked Already are in the code. The rows marked Still are the rest of this story. This story is not authorization to implement.

**Epic:** [EP-14 Regulation adapters](../EPIC.md)

**Starts when:** Scheduled. Does not block EP-01. Does not wait on AD-01.

**As a Pack author**, I want Annex V available on the CRA text adapter, so that the EU declaration of conformity is not only a title in the section list.

The ready CRA extracts are Annex I and Annex VII on `requirements/extract/adapters/cra/`, and Annex VII on `requirements/extract/adapters/cra-xml/`. Annex V is listed on both adapters and is not ready.

The poc has a text cut and an atomize oracle. It has no accepted Requirement package for this annex. The cut is outside the Studio tree. `atomize` already matches that oracle when it is given the poc cut.

### Source files

- `ctam/poc/components/transform/adapters/cra/fixtures/annexes/V.txt`
- `ctam/poc/components/transform/work/cra/V/01_atomize.yml`

The oracle has 8 loci, `1`–`8`. The test compares against the oracle file.

### Requirements (Given / When / Then)

#### AD2-R01 — Annex V is ready on the text adapter

**Already.** `requirements/extract/adapters/cra/adapter.json` lists section `V` as `in_scope` and not `ready`. It has no `fixture`. `section_provisions` refuses it. `cra-xml` lists `V` the same way. The pinned file is `requirements/extract/data/official_xml/cra/L_202402847EN.007301.fmx.xml`. `section_provisions` refuses it there too. A direct `extract_section_provisions` call on that package returns loci `1`–`8`. That call is not the adapter. The other sections keep the flags in `adapter.json` now.

**Still.**

**Given** the Studio `cra` adapter
**When** its `adapter.json` is read
**Then** section `V` is `in_scope` and `ready`
**And** its `fixture` is the poc annex cut, byte for byte, stored under the Studio adapter
**And** this story leaves every other section's ready flag as it is now.

#### AD2-R02 — Provisions match the oracle

**Already.** `atomize` on the poc Annex V cut returns loci `1`–`8` and the same `law_text` as `01_atomize.yml`. Studio has no test that reads that file. The cut is not a `cra` fixture.

**Still.**

**Given** the Annex V fixture and the poc `01_atomize.yml`
**When** the Studio text atomizer runs on that fixture
**Then** the loci and `law_text` match the oracle.

**No longer relevant.** A new cutting rule for Annex V. `atomize` of the poc cut already matches the oracle.

### Do not copy

Claim prompts, hunt maps, and any `02`/`03`/`04` run. The poc does not have an accepted one for Annex V. The `cra` adapter directory does not contain those files.

### Out of scope

- Annexes other than V.
- Formex `cra-xml`.
- Packs v2 field changes.

### Stop if

`atomize` no longer matches the oracle. Record the mismatch. Leave the cutting rules as they are.
