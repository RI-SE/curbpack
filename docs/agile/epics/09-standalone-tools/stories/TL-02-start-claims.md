# TL-02 — Use Claims and Discovery operations from a command

**Status:** Updated 2026-12-11 against the code. The rows marked Already are in the code. A question replaces Still. This story is not authorization to implement.

Discovery and Claims are pages in the one Studio app. There is no Claims command.

**Epic:** [EP-09 Headless CLI interfaces](../EPIC.md)

**As an engineer**, I want Claims and Discovery operations without the Studio pages, so that a script can call the same functions the pages call.

### TL2-R01 — The command

**Already.** `scripts/bin` contains `curbcheck` only. There is no `python -m` entry for claims or for `studio.claim`. The Makefile has no claims target. The cover link Discovery & Claims opens `/discover`. The claims editor is `/claims`. Search is `studio/claim/impl/search.py`. It does not call `save_claim`. A Claim file is written by `write_claim` in `studio/claim/impl/bind.py`.

**Still.** Nothing.

**Decided 2026-12-11.** No command. Discovery stays `/discover` and the claims editor stays `/claims`. This story does not add a second binder.

A separate Claims process is no longer relevant. Waiting on VL-04 is no longer relevant. Binding is already `record_binding` and `write_claim` in `studio/claim/impl/bind.py`. This story does not add a second binder.
