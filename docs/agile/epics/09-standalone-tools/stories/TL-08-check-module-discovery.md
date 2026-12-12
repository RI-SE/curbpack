# TL-08 — Discover Check families as Python modules

**Status:** Updated 2026-12-11 against the code. The rows marked Already are in the code. Nothing is left in this story. This story is not authorization to change how Checks are found.

Extra Check files are [EP-16](../../done/16-check-config/EPIC.md). This story is not that design.

**Epic:** [EP-09 Headless CLI interfaces](../EPIC.md)

**As a curbcheck maintainer**, I want the current Check catalogue to stay the catalogue curbcheck already runs, so that a second discovery design is not started from this story.

### TL8-R01 — The catalogue that runs today

**Already.** Check ids and commands are `checks/available_checks.json`. A source run starts the command through `checks/dispatch.py`. `checks/bin` contains `curbcheck-exist`, `curbcheck-contents`, `curbcheck-git`, and `curbcheck-node`. The packaged binary uses `_HANDLERS` in `checks/__main__.py` for those four command names. The start command remains `python3 -m checks`, and `scripts/bin/curbcheck` starts that module. The ids in the registry include `exist`, `contents`, `fresh`, `owned`, `git_fresh`, `git_signed`, `git_author`, `git_signer`, `dep_ban`, `npm_dep_ban`, and `manifest_dep_ban`.

**Still.** Nothing.

Discovering Checks as modules under `checks/families/` is no longer relevant. A `demo` family, a generated registry, and dropping `_HANDLERS` or `checks/bin` are no longer relevant. Reading extra Check description files is no longer relevant here. That work is EP-16. This story does not become that design.
