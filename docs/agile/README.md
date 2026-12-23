# Epics and user stories

This is the **user-facing backlog**: what people need to accomplish and how they recognize success. It is not the implementation specification.

- [BACKLOG.md](BACKLOG.md) is the remaining-work list, sorted into sprint1, sprint2, sprint ready, and Questions-Remains.
- [questions/](questions/README.md) holds the open decisions, in Swedish, one file per story or proposed epic.
- [AUTHORIZATION.md](AUTHORIZATION.md) is the implementation authorization for a story in the active sprint.
- [policies/serialized-data.md](../../policies/serialized-data.md) is the living rule for saved JSON documents, format versions, and convert functions.

- `epics/02-modularize-studio/` contains **EP-02 — Architecture migration**. Stage 4 (Pydantic / ARCH-02 + DOC-04 schemas) is on `main`. Stage 5 FastAPI / ARCH-01 is **parked** on `DanielFl/arch01-fastapi` until after Christmas. See [plan/ARCH-01.md](../../plan/ARCH-01.md).
- `epics/03-ssdf-security/` contains **EP-03 — SSDF security**. SEC-02 is done. SEC-01 still has the SSDF map. Not authorization to implement the remaining work.
- `epics/12-development-environment/` contains **EP-12 — Development environment**. Deferred. One container, built and started with Make. Not authorization to implement.
- `epics/15-update-pack/` contains **EP-15 — Update Pack**. Product feature after the pilot. The stories are not authorization to implement.
- `epics/18-tool-report-evidence/` contains **EP-18 — Saved tool reports as evidence**. Proposed 2026-12-16. The product owner accepts, rejects, or narrows it before any story. Not authorization to implement.
- `epics/19-pack-location/` contains **EP-19 — Where a Pack is read**. Proposed 2026-12-17. After EP-25. A product repository points at a publisher checkout and keeps only the Requirements it has taken. The product owner accepts, rejects, or narrows the decisions before any story. Not authorization to implement.
- `epics/21-config-file-cleanup/` contains **EP-21 — Clean up stray configuration files**. CLN-05–CLN-09 are accepted. EP-22 is finished, so those stories no longer wait for the configuration classes. `provisions.json` and `coverage.json` stay unchanged as extract scratch. Not authorization to implement.
- `epics/24-correct-route-names/` contains **EP-24 — Correct route names**. Parked 2026-12-23. Proposed 2026-12-18. The pack list, the sections page, and the requirements page are the three route names to check: `/pack-list`, `/pack-sections`, `/pack-requirements`. Those strings are examples, not a decision. Not authorization to implement. FastAPI stays parked.
- `epics/done/` holds finished epics: [EP-01](epics/done/01-pack-editor/EPIC.md), [EP-04](epics/done/04-studio-doc-truth/EPIC.md), EP-05, EP-06, EP-07, [EP-08](epics/done/08-out-of-model-cases/EPIC.md), [EP-09](epics/done/09-standalone-tools/EPIC.md), EP-10, [EP-11](epics/done/11-pack-version-lifecycle/EPIC.md), [EP-13](epics/done/13-developer-guides/EPIC.md), [EP-14](epics/done/14-regulation-adapters/EPIC.md), [EP-15 file format versions](epics/done/15-file-format-versions/EPIC.md), [EP-16](epics/done/16-check-config/EPIC.md), [EP-17](epics/done/17-bug-fixes-dec26/EPIC.md), [EP-20](epics/done/20-release-check/EPIC.md), [EP-22](epics/done/22-config-classes/EPIC.md), [EP-23](epics/done/23-versioned-load/EPIC.md), and [EP-25](epics/done/25-config-cleanup-ii/EPIC.md). A finished story inside an epic that is still open lives in that epic's `stories/done/`.
- `DECISIONS.md` is the history of product decisions, and the questions that are not in a story. A decision that belongs to a story is recorded there. `DECISIONS.md` does not copy it. Only accepted stories and derived requirements authorize implementation.

Flow: **Epic → Story → formal requirement (`docs/req/`) → test evidence (`docs/test/`, `tests/`) → implementation**. One story may produce several requirements; keep IDs stable and link them.
