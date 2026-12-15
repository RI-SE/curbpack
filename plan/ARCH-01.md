# ARCH-01 — Thin FastAPI shell and component-owned REST routers

## Summary

- **Story:** `docs/agile/epics/02-modularize-studio/stories/ARCH-01-app-http-and-auth.md`
- **Goal:** FastAPI shell + component-owned routers, one route at a time, without breaking the old server.
- **Parked:** 2026-12-15. FastAPI work continues **after Christmas**. Do not merge into `main` until then.

## Current checkpoint

| Field | Value |
| --- | --- |
| Plan status | PARKED |
| Approved by | Maintainer, 2026-12-15 (Task 1 approved earlier; park decided same day) |
| Current task | Parked — no further ARCH-01 implementation on `main` |
| Last completed task | Task 1 (shell + `GET /api/pack/working-copies`) on branch only |
| Last verified tests | On branch: `tests.test_arch01_fastapi_shell` OK; not in `main` |
| Last checkpoint commit | see branch tip |
| RED commit | see branch history |
| Locked tests | `tests/test_arch01_fastapi_shell.py` (on branch) |
| Test model | Composer |
| Code model | Composer |
| Planted fault | recorded on branch |
| Requirements | ARCH1-R02 started on branch; ARCH1-R03/R04 deferred |
| Packs v2 | not applicable beyond calling existing backends |
| Blockers | Deferred until after Christmas by maintainer |
| **Exact next action** | Resume on branch `DanielFl/arch01-fastapi` after Christmas. Until then: execute `plan/pre-fastapi-sprints.md` on `main`. |

## Park note (2026-12-15)

- **Branch:** `DanielFl/arch01-fastapi` (rebased on `main` after ARCH-02/DOC-04 merge). Contains FastAPI + httpx, `studio/app.py`, `studio/pack/router.py`, locked test, and this story’s Task 1 work.
- **Patches (backup):** `../curbpack-patches/arch01-fastapi/` (four `format-patch` files).
- **`main`:** no FastAPI application; `python -m app` / `app/server.py` unchanged. ARCH-02 Pydantic models are in `main`.
- **Why parked:** EP-01 pilot closure and status cleanup before EP-02 HTTP migration. FastAPI is stage 5 and large; wrong season to risk a non-working product.

## Requirements and acceptance mapping

| Requirement ID | Story | Test / observed evidence | Status |
| --- | --- | --- | --- |
| ARCH1-R01 | ARCH-01 | Old server still dispatches on `main`. | ALREADY (keep) |
| ARCH1-R02 | ARCH-01 | One additive route on branch only; not in `main`. | PARKED |
| ARCH1-R03 | ARCH-01 | Check/jobs replacement. | DEFERRED |
| ARCH1-R04 | ARCH-01 | Auth packages. | DEFERRED |

## Tasks

### Task 0 — approve the plan — DONE (earlier)

### Task 1 — FastAPI shell + working-copies — DONE on branch, PARKED off `main`

Resume after Christmas from the branch tip. Do not re-apply patches onto `main` until that resume is authorized.

## Work log

- **2026-12-15 / park:** Maintainer: park FastAPI until after Christmas; finish EP-01/status work first. Branch `DanielFl/arch01-fastapi` holds Task 1. Pre-FastAPI sprints: `plan/pre-fastapi-sprints.md`.
