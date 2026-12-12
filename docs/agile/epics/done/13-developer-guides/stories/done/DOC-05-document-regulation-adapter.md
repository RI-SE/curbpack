# DOC-05 — Document how to add a regulation adapter

**Status:** DONE 2026-12-11. The guide is `docs/development/regulation-adapter.md`. The three leftover sentences are [DOC-06](../../../04-studio-doc-truth/stories/done/DOC-06-published-reader-docs.md) row DOC6-23.

The guide is [Adding a regulation adapter](../../../../../../development/regulation-adapter.md). A new page under `docs/development/` is no longer relevant.

**Epic:** [EP-13 Developer guides](../../EPIC.md)

**Starts when:** Scheduled. Does not block the EP-01 pilot.

**As a developer**, I want one current guide for adding a regulation adapter, so that I can add a document other than the ones already present without reading the loader and guessing.

This story does not add an adapter. The pages under `docs/development/adapters/` name the adapters. `requirements/ARCHITECTURE.md` §4.1 is the shapes and the fields.

### DOC5-R01 — One guide says where an adapter lives and how it is listed

**Already.** The guide names `requirements/extract/adapters/*/adapter.json`. `list_adapters()` lists every `*/adapter.json` under that directory. There is no separate registry. A stub has `status` `stub`. Asking it for provisions is refused. `load_adapter` refuses any `status` other than `partial` or `stub`.

**Still.** Nothing.

### DOC5-R02 — The guide distinguishes the two adapter shapes the loader accepts

**Already.** Text is `requirements/extract/adapters/cra/`. A ready section has a `fixture` file. Formex is `requirements/extract/adapters/cra-xml/` and `requirements/extract/adapters/nis/`, with `source_format` `formex` and `formex_package` pointing at an existing directory. `medtech` and `manual` are stubs, and each `sections` array is empty. A document that fits neither shape needs its own cutting code. That is not a new field in `adapter.json`.

**Still.** Nothing.

### DOC5-R03 — The architecture text matches the loader

**Already.** §4.1 matches `load_adapter`. A ready text section requires `sections[].fixture`. A ready Formex section does not. `source_format` and `formex_package` are the Formex fields. That section names no regulation and no ready section.

**Still.** Nothing. Deleting that sentence from the guide is DOC6-23. §4.1 stays as written. Correcting §4.1 for an empty NIS2 `adapter.yml` stub is no longer relevant. That section does not say that.

### DOC5-R04 — NIST in this repository is not an adapter

**Already.** The guide says `docs/ssdf/` maps NIST SP 800-218 to evidence and is not a regulation adapter. This story adds no directory under `requirements/extract/adapters/`.

**Still.** Nothing.

### DOC5-R05 — The older procedure does not point at another tree

**Already.** The guide points at [Official XML sources](../../../../../../development/xml-sources.md) and says to run the commands in this checkout. The pinned directories in this tree are `requirements/extract/data/official_xml/cra` and `requirements/extract/data/official_xml/nis2`.

**Still.** Nothing. The pointer, the `cd poc2` lines, and the guide sentence that names those lines are DOC6-23.

### EP-13 table

**Already.** [Development](../../../../../../development/README.md) links the guide.

**Already.** The row names `docs/development/regulation-adapter.md`.

**Still.** Nothing.

### Definition of done

- The guide exists, and the leftover sentences are DOC6-23.
- No second guide page was added.
- No adapter directory was added.
- Packs v2 files are unchanged.
- §4.1 does not gain a regulation catalog.

### Out of scope

- A NIST, or any other new, adapter.
- Changing `load_adapter`, the extract stages, or the Pack Editor.
- A plugin framework or an adapter-editing screen.
- DOC-04 and changes to the normative `docs/reference/packs2.md`.

### Stop if

Stop and record the exact conflict if:

- `load_adapter` and a current `adapter.json` disagree about a required field
- describing both the text shape and the Formex shape would require a new `adapter.json` field
- correcting §4.1 would mean choosing extraction behavior the loader does not implement
