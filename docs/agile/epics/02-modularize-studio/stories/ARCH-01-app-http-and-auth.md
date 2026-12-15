# ARCH-01 — Thin FastAPI shell and component-owned REST routers

**Status:** Parked 2026-12-15 until after Christmas. Work-in-progress for the first FastAPI shell lives only on branch `DanielFl/arch01-fastapi` (plan: `plan/ARCH-01.md`). **`main` has no FastAPI app** — `app/server.py` still owns HTTP. Pre-FastAPI work: `plan/pre-fastapi-sprints.md`. This story is not authorization to merge FastAPI onto `main` before that resume.

Updated 2026-12-11 against `app/server.py` and `studio/` (and park note 2026-12-15). The rows marked Already describe **`main`**. The rows marked Still are the rest of this story.

**Epic:** [EP-02](../EPIC.md)

**As a developer**, I want the existing HTTP behavior preserved while handlers are separated, and then migrated one route at a time to component-owned FastAPI routers, so that framework replacement does not hide functional regressions.

The server is `http.server.ThreadingHTTPServer` in `app/server.py`. `python -m app` starts that server. There is no `studio/app.py` and no `studio/<component>/router.py`.

### ARCH1-R01 — The old server still dispatches

**Already.** Page and POST functions live under `studio/pack`, `studio/claim`, `studio/check`, and `studio/review`. Home, Studio settings, Scaffold, project selection, prepare, and the legacy Publish model stay in `app/`. `Handler._get` and `Handler._post` still choose the URL and call those functions. Shared chrome stays in `app/pages.py`: `page`, `_flash`, `_reading`, `progress_dialog`, `repo_config_panel`, and `_current_project_label`.

**Still.** Nothing for the extraction. The old server stays until a replacement route is verified.

### ARCH1-R02 — The FastAPI shell

**Already (on `main`).** No FastAPI application. `studio/*/impl/` does not import FastAPI.

**Parked (branch `DanielFl/arch01-fastapi` only).** Task 1 drafted a thin `studio/app.py` and one additive Pack route; not merged. Resume after Christmas.

**Still (after resume).**

**Given** a backend operation whose page already lives under its owner
**When** its route is added
**Then** `studio/app.py` only starts the app, configures shared concerns, and registers that component's `router.py`
**And** the route passes explicit typed arguments into the backend
**And** one route is added at a time
**And** `impl/` still does not import FastAPI.

Project selection and Studio settings belong to a small shell module that `studio/app.py` registers. Decided 2026-12-11. This story does not create that module, and it does not move `open-repo.json` or `product_repos.json`.

### ARCH1-R03 — Check, jobs, and direct calls

**Already.** Studio Check calls `curbcheck.api` for `run_and_write`, `process_exit_code`, `new_run_result_path`, `results_dir`, `packs_dir`, and `_pack_version_dir`. Those names are the functions in `checks.run`. Job poll and abort stay on the old server: GET `/requirements/jobs/{id}`, POST `/requirements/jobs/{id}/abort`, GET `/discover/jobs/{id}`, POST `/discover/jobs/{id}/abort`, and GET `/requirements/try-discovery/jobs/{id}`.

**Still.**

**Given** a route that polls, aborts, or serves a file
**When** that route is replaced
**Then** the replacement covers that path as well as the page GET
**And** `studio/check/router.py` only adapts `curbcheck/api.py`
**And** a direct call sees the same success, failure, and persisted effects.

### ARCH1-R04 — Authentication and the researcher routes

**Already.** There is no `studio/authentication/` package and no `studio/authorization/` package. The gate in `app/server.py` is an open project. `_requires_open_project` leaves Pack-editor routes under `/requirements/...` reachable without one. Discover claim routes go through `claims/ui/http.py`. That module still maps the Check picker and writes Claims. Review POST adapters stay in `app/review_model.py`.

**Still.**

**Given** a new route
**When** a request is unauthorized
**Then** the check lives with the authentication and authorization owners named by the target architecture
**And** the check applies to a direct call
**And** `claims/ui/http.py` and the Review POST adapters are removed only after the new route and its callers are verified.

### No longer relevant

None. Legacy Publish, the demo routes, Scaffold, Home, and Studio settings stay on the old server. This story does not remove them.
