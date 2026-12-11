# AD-03 — CRA text adapter extracts Annex VIII

**Status:** Updated 2026-12-11 against the code. The rows marked Already are in the code. The rows marked Still are the rest of this story. This story is not authorization to implement.

**Epic:** [EP-14 Regulation adapters](../EPIC.md)

**Starts when:** Scheduled. Does not block EP-01. Does not wait on AD-01 or AD-02.

**As a Pack author**, I want Annex VIII available on the CRA text adapter, so that the conformity assessment procedures are not only a title in the section list.

The ready CRA extracts are Annex I and Annex VII on `requirements/extract/adapters/cra/`, and Annex VII on `requirements/extract/adapters/cra-xml/`. Annex VIII is listed on both adapters and is not ready.

The poc cut includes Parts I–IV. The oracle prefixes those parts, from `I-1` through `IV-8`, including `IV-3.2(a)`. `atomize` already keeps those prefixes when it is given the poc cut. The cut is outside the Studio tree.

### Source files

- `ctam/poc/components/transform/adapters/cra/fixtures/annexes/VIII.txt`
- `ctam/poc/components/transform/work/cra/VIII/01_atomize.yml`

The oracle has 66 loci. The test compares against the oracle file.

### Requirements (Given / When / Then)

#### AD3-R01 — Annex VIII is ready on the text adapter

**Already.** `requirements/extract/adapters/cra/adapter.json` lists section `VIII` as `in_scope` and not `ready`. It has no `fixture`. `section_provisions` refuses it. `cra-xml` lists `VIII` the same way. The pinned file is `requirements/extract/data/official_xml/cra/L_202402847EN.007601.fmx.xml`. `section_provisions` refuses it there too. A direct `extract_section_provisions` call on that package returns no provisions. The other sections keep the flags in `adapter.json` now.

**Still.**

**Given** the Studio `cra` adapter
**When** its `adapter.json` is read
**Then** section `VIII` is `in_scope` and `ready`
**And** its `fixture` is the poc annex cut, byte for byte, stored under the Studio adapter
**And** this story leaves every other section's ready flag as it is now.

#### AD3-R02 — Provisions match the oracle, including part prefixes

**Already.** `atomize` on the poc Annex VIII cut returns the 66 loci and the same `law_text` as `01_atomize.yml`. A point inside a Part keeps that Part prefix. Studio has no test that reads that file. The cut is not a `cra` fixture.

**Still.**

**Given** the Annex VIII fixture and the poc `01_atomize.yml`
**When** the Studio text atomizer runs on that fixture
**Then** the loci and `law_text` match the oracle
**And** a point inside a Part keeps that Part prefix.

**No longer relevant.** A new cutting rule for Annex VIII. `atomize` of the poc cut already returns the 66 prefixed loci and the same `law_text`.

### Do not copy

Claim prompts, hunt maps, and any `02`/`03`/`04` run. The poc atomize file is the oracle. There is no accepted Requirement package for this annex. The `cra` adapter directory does not contain those files.

### Out of scope

- Annexes other than VIII.
- Formex `cra-xml`.
- Packs v2 field changes.

### Stop if

`atomize` no longer matches a locus in the oracle. Record the locus. Keep the Part prefix.
