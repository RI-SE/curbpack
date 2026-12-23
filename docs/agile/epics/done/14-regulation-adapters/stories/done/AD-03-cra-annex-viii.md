# AD-03 — CRA text adapter extracts Annex VIII

**Status:** DONE, 2026-12-12. Evidence and completed plan: `impl/AD-03.md`. The red test is `tests/test_ad03_cra_annex_viii.py`, locked at `72642b5c52f12656fe5770f5e0c39f85e35c05ae`. The code is `01da73991080d00b6d53401b7a209c6e963f4944`. Every row below is Already. Nothing is left. The 66 loci are named below. They are not a standing test.

**Epic:** [EP-14 Regulation adapters](../../EPIC.md)

**Starts when:** Scheduled. Does not block EP-01. Does not wait on AD-01 or AD-02.

**As a Pack author**, I want Annex VIII available on the CRA text adapter, so that the conformity assessment procedures are not only a title in the section list.

The ready CRA extracts are Annex I, Annex II, Annex V, Annex VII, and Annex VIII on `requirements/extract/adapters/cra/`, and Annex VII on `requirements/extract/adapters/cra-xml/`. Annex VIII is listed on `cra-xml` and is not ready there.

The list below is the cut the current text atomizer produces from the pinned file. It prefixes Parts I–IV, from `I-1` through `IV-8`, including `IV-3.2(a)`. The pinned Formex package is `requirements/extract/data/official_xml/cra/L_202402847EN.007601.fmx.xml`. A direct extract on that package returns no provisions.

The cut has 66 loci, in this order. The count in this paragraph is not a second contract. This list is not a standing test. Atomization and extraction will be refined, so a test that fails when a locus or a `law_text` changes would freeze that work. A person checks the cut in adapter-studio. An AI review that the atoms look right against the pinned file is the evidence for this story.

- Part I: `I-1`, `I-2`, `I-3`, `I-4`, `I-4.1`, `I-4.2`, `I-5`
- Part II: `II-1`, `II-2`, `II-3`, `II-3.1`, `II-3.2`, `II-3.3`, `II-3.4`, `II-4`, `II-4.1`, `II-4.2`, `II-4.3`, `II-4.4`, `II-4.5`, `II-5`, `II-6`, `II-7`, `II-8`, `II-9`, `II-10`, `II-11`
- Part III: `III-1`, `III-2`, `III-3`, `III-3.1`, `III-3.2`, `III-4`
- Part IV: `IV-1`, `IV-2`, `IV-3`, `IV-3.1(a)`, `IV-3.1(b)`, `IV-3.1(c)`, `IV-3.1(d)`, `IV-3.2(a)`, `IV-3.2(b)`, `IV-3.2(c)`, `IV-3.2(d)`, `IV-3.2(e)`, `IV-3.2(f)`, `IV-3.2(g)`, `IV-3.2(h)`, `IV-3.3`, `IV-3.4`, `IV-3.5`, `IV-4`, `IV-4.1`, `IV-4.2(a)`, `IV-4.2(b)`, `IV-4.2(c)`, `IV-4.3`, `IV-5`, `IV-5.1`, `IV-5.2`, `IV-6(a)`, `IV-6(b)`, `IV-6(c)`, `IV-6(d)`, `IV-7`, `IV-8`

A numbered point that introduces further numbered points keeps its own locus. That is `I-4`, `II-3`, `II-4`, `III-3`, `IV-3`, `IV-4`, and `IV-5`. A numbered point that introduces only lettered clauses does not keep its own locus. The letters do, and each letter's wording keeps that point's lead-in. That is `IV-3.1(a)` through `IV-3.1(d)`, `IV-3.2(a)` through `IV-3.2(h)`, `IV-4.2(a)` through `IV-4.2(c)`, and `IV-6(a)` through `IV-6(d)`.

The `law_text` of each locus is the wording of that point in the pinned Formex package, whitespace aside. The AI review looks at the cut with that in mind. This story does not assert it in a test. The Formex provision cutter returns no provisions for this file, and this story does not add a cutting rule and does not change `cra-xml`.

The point number is not copied into `law_text`. A point with no further points is its `TXT` and every following paragraph. A point that introduces numbered points contributes only the text before the first of those points, and each numbered point without letters is its own wording. A lettered clause is that point's lead-in, then the letter in parentheses, then the clause. The lead-in is all of that point's text before its first letter: the `TXT` and any paragraph before the letter list. No paragraph in this file follows a letter list.

The last paragraph of the file, `A statement has been made with regard to this act`, is not a locus and is not part of `IV-8`.

### Requirements (Given / When / Then)

#### AD3-R01 — Annex VIII is ready on the text adapter

**Already.** `requirements/extract/adapters/cra/adapter.json` lists section `VIII` as `in_scope` and `ready`, with `"fixture": "../../data/annex_viii.txt"`. The file is `requirements/extract/data/annex_viii.txt`. `I`, `II`, `V`, and `VII` stay ready with their fixtures. `III`, `IV`, and `VI` stay out of scope and not ready. `cra-xml` lists `VIII` as `in_scope` and not `ready`, with no fixture. The pinned file is `requirements/extract/data/official_xml/cra/L_202402847EN.007601.fmx.xml`. A direct `extract_section_provisions` call on that package returns no provisions. `tests/test_ad03_cra_annex_viii.py` `test_ad3_r01_section_viii_is_ready_with_a_fixture_under_the_studio_adapter` reads `adapter.json` and asserts this.

**Still.** Nothing.

**Given** the Studio `cra` adapter
**When** its `adapter.json` is read
**Then** section `VIII` is `in_scope` and `ready`
**And** its `fixture` is the Annex VIII text stored under the Studio adapter
**And** this story leaves every other section's ready flag as it is now.

#### AD3-R02 — A person can read the cut in adapter-studio

**Already.** The fixture is in place. The AI review recorded in `impl/AD-03.md` compared the 66 atoms with the pinned file: the loci match the list above, the wording matches, and the final statement is not an atom. The maintainer decided that review is the evidence. No test asserts a locus or a `law_text`.

**Still.** Nothing.

**Given** the Annex VIII fixture stored under the Studio adapter
**When** a person runs adapter-studio on the `cra` text adapter and opens section `VIII`
**Then** an AI review records that the atoms look right against the pinned Formex file
**And** this story adds no test that fails when a later change to the cutter moves a locus or a `law_text`.

**No longer relevant.** A new cutting rule for Annex VIII. A standing test of the locus list.

### Do not copy

Claim prompts, hunt maps, and an unaccepted claim package. There is no accepted Requirement package for this annex. The `cra` adapter directory does not contain those files, and this story added none. A standing test of loci or `law_text`. `test_ad3_do_not_copy_adapter_directory_is_unchanged_and_no_yaml_comes_in` is a narrow guard that passed before and after.

### Out of scope

- Annexes other than VIII.
- Formex `cra-xml`.
- Packs v2 field changes.

### Stop if

The AI review says the cut does not look right. Record what looks wrong. This story does not change the cutter to force the list above. A later refinement of the cutter is a later story.
