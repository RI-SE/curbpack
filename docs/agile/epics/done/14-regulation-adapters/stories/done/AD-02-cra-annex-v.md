# AD-02 — CRA text adapter extracts Annex V

**Status:** DONE, 2026-12-12. Evidence and completed plan: `impl/AD-02.md`. The red test is `tests/test_ad02_cra_annex_v.py`, locked at `e590e02ea316034345a2dec4843eb3fa3e31fd8b`. The code is `b95013cb1ba3e558366c67a7f0fdf30548704e7a`. Every row below is Already. Nothing is left.

**Epic:** [EP-14 Regulation adapters](../../EPIC.md)

**Starts when:** Scheduled. Does not block EP-01. Does not wait on AD-01.

**As a Pack author**, I want Annex V available on the CRA text adapter, so that the EU declaration of conformity is not only a title in the section list.

The ready CRA extracts are Annex I, Annex II, Annex V, and Annex VII on `requirements/extract/adapters/cra/`, and Annex VII on `requirements/extract/adapters/cra-xml/`. Annex V is listed on `cra-xml` and is not ready there.

The locus list in this story is the oracle. The pinned Formex package is `requirements/extract/data/official_xml/cra/L_202402847EN.007301.fmx.xml`. This story has no accepted Requirement package for this annex.

The oracle has 8 loci, `1`–`8`. The test compares against that list.

### Requirements (Given / When / Then)

#### AD2-R01 — Annex V is ready on the text adapter

**Already.** `requirements/extract/adapters/cra/adapter.json` lists section `V` as `in_scope` and `ready`, with `"fixture": "../../data/annex_v.txt"`, the Annex V text stored the way Annex I, II and VII are (`requirements/extract/data/annex_v.txt`). `section_provisions` cuts it. The other sections keep the flags they had after AD-01: `I`, `II`, `VII` ready; `VIII` in scope and not ready, with no fixture; `III`, `IV`, `VI` out of scope and not ready. `cra-xml` still lists `V` as `in_scope` and not `ready`. The pinned file is `requirements/extract/data/official_xml/cra/L_202402847EN.007301.fmx.xml`. `tests/test_ad02_cra_annex_v.py` `test_ad2_r01_section_v_is_ready_with_a_fixture_under_the_studio_adapter` reads `adapter.json` and asserts this. It asserts that `VIII` is ready exactly when its own `annex_viii.txt` exists, so that the file also passes after AD-03. The flags of every section at the AD-02 commit were read from `adapter.json` and recorded in `impl/AD-02.md`.

**Still.** Nothing.

**Accepted.**

**Given** the Studio `cra` adapter
**When** its `adapter.json` is read
**Then** section `V` is `in_scope` and `ready`
**And** its `fixture` is the Annex V text stored under the Studio adapter
**And** this story leaves every other section's ready flag as it is now.

#### AD2-R02 — Provisions match the oracle

**Already.** The Studio text atomizer on `requirements/extract/data/annex_v.txt`, and `section_provisions` on section `V`, return loci `1`–`8`, in that order. The `law_text` of each locus equals the wording of the pinned Formex package, whitespace aside. Locus `8` is `Additional information:`: the three signature lines that follow it in the XML are not part of the pinned cutter's output, and the fixture does not contain them. A reader who compares the fixture with the Official Journal will see a shorter point 8. `tests/test_ad02_cra_annex_v.py` `test_ad2_r02_atomizer_returns_the_eight_loci`, `test_ad2_r02_law_text_matches_the_pinned_official_text`, and `test_ad2_r02_law_text_carries_the_annex_v_wording` assert this against a locus list written out in the test. The planted fault (the `4.` marker deleted) made them fail on a missing locus `4`.

**Still.** Nothing.

**Accepted.**

**Given** the Annex V fixture stored under the Studio adapter
**When** the Studio text atomizer runs on that fixture
**Then** the loci and `law_text` match the 8 loci named in this story.

**No longer relevant.** A new cutting rule for Annex V. The locus list in this story is the oracle.

### Do not copy

Claim prompts, hunt maps, and an unaccepted claim package. The `cra` adapter directory does not contain those files, and this story added none. `test_ad2_do_not_copy_adapter_directory_is_unchanged_and_no_yaml_comes_in` is a narrow guard that passed before and after.

### Out of scope

- Annexes other than V.
- Formex `cra-xml`.
- Packs v2 field changes.

### Stop if

`atomize` no longer matches the locus list in this story. Record the mismatch. Leave the cutting rules as they are.
