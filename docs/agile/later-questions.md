# Questions from the 2026-12-11 story alignment

These epics are not on the Christmas Do list. The stories now say what the code does. The decisions below were not guessed.

## EP-02 — Where the remaining pieces live

Stages 0–3 are recorded. Stages 4–7 are not started. The pages are still Python.

- Decided 2026-12-11. Project selection and Studio settings belong to a small shell module that `studio/app.py` registers. They do not live in `studio/app.py`, and they are not a Pack, Claim, Check, Compile, or Review component. The module is not created yet. `open-repo.json` and `product_repos.json` stay in the Studio workspace. A checkout and a frozen app both use `~/curbpack-studio/workspace`. `--workspace` still selects another directory. `~/.curbpack/` stays the user settings file.
- Do `discovery/browse.py` and `discovery/browse_ui.py` move under `studio/claim/`, or stay?
- Do the Check engine bodies stay in `checks/`, with `curbcheck/api.py` re-exporting `checks.run`, or does this epic move those bodies into `curbcheck/`?

## EP-03 — What SEC-02 still has to reject

`select_working_copy` and `select_published_pack` reject an id or version that is not one directory name. The October traversal is not a release blocker.

- Should a one-segment pack id that is a symlink to a directory outside the workspace be rejected? `select_working_copy` still returns that path.
- Should `tests/cs/workspace_selector.py` be required to run? It raises in `save_pack` because the fixture pack has no `namespace`, so it never calls the select functions.
- Should the story still require an HTTP POST to `/select-pack`? The select functions were called directly.
- Should `publish_pack` be in SEC-02? That writer joins the form version without the one-segment check, and it was not run.

## EP-08 — Rows with no disposition

Each of the 55 `MUST-*` ids in `docs/testing/outside.md` has one disposition. Still is nothing for those ids.

- Do `HOUSE-SECRET-PATHS`, `R8`, `R9`, `PF-18`, and `PF-19` still need a disposition row?
- Is `docs/testing/outside-disposition.md`, and the README link to it, withdrawn?
- Is the `outside.md` row for `HOUSE-SECRET-PATHS` withdrawn, now that the pin claim lists only `README.md`, `SECURITY.md`, and `.well-known/security.txt`?

## EP-09 — Which headless commands still exist

`make start` runs Studio. `scripts/bin/curbcheck` runs Check. `python3 compile-pdf.py` writes a PDF. There is no requirements, claims, scaffold, review, or pilot command. TL-08 stays closed. Extra Check files stay with EP-16.

- Which command name, and which Pack and Requirements operations, should a headless command expose?
- Which command name, and which Claims and Discovery operations, should a headless command expose?
- Does scaffold stay a supported operation, and should a command call `write_stub`?
- Should a command also write the review-report JSON, or is `compile-pdf.py` the Compile command?
- Which Review operations, if any, should a command expose?

## EP-12 — The container

There is no Dockerfile, compose file, or Make target that builds or starts a container.

- Does DEV-01 still require a development container that Make builds and starts, with CI calling that same build?

## EP-13 — Decided

FINISHED 2026-12-11. The guide is `docs/development/regulation-adapter.md`. The `cd poc2` lines, the pointer from `xml-sources.md` to that guide, and the guide sentence about an empty NIS2 `adapter.yml` stub are DOC-06 row DOC6-23.

## EP-14

Annexes II, V, and VIII are in scope and not ready. The text atomizer already matches the poc oracles. No question.

## EP-15 Update Pack — Where an update is applied

Extract again stays PE-08. There is no Update page. This is not authorization to build one.

- Which directory is the local pack Apply may change, and where are the older pack (`origin.version`) and the newer pack read from? The open repository has one version directory per pack id. The workspace also has dated working copies and `published/<pack-id>/<version>`. Do not add a second version directory or a Packs v2 field.
- When only some requirements are taken from a newer pack, does `origin.version` stay as stored on every requirement, or may it change on the accepted requirements only?
- Is the Update page Python, like the requirement editor, or TypeScript?
