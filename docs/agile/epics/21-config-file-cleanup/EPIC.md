# EP-21 — Clean up stray configuration files

**Status:** Accepted 2026-12-18. This page is not authorization to implement. A file that is still undecided stays out.

This epic records what belongs in the studio configuration, what belongs in `curbpack.json`, and what goes away. On 2026-12-19 the `registered_sources.json` stories moved to [EP-25](../done/25-config-cleanup-ii/EPIC.md), after EP-23, EP-22, and EP-20, and before EP-19. The first stable release keeps that workspace file. CLN-05–CLN-09 name the other homes. Their writes wait for [EP-22](../done/22-config-classes/EPIC.md), because those values are read and saved through the configuration class.

## What was decided

The `registered_sources.json` decisions and stories are [EP-25](../done/25-config-cleanup-ii/EPIC.md). This epic does not add a Packs v2 field.

The classes that own the two studio files and `curbpack.json` are [EP-22](../done/22-config-classes/EPIC.md). CLN-05–CLN-07 name where three workspace files move. They do not build those classes.

## Decided on 2026-12-18

These stay their own files. This epic does not read them, write them, or give them a new home. Each one is a saved document. [EP-23](../done/23-versioned-load/EPIC.md) is the load for every saved document, including these.

- `workspace/keys/keys.json`
- `packs/<id>/<version>/pack.json`
- `<requirement-id>.json` in that pack directory
- `<claim-id>.json` in `claims_dir`
- `run-result_<tid>.json` and `<run>.files.json`
- `review_items.json`, `review-report_<tid>.json`, `review-report_<tid>.items.json`, `remedy-report_<tid>.json`
- `discover-feedback/…`, `jobs/<job-id>.json`, `jobs/try-discovery-…`
- `sourcechart.json` and `llm.json` in the extract work directory

These already are their home. EP-22 owns the classes. This epic adds no story for them.

- `~/.curbpack/curbpack-studio.json`
- `<product>/curbpack-studio.json`
- `<product>/curbpack.json`

These three move. The user file is one file per person, so the open repository and the repository list follow the person rather than `~/curbpack-studio/workspace`. The remembered adapter follows the product file.

| File today | What it holds | Home |
| --- | --- | --- |
| `workspace/open-repo.json` | `id`, the open repository | User `curbpack-studio.json` |
| `workspace/product_repos.json` | `repos`: `id`, `name`, `path`, `last_status` | User `curbpack-studio.json` |
| `workspace/source_adapter.json` | `adapter_id` | Product `curbpack-studio.json` |
| `workspace/selection.json` | `kind`, `pack_id`, and a timestamp or a version | Remove, with the code that reads and writes it |
| `check_configs/<id>.json` | `format_version`, `id`, `command`, `args_schema`, `remediation_hint` | `~/.curbpack/check_configs/<id>.json`. Not the product repository, and not a field of either studio file |

Each story updates the living pages that still describe the old behavior. Finished stories and `impl/` stay as the record of what was true then. They are not rewritten. CLN-05–CLN-07 name `docs/reference/workspace.md`, `docs/reference/configuration.md`, and `docs/agile/epics/02-modularize-studio/MIGRATION_COVERAGE.md`. CLN-08 names that migration page. CLN-09 names `docs/reference/workspace.md`, `docs/reference/configuration.md`, `docs/reference/curbcheck-cli.md`, and `docs/user-guides/extra-checks.md`.

## Stories

| ID | User goal | Depends on |
| --- | --- | --- |
| [CLN-05](stories/CLN-05-open-repo-in-user-file.md) | The open repository id lives in the user studio file. | EP-22 |
| [CLN-06](stories/CLN-06-repo-list-in-user-file.md) | The repository list lives in the user studio file. | CLN-05 |
| [CLN-07](stories/CLN-07-adapter-in-project-file.md) | The remembered adapter id lives in the product studio file. | CLN-06 |
| [CLN-08](stories/CLN-08-delete-selection.md) | `selection.json` is not created, read, or written. A product pack comes from `curbpack.json`. | CLN-07 |
| [CLN-09](stories/CLN-09-check-description-with-program.md) | A Check description is installed with its program. A Claim still opens when that description is absent. | CLN-08 |

## Out of scope

A file whose home is not decided: `provisions.json` and `coverage.json`. Both were ticked, and the choice is still open. They are not a class until that choice is made. The dated working-copy directories already in the workspace. A new Packs v2 field. `registered_sources.json`, Create Pack, and the empty sections page: those are EP-25. Git history of a pack the person does not want: that is `git reset`, not a second file outside the repository. Building `CurbpackStudioConfig`.
