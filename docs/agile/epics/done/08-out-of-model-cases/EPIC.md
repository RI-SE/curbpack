# EP-08 — Cases outside the Studio way

**Status:** Updated 2026-12-11. The `MUST-*` dispositions are the column in `docs/arch/SYSTEM_REQUIREMENTS.md`. `R8`, `R9`, `PF-18`, and `PF-19` are withdrawn from Curbpack and have no disposition row. `HOUSE-SECRET-PATHS` is not an outside id. `docs/reference/packs2.md` keeps the longer list as its historical example. Does not block EP-07. Does not edit `cyberready-test-product`.

**Goal:** Every `MUST-*` id in `docs/testing/outside.md` has one disposition in `docs/arch/SYSTEM_REQUIREMENTS.md`. No row is a pass. `docs/testing/outside-disposition.md` is not in this tree.

## Stories

| ID | User goal | Starts when |
| --- | --- | --- |
| [OUT-01](stories/done/OUT-01-disposition.md) | Dispose every id TST-01 did not carry | DOC-03 and TST-01 are accepted |

## Epic acceptance

Each `MUST-*` id in `docs/testing/outside.md` has one row in `docs/arch/SYSTEM_REQUIREMENTS.md`. The disposition is `arrived`, `simplified`, `not implemented`, or `not a curbcheck requirement`. No row is a pass. Packs v2 and the subsystem architecture win where a sentence conflicts. `docs/testing/outside-disposition.md` is not in this tree, and `docs/testing/README.md` does not link it. Nothing in this epic is a passing test.

## Out of scope

Implementing a new requirement. Editing the reference product. Editing `daniel/ny_sdd/` except by citation. Rewriting suite procedures.
