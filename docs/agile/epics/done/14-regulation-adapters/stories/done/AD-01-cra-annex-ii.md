# AD-01 — CRA text adapter extracts Annex II

**Status:** DONE, 2026-12-12. Evidence and completed plan: `impl/AD-01.md`. The red test is `tests/test_ad01_cra_annex_ii.py`, locked at `f1e9a125d2c4c8bd155f76ec0e66a6cc6272845d`. The code is `338b4cee3883f4586ebe1f8884faeadd0800b6b0`. Every row below is Already. Nothing is left.

**Epic:** [EP-14 Regulation adapters](../../EPIC.md)

**Starts when:** Scheduled. Does not block EP-01.

**As a Pack author**, I want Annex II available on the CRA text adapter, so that Information and instructions to the user is not only a title in the section list.

The ready CRA extracts are Annex I, Annex II, and Annex VII on `requirements/extract/adapters/cra/`, and Annex VII on `requirements/extract/adapters/cra-xml/`. Annex II is listed on `cra-xml` and is not ready there.

The locus list in this story is the oracle. The pinned Formex package is `requirements/extract/data/official_xml/cra/L_202402847EN.007001.fmx.xml`. This story stores the annex text under the `cra` adapter and marks section `II` ready. `cra-xml` stays out of this story.

The oracle has 14 loci: `1`–`7`, `8(a)`–`8(f)`, and `9`. The test compares against that list. The count in this paragraph is not a second contract.

### Do not copy

Hunt YAML and an unaccepted claim package. Those are not Packs v2 Requirement files.

### Requirements (Given / When / Then)

#### AD1-R01 — Annex II is ready on the text adapter

**Already.** `requirements/extract/adapters/cra/adapter.json` lists section `II` as `in_scope` and `ready`, with `"fixture": "../../data/annex_ii.txt"`, the Annex II text stored the way Annex I and Annex VII are (`requirements/extract/data/annex_ii.txt`). `section_provisions` cuts it. Sections `I` and `VII` are ready, with `annex_i.txt` and `annex_vii.txt`. Sections `V` and `VIII` stay `in_scope` and not `ready`, with no fixture. Sections `III`, `IV`, and `VI` are out of scope and not `ready`. `cra-xml` still lists `II` as `in_scope` and not `ready`. The pinned file is `requirements/extract/data/official_xml/cra/L_202402847EN.007001.fmx.xml`. `tests/test_ad01_cra_annex_ii.py` `test_ad1_r01_section_ii_is_ready_with_a_fixture_under_the_studio_adapter` reads `adapter.json` and asserts this. It asserts that `V` and `VIII` are ready exactly when their own `annex_v.txt` and `annex_viii.txt` exist, so that the file also passes after AD-02 and AD-03. The flags of `V` and `VIII` at the AD-01 commit were read from `adapter.json` and recorded in `impl/AD-01.md`.

**Still.** Nothing.

**Accepted.**

**Given** the Studio `cra` adapter
**When** its `adapter.json` is read
**Then** section `II` is `in_scope` and `ready`
**And** its `fixture` is the Annex II text stored under the Studio adapter
**And** sections `VII`, `V`, `VIII`, `I`, `III`, `IV`, and `VI` keep the ready and in-scope flags they have now.

#### AD1-R02 — Provisions match the oracle

**Already.** The Studio text atomizer on `requirements/extract/data/annex_ii.txt`, and `section_provisions` on section `II`, return the 14 loci `1`–`7`, `8(a)`–`8(f)`, and `9`, in that order. The `law_text` of each locus is the wording of the pinned Formex package, whitespace aside. `tests/test_ad01_cra_annex_ii.py` `test_ad1_r02_atomizer_returns_the_fourteen_loci`, `test_ad1_r02_law_text_matches_the_pinned_official_text`, and `test_ad1_r02_law_text_carries_the_annex_ii_wording` assert this against a locus list written out in the test. The planted fault (the `(c)` marker under point 8 deleted) made them fail on a missing `8(c)`.

**Still.** Nothing.

**Accepted.**

**Given** the Annex II fixture stored under the Studio adapter
**When** the Studio text atomizer runs on that fixture
**Then** the loci and `law_text` match the 14 loci named in this story
**And** the test fails if a locus is missing, added, or renamed.

#### AD1-R03 — The unaccepted claim package stays out

**Already.** The `cra` adapter directory holds `adapter.json`, `prompts/interpret.txt`, and `prompts/discovery_hints.txt`. Those files are the Studio adapter.

**Already.** The `cra` adapter directory still holds `adapter.json`, `prompts/interpret.txt`, and `prompts/discovery_hints.txt`. The one file this story added is the annex text, `requirements/extract/data/annex_ii.txt`. `test_ad1_r03_adapter_directory_is_unchanged_and_no_hunt_yaml_comes_in` is a narrow guard. It passed before and after, so it has no red run.

**Still.** Nothing.

**No longer relevant.** A new cutting rule for Annex II. The locus list in this story is the oracle.

### Out of scope

- Annexes other than II.
- Formex `cra-xml`.
- Packs v2 field changes.
- Publishing a Pack.

### Stop if

`atomize` no longer matches the locus list in this story. Record the mismatch. Leave the cutting rules as they are. Leave hunt YAML and unaccepted claim packages out.
