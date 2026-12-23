# EP-25 — Config cleanup II

**Status:** FINISHED 2026-12-23. CLN-01, CLN-02, CLN-03, and CLN-04 are DONE. The records are `impl/CLN-01.md`, `impl/CLN-02.md`, `impl/CLN-03.md`, and `impl/CLN-04.md`. This directory is `epics/done/25-config-cleanup-ii/`. Accepted 2026-12-19.

This epic comes after [EP-20](../20-release-check/EPIC.md). It comes before [EP-19](../../19-pack-location/EPIC.md). The first stable release keeps `registered_sources.json`. The update check in EP-20 is what lets a later release reach an installed Studio. EP-23 is locked. EP-22 is not required before that first release.

The stories are the ones that were CLN-01–CLN-04 in [EP-21](../../21-config-file-cleanup/EPIC.md). EP-21 still records the file homes. CLN-05–CLN-09 stay there and still wait for EP-22.

## What was decided

1. **A pack's sections do not come from `registered_sources.json`.** That file lives in the Studio workspace. A row there whose `document_id` matches a pack id is not a section of the pack. The pack named `cra` that contains only `pack.json` must not show section VII because the workspace file has a row from 2026-11-04 with `document_id` `cra`.
2. **A new pack has no section.** The sections page says there are none until the person adds one. Extract is offered for a section that was added, not before.
3. **The control is Create Pack.** "Add Pack Source" is dropped for that control. One term. Saving creates an empty pack in the product repository: `pack.json` under `packs_dir`, and the id in that repository's `curbpack.json`. Sections are added afterwards.
4. **`registered_sources.json` goes away last.** After the pack page no longer reads it, the file is not created, not read, and not written. The seeded rows CRA Annex VII and NIS2 Article 21 go with it.
5. **`sections` is a field on Pack.** Decided 2026-12-22 by the maintainer. The list lives on `pack.json`. It is not a separate `sections.json`. A new pack stores an empty `sections` list. Pack load fills `sections`. After that load, callers read Pack `sections`. Add Section changes Pack `sections` and sets Pack `dirty`. Pack save writes `sections`. Pack format version 2 is the contract that includes `sections`. [Packs v2](../../../../reference/packs2.md) §2.1 records the field.
6. **An older Pack gets `sections` in Pack's convert to version 2.** Decided 2026-12-22 by the maintainer. That convert uses the derivation the sections page already has: Requirement `references[].locator` names the section, and `VII.3` belongs to `VII`. The convert fills `sections` in memory. It writes nothing. After load, `dirty` is false, and the sections page reads Pack `sections`. `registered_sources.json` is not an input to the convert. This is a move of the current derivation into Pack. It is not a new derivation.

A section the person adds belongs to that pack in the product repository. The pack path, the version directory, and the stored adapter are discussed with EP-19. This epic does not decide those.

Edit Pack Source keeps its name. Manual Content and a house pack are unchanged.

Each story updates the living pages that still describe the old behavior. Finished stories and `impl/` stay as the record of what was true then. They are not rewritten. CLN-01–CLN-04 name `docs/user-guides/developers.md`, `docs/user-guides/pack-developers.md`, `docs/req/pack-editor.md`, and `docs/agile/epics/02-modularize-studio/MIGRATION_COVERAGE.md`.

## Stories

| ID | User goal | Depends on |
| --- | --- | --- |
| [CLN-01](stories/done/CLN-01-pack-ignores-registered-sources.md) | A pack does not show a section that exists only in `registered_sources.json`. DONE. | EP-20 |
| [CLN-02](stories/done/CLN-02-empty-pack-has-no-section.md) | An empty pack has no section until the person adds one. Extract follows that section. DONE. | CLN-01 |
| [CLN-03](stories/done/CLN-03-create-pack.md) | The control says Create Pack and writes an empty pack in the project. DONE. | CLN-02 |
| [CLN-04](stories/done/CLN-04-delete-registered-sources.md) | Studio no longer creates, reads, or writes `registered_sources.json`. DONE. | CLN-03 |

## Canvas archive, 2026-12-19

The working table was the canvas Pack, section, and adapter. These sentences are the archive. A proposal is not a decision. Packs v2 is not changed here.

What the pack stores today:

- `pack.json` is metadata. It has no adapter id and no section list. An unknown key is rejected.
- A Requirement file sits beside `pack.json`. The sections page derives the section from `references[].locator`. `VII.3` belongs to `VII`.
- Create Pack receives the adapter and does not save it. The sections page guesses the adapter from `source.url`. When two adapters share a URL, the formex adapter wins.
- A section added before any Requirement exists is written to `registered_sources.json`.

Said in the discussion, not yet written into Packs v2:

- Section information is metadata. The intended walk is pack, then section, then requirements.
- Create Pack can leave `sections.json` missing or empty. Add Section writes a row in that pack directory.
- The adapter id is saved. It is not guessed from the URL.
- Requirement identity stays namespace, pack id, and requirement id. The file stays `<id>.json`.

On 2026-12-22 the maintainer decided that `sections` is a field on Pack. The canvas sentence about `sections.json` is not that decision. The same day the maintainer decided that Pack's convert to version 2 fills `sections` with the current locator derivation. After that load, Pack has `sections`, and Add Section sets Pack `dirty`.

Still open:

- Whether the adapter id sits on each section row, so two sections can later use different adapters.
- Adapter version. `adapter.json` has no version field today.
- Two adapters against the same source. That can wait.
- Dropping the `<version>` directory. EP-19 as proposed keeps `packs_dir/<pack-id>/<version>/` for a pack with no location.

## Out of scope

The first stable release, which keeps the current pack page and `registered_sources.json`. EP-20. Where a Pack is read. Renaming Edit Pack Source. Changing which adapters the Create Pack list offers. Building `CurbpackStudioConfig`.
