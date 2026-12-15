# Pre-FastAPI sprints (after ARCH-02 on main)

**Decided 2026-12-15.** FastAPI / ARCH-01 is **parked** on `DanielFl/arch01-fastapi` until after Christmas. See `plan/ARCH-01.md`.

These sprints run on branch **`DanielFl/pre-fastapi-sprints`** (off current `main` / `origin/main`). Do **not** commit this paperwork on `main`. They must not change runtime product behavior unless a sprint explicitly says so and is verified with `make test` in `.venv` (`pip install -r requirements.txt -r requirements-dev.txt` first). Prefer status/docs moves over code. Stop if a change would require inventing Packs v2 fields, new HTTP behavior, or weakening tests.

## Safety rules (every sprint)

1. Work on `DanielFl/pre-fastapi-sprints` (or another short-lived branch off `main`). Do not merge `DanielFl/arch01-fastapi`. Do not commit status work on `main`.
2. After any code change: `make test` → expect 897 PASS (or current full count) before claiming done.
3. No FastAPI imports on the branch that tracks `main` product code. No edits that make `app/server.py` depend on FastAPI.
4. Status-only sprints: move/close stories; do not “fix” product by editing tests to match wishes.
5. Agent may execute a sprint alone when every acceptance step is documentary or a named existing command; human-only sittings stay human.

## Progress (2026-12-15)

| Sprint | Status |
| --- | --- |
| A | Done on this branch (FMT-01, DOC-04, ARCH-02, EP-02 header, EP-15 FINISHED). |
| B | Done on this branch (EP-09 CLOSED, all TL → `stories/done/`). |
| C | Checklist written (`plan/SYS-01-sitting-checklist.md`). Waiting on maintainer OK of the 2026-12-11 sitting. |
| D | Already done in DOC-06 (2026-12-11 Checked rows); EP-04 marked FINISHED. |

---

## Sprint A — Close paper that already matches the code

**Goal:** Align agile tree with `main` after ARCH-02/DOC-04 merge. Zero product risk if only docs move.

**Do:**

1. **FMT-01 / EP-15 file-format:** Story and epic already say nothing left in the product. Move `FMT-01-version-and-upgrade-chain.md` to `stories/done/` (or epic `done/` if that is the house style). Update EPIC status to closed/complete for this epic page. No code.
2. **DOC-04:** Mark DONE against evidence already on `main` (`models/schema/`, `scripts/generate_document_schemas.py`, `tests/test_doc04_*`). Move story to `stories/done/`. Update `xmas-todo.md` “Waiting on DOC-04” → done.
3. **ARCH-02:** Story already DONE for R01/R02; ensure file lives under an appropriate `done/` path if that is the convention; leave R03/DOC-04 cross-links accurate.
4. **EP-02 epic header:** Record stage 4 (shared Pydantic) landed on `main`; stage 5 FastAPI parked (link `plan/ARCH-01.md`).

**Gate:** `make test` unchanged (docs-only → still green). No `requirements.txt` change.

**Stop if:** any step needs new schema fields or regenerating schemas with unexplained drift.

---

## Sprint B — EP-09 status closure (no new CLIs)

**Goal:** Close TL stories whose disposition is already “No command” / “Still: nothing” so EP-09 stops looking like open build work.

**Do:**

1. For each of TL-01, TL-02, TL-03, TL-05, TL-06, TL-08: set Status to closed/superseded per the epic table (2026-12-11 decisions); move to `stories/done/` if that matches other epics.
2. TL-04 / TL-07: confirm “Still: nothing” against `scripts/bin/curbcheck` and `make start` / `python -m app`; mark done with that evidence, no new entry points.
3. Update EP-09 EPIC status to reflect dispositions (not “eight open tools”).

**Gate:** docs only; `make test` green. Do **not** add Click/argparse CLIs.

**Stop if:** someone asks for a new Pack/Claims CLI — that is a new decision, not this sprint.

---

## Sprint C — SYS-01 pilot record (human sitting; agent prepares only)

**Goal:** Finish EP-01 acceptance paperwork without changing product code.

**Human (required):** Re-confirm or accept the 2026-12-11 sitting already recorded in `SYS-01-end-to-end-pilot.md` (pass / missing-file fail / skip / sign). Or run one fresh sitting with the same checklist.

**Agent may do without touching product code:**

1. Draft a one-page checklist from the story’s Already/Still and Sitting sections.
2. After maintainer OK: set SYS-01 Status to DONE, move to `stories/done/`, update EP-01 EPIC (pilot acceptance verified or explicitly accepted with dated note).
3. Update `xmas-todo.md` SYS-01 line to DONE.

**Gate:** No code change for this sprint unless a real sitting defect is found — then **stop** and open a bug/story; do not fix under SYS-01 authorization (“not authorization to add product behavior”).

---

## Sprint D — DOC-06 Still rows (human click-pass; agent edits text only)

**Goal:** One maintained pass over DOC-06 Still rows listed in `xmas-todo.md` (DOC6-06, 14, 16, 18, 21, 23, 32, 34, 35, 36). Inherited requirement ids stay.

**Agent:** After human answers, edit only the named DOC-06 story rows. No new pages (DOC6-22/24/25 stay absent).

**Gate:** docs only. Stop if a row implies new product UI.

---

## Explicitly out of these sprints

- Merging or continuing **ARCH-01 / FastAPI**
- **EP-15 Update Pack** (UP-01…07) — product feature after pilot
- **EP-03** SEC beyond reading blockers
- **EP-12** container
- Deduplicating Pydantic base classes (optional later polish, not a release gate)

## Suggested order

**A → B → C → D.** A and B are fully agent-safe. C and D need a human for the sitting/clicks; agent closes the paper afterward.

## Resume FastAPI

When authorized after Christmas: `git checkout DanielFl/arch01-fastapi`, read `plan/ARCH-01.md`, continue from Task 1 verified on that branch (next route or ARCH1-R03/R04 as chosen). Rebase onto current `main` first. Run `make test` in `.venv` with FastAPI deps installed before any merge discussion.
