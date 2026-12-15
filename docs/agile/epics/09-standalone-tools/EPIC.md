# EP-09 — Headless CLI interfaces

**Status:** CLOSED 2026-12-15. All TL stories moved to `stories/done/` with the 2026-12-11 dispositions. No new Click/argparse CLIs. Not authorization to add a Pack/Claims/Review command. FastAPI routers remain EP-02 / ARCH-01 (parked).
**Authority:** [EP-02 target architecture](../02-modularize-studio/CURBPACK_ARCHITECTURE.md) and [system architecture](../../../arch/ARCHITECTURE.md).

## Goal

Provide useful command-line entry points to existing backend operations without starting a browser or creating independent application servers. **Curbpack has two systems:** Curbpack Studio (modular monolith) and Curbcheck (independent execution system). EP-09 does not split Studio into separate products, repositories or GUI processes.

## Design rule

A CLI parses arguments, calls its component's existing Python operations and prints results/errors with a meaningful exit code. **The CLI must not implement domain behavior.** REST routes call the same operations. Component code stays independent of the browser/HTTP layer; Studio Check is a GUI/REST adapter to `curbcheck/api.py` and is not a second Check engine. Do not create a CLI merely to satisfy the folder tree.

CLI commands and package entry-point spelling are settled against the actual post-EP-02 repository. Preserve existing public commands and flags unless a separate accepted change supersedes them.

## Stories

| ID | Deliverable | Disposition |
| --- | --- | --- |
| [TL-01](stories/done/TL-01-start-requirements.md) | Pack and Requirements command | DONE. No command. Pack Editor stays the Studio page. |
| [TL-02](stories/done/TL-02-start-claims.md) | Claims and Discovery command | DONE. No command. Discovery and Claims stay the Studio pages. |
| [TL-03](stories/done/TL-03-start-scaffold.md) | Scaffold command | DONE. Later a standalone component, or possibly a Studio plugin. No command in this story. |
| [TL-04](stories/done/TL-04-start-curbcheck.md) | curbcheck command | DONE. `scripts/bin/curbcheck` starts `python3 -m checks`. Still: nothing. |
| [TL-05](stories/done/TL-05-start-compile.md) | Compile command | DONE. PDF stays `compile-pdf.py`. A later command for review-report JSON is a new story. |
| [TL-06](stories/done/TL-06-start-review.md) | Review command | DONE. No command. Decisions and signatures stay on the Review page. |
| [TL-07](stories/done/TL-07-start-pilot-app.md) | One Studio application | DONE. `make start` runs the `app` module. No `pilot_app`. Still: nothing. |
| [TL-08](stories/done/TL-08-check-module-discovery.md) | Check module discovery | DONE. Superseded. Extra Check files are [EP-16](../done/16-check-config/EPIC.md). |

## Acceptance

- A supported CLI runs without the Studio HTTP server and uses the **same backend operation** as the owning REST endpoint (or, for Curbcheck, its public Python API).
- Direct-backend and CLI tests establish equivalent outputs, errors, and persistent side effects for equivalent inputs.
- CLI import paths do not require UI pages, FastAPI request objects or the app shell; Curbcheck does not depend on Studio.
- Studio starts as **one** application with its existing navigation and journeys; no per-component GUI servers or new `pilot_app` shell.
- Existing CLI, build, Make and packaging behavior remains available unless explicitly superseded. No new Make target is assumed here.
- Signed objects and reports remain unchanged when an operation is read-only. Existing tests continue to pass.

## Scope boundary

EP-02 owns the code/HTTP/UI migration. EP-11 owns identity, ZIP exchange, Requirement binding and historical resolution. EP-09 adds CLI exposure of **implemented** operations, not copies of their domain rules. TL-08 does not change Check discovery. Extra Check files are [EP-16](../done/16-check-config/EPIC.md).
