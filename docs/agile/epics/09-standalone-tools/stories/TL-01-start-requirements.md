# TL-01 — Use Pack and Requirements operations from a command

**Status:** Updated 2026-12-11 against the code. The rows marked Already are in the code. A question replaces Still. This story is not authorization to implement.

Pack Editor is a page in the one Studio app. `make start` starts that app. There is no Pack or Requirements command.

**Epic:** [EP-09 Headless CLI interfaces](../EPIC.md)

**As a Pack maintainer**, I want Pack and Requirements operations without the Studio pages, so that a script can call the same functions the pages call.

### TL1-R01 — The command

**Already.** `scripts/bin` contains `curbcheck` only. There is no `python -m` entry for requirements or for `studio.pack`. The Makefile has no requirements target and no pack target. The cover link Pack Editor opens `/requirements`. Those routes stay in `app/server.py` and call `studio/pack`. `studio/app.py` and `studio/pack/router.py` are not in the tree.

**Still.** Nothing.

**Decided 2026-12-11.** No command. Pack and Requirements stay the Studio page. `make start` opens it. This story does not add a second editor. ZIP export and import stay on their page until a later story asks for a command.

A Pack REST router is no longer relevant. The HTTP server is `app/server.py`. Placeholders for VL-01, VL-02, and VL-03 are no longer relevant. Those stories are done. This story does not add a second Pack editor.
