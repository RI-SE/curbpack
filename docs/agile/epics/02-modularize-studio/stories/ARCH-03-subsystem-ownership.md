# ARCH-03 — Extract, move and separate one component at a time

**Status:** Specified. Updated 2026-12-11 against `studio/` and the old packages. The rows marked Already are in the code. The rows marked Still are the rest of this story. This story is not authorization to implement the remaining work.

**Epic:** [EP-02](../EPIC.md)

**As a developer**, I want each existing page and operation moved into its functional owner in small verified changes, so that the result has correct ownership without losing the working pilot.

[MIGRATION_COVERAGE.md](../MIGRATION_COVERAGE.md) records the extracts and moves through MIG-122 and marks stage 3 closed. This update read those modules. It did not re-run the suite. A moved file is not the whole epic.

### ARCH3-R01 — Python pages live with their owners

**Already.** The Pack, Claim, Discover, Check, and Review pages are Python under `studio/pack`, `studio/claim`, `studio/check`, and `studio/review`. They still return HTML. The old server still dispatches the URLs. Shared chrome stays in `app/pages.py`. Home, Studio settings, Scaffold, and prepare stay in `app/`. The Scaffold stub stays `app/scaffold_page.py`, `app/scaffold_write.py`, and `scaffold/stub.py`. Legacy Publish stays `app/publication_model.py` and `requirements/ui/publication_page.py`.

**Still.** Nothing for another extract of those pages. They are already out of `app/pages.py`.

### ARCH3-R02 — Backend operations live in `impl/`

**Already.** Pack catalog, editing, working copies, compare, consolidate, extract jobs, and the extract package are defined in `studio/pack/impl/`. `requirements/` re-exports those objects. Adapter JSON, prompts, guidance, and official XML stay in `requirements/extract/`. Claim binding is `studio/claim/impl/bind.py`. Discovery search, jobs, feedback, repos, assess, try-run, and present are in `studio/claim/impl/`. `claims/bind.py` and `discovery/` re-export them. Report assembly and the PDF renderer are in `studio/compile/impl/`. `compile/pdf.py` re-exports `compile_pdf`. Decision and signature are in `studio/review/impl/`. `review.compile` re-exports both sides. The Review GET model is `studio/review/model.py`.

**Still.**

**Given** the Discover claim routes
**When** their Check-picker rules and Claim writes are separated
**Then** those rules are callable without `claims/ui/http.py`
**And** the HTTP module stays until a router replaces it.

`discovery/door.py`, `discovery/studio.py`, `discovery/browse.py`, and `discovery/browse_ui.py` are still those files. Decided 2026-12-11: the browse files stay until the shell module exists, and then move with it. They do not move under `studio/claim/`. This story does not create that module.

### ARCH3-R03 — One Check engine, called through the public API

**Already.** `curbcheck/api.py` re-exports `run_and_write`, `process_exit_code`, `new_run_result_path`, `packs_dir`, `claims_dir`, `results_dir`, `reports_dir`, `selected_requirement_ids`, and `_pack_version_dir` from `checks.run`. Studio Check uses those public names for the run, the result path, the exit code, and the Pack list. The function bodies stay in `checks.run`. There is no second Check engine.

**Still.**

**Given** Studio Review rechecks one Claim
**When** `recheck_item` runs that Claim
**Then** the call goes through `curbcheck/api.py`
**And** that module exports `run_claim`
**And** the engine is still the one in `checks.run`.

**Given** the Check command in a source checkout
**When** the thin CLI is the supported command
**Then** that command is `curbcheck/cli.py`
**And** it calls the public API.

`checks/__main__.py` is still the command. There is no `curbcheck/cli.py`. Decided 2026-12-11: this epic moves the rest of `checks/` into `curbcheck/`, one module at a time, after the recheck and CLI slices above. `checks/` re-exports until the last caller is updated. EP-16 does not take this move.

### No longer relevant

None. This epic keeps the Scaffold stub and does not rebuild legacy Publish.
