# SYS-04 — Rename repo hunt to search_hints

## Summary

- **Story:** `docs/agile/epics/done/01-pack-editor/stories/done/SYS-04-search-hints.md`
- **Goal:** The repository search scope in `curbpack.json` is `search_hints`. A file that still has `hunt` is rejected. No new behavior.
- **Scope / exclusions:** Close the card against the code. Do not rename `discovery_hints`. Do not edit Packs v2. Do not change Studio or curbcheck.
- **Baseline:** Branch `DanielFl/next-click-fix` after SEC-02. The key is already `search_hints` in `common/validate.py`, `docs/reference/packs2.md` §2.3, `docs/reference/workspace.md`, and `docs/reference/curbcheck-cli.md`.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | DONE |
| Approved by | Maintainer, 2026-12-12, "ok kör" |
| Current task | SYS-04 complete |
| Last completed task | Task 0 |
| Last verified tests | `validate_curbpack_config` on `created_curbpack()` accepts `search_hints` and rejects `hunt`. `python3 -m unittest tests.test_vl00_contract.NamespaceBaseTest.test_a_valid_config_exposes_namespace_base tests.test_chk07_curbcheck.DefaultsFactoryTest.test_defaults_function_returns_created_file_values tests.test_chk07_curbcheck.OutputChannelsTest.test_invalid_curbpack_json_writes_nothing tests.test_chk07_curbcheck.CliDocsTest.test_curbcheck_cli_md_describes_the_new_contract` — Ran 4 tests, OK |
| Last checkpoint commit | none before this close |
| RED commit | none |
| Locked tests | none |
| Test model | n/a |
| Code model | n/a |
| Planted fault | n/a |
| Requirements | Story criteria HINT-R01 and HINT-R02 in `docs/agile/epics/done/01-pack-editor/stories/done/SYS-04-search-hints.md`. No new `docs/req/` document. |
| Packs v2 | Not applicable. The key `search_hints` is already the contract. This close edits no Pack, Requirement, Claim, signature, or result field. |
| Blockers | None |
| **Exact next action** | No further implementation step remains. SYS-04 is complete. |

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| HINT-R01 | SYS-04 criterion HINT-R01 | `created_curbpack()` has `search_hints` and no `hunt`. Replacing `search_hints` with `hunt` raises `ModelError`: `curbpack.json: field hunt: expected one of [..., 'search_hints']`. Studio Discover reads `config.get("search_hints")` in `studio/claim/discover_model.py`. curbcheck reads the file through `validate_curbpack_config` in `checks/run.py` | evidenced |
| HINT-R02 | SYS-04 criterion HINT-R02 | `docs/reference/packs2.md` §2.3 example and the merge sentence use `search_hints` and say the key `hunt` is not accepted | evidenced |

## Tasks

### Task 0 — close against the code

**Inputs / contracts:** SYS-04 story; `common/validate.py`; `checks/defaults.py`; `docs/reference/packs2.md` §2.3.
**Change files:** the story, this plan, and the EP-01 story row. No product code.
**Acceptance / stop:** The commands in the checkpoint pass. The story moves to `stories/done/`.

- [x] `search_hints` is the key and `hunt` is rejected.
- [x] The contract text uses `search_hints`.
- [x] No new behavior and no new test.

## Work log

- **2026-12-12 / Task 0:** No product code. `created_curbpack()` keys include `search_hints` and not `hunt`. `validate_curbpack_config` on that document returns `search_hints` with `sources`, `exclude_path_globs`, and `prefer_path_globs`. The same document with `search_hints` removed and `hunt` set raises `ModelError`: `curbpack.json: field hunt: expected one of ['claims_dir', 'exclude_requirements', 'format_version', 'namespace_base', 'packs', 'packs_dir', 'reports_dir', 'requirements', 'results_dir', 'search_hints']`. The four named tests — Ran 4 tests, OK. `docs/reference/packs2.md` §2.3 names `search_hints` and says the key `hunt` is not accepted. Words such as re-hunt stay, as the story allows. No further implementation step remains.
