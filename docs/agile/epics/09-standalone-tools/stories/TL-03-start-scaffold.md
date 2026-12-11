# TL-03 — Scaffold from a command, if it stays

**Status:** Updated 2026-12-11 against the code. The rows marked Already are in the code. A question replaces Still. This story is not authorization to implement.

Scaffold is a page on the Studio server. The cover does not link it. There is no scaffold command.

**Epic:** [EP-09 Headless CLI interfaces](../EPIC.md)

**As a developer**, I want the existing stub write without the Studio page, so that a missing file can be created from a command.

### TL3-R01 — The command

**Already.** `scripts/bin` contains `curbcheck` only. There is no `python -m` entry for scaffold. The Makefile has no scaffold target. GET and POST `/scaffold` stay in `app/server.py`. The page is `app/scaffold_page.py`. POST calls `_write_scaffold` in `app/scaffold_write.py`, which calls `write_stub` in `scaffold/stub.py`. The write uses `Workspace.repo`, which is the workspace `product` directory. `write_stub` refuses a path that leaves that directory, and it refuses a path that already exists. The stub text includes `curbpack-scaffold: incomplete stub. Not approved evidence.` The cover does not link `/scaffold`.

**Still.** Nothing.

**Decided 2026-12-11.** Scaffold stays. It becomes its own standalone component, or possibly a plugin to Studio. That slice is later. This story does not add a command, and it does not create the component or the plugin. `/scaffold` and `write_stub` stay until that slice.

A separate scaffold server is no longer relevant. A new scaffold subsystem is no longer relevant. The stub stays `scaffold/stub.py`. This story does not add agents or repair.
