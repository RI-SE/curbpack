# AD-01 — CRA text adapter extracts Annex II

**Status:** Updated 2026-12-11 against the code. The rows marked Already are in the code. The rows marked Still are the rest of this story. This story is not authorization to implement.

**Epic:** [EP-14 Regulation adapters](../EPIC.md)

**Starts when:** Scheduled. Does not block EP-01.

**As a Pack author**, I want Annex II available on the CRA text adapter, so that Information and instructions to the user is not only a title in the section list.

The ready CRA extracts are Annex I and Annex VII on `requirements/extract/adapters/cra/`, and Annex VII on `requirements/extract/adapters/cra-xml/`. Annex II is listed on both adapters and is not ready.

The poc cut and the locus oracle stay the source for this story. They are outside the Studio tree. `atomize` already matches that oracle when it is given the poc cut. This story still stores that cut under the `cra` adapter and marks section `II` ready. It leaves the poc claim run where it is. `cra-xml` stays out of this story.

### Source files

- `ctam/poc/components/transform/adapters/cra/fixtures/annexes/II.txt`
- `ctam/poc/components/transform/work/cra/II/01_atomize.yml`

The oracle has 14 loci: `1`–`7`, `8(a)`–`8(f)`, and `9`. The test compares against the oracle file. The count in this paragraph is not a second contract.

### Do not copy

`work/cra/II/02_claims.yml`, `03_search.yml`, `04_assemble.yml`, and `poc/data/step1_extract/results/cra-ii/requirements.yml`. That run was not accepted. Its claim ids are `vii-1` and the like, and the package header still says `annex: VII`. `prompts/02_claims.txt`, `prompts/03_search.txt`, and `maps/*.yml` are hunt YAML, not Packs v2 Requirement files.

### Requirements (Given / When / Then)

#### AD1-R01 — Annex II is ready on the text adapter

**Already.** `requirements/extract/adapters/cra/adapter.json` lists section `II` as `in_scope` and not `ready`. It has no `fixture`. `section_provisions` refuses it. Section `I` is ready, with `requirements/extract/data/annex_i.txt`. Section `VII` is ready, with `requirements/extract/data/annex_vii.txt`. Sections `V` and `VIII` are `in_scope` and not `ready`. Sections `III`, `IV`, and `VI` are out of scope and not `ready`. `cra-xml` lists `II` as `in_scope` and not `ready`. The pinned file is `requirements/extract/data/official_xml/cra/L_202402847EN.007001.fmx.xml`. `section_provisions` refuses it there too. A direct `extract_section_provisions` call on that package returns these 14 locus ids. That call is not the adapter.

**Still.**

**Given** the Studio `cra` adapter
**When** its `adapter.json` is read
**Then** section `II` is `in_scope` and `ready`
**And** its `fixture` is the poc annex cut, byte for byte, stored under the Studio adapter
**And** sections `VII`, `V`, `VIII`, `I`, `III`, `IV`, and `VI` keep the ready and in-scope flags they have now.

#### AD1-R02 — Provisions match the oracle

**Already.** `atomize` on the poc Annex II cut returns those 14 loci and the same `law_text` as `01_atomize.yml`. Studio has no test that reads that file. The cut is not a `cra` fixture.

**Still.**

**Given** the Annex II fixture and the poc `01_atomize.yml`
**When** the Studio text atomizer runs on that fixture
**Then** the loci and `law_text` match the oracle
**And** the test fails if a locus is missing, added, or renamed.

#### AD1-R03 — The unaccepted claim package stays out

**Already.** The `cra` adapter directory holds `adapter.json`, `prompts/interpret.txt`, and `prompts/discovery_hints.txt`. Those files are the Studio adapter. They are not the poc `02`, `03`, or `04` YAML, and they are not `cra-ii/requirements.yml`.

**Still.** Nothing. The file this story adds is the annex cut.

**No longer relevant.** A new cutting rule for Annex II. `atomize` of the poc cut already matches the oracle.

### Out of scope

- Annexes other than II.
- Formex `cra-xml`.
- Packs v2 field changes.
- Publishing a Pack.

### Stop if

`atomize` no longer matches the oracle. Record the mismatch. Leave the cutting rules as they are. Leave the poc claim YAML out.
