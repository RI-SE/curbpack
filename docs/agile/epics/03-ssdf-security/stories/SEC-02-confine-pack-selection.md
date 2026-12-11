# SEC-02 — Keep Pack selection inside its workspace

**Status:** Updated 2026-12-11 against `select_working_copy` and `select_published_pack`. The rows marked Already are in the code. The rows marked Still are the rest of this story. This story is not authorization to implement the remaining work.

The checks live in `studio/pack/impl/workspace.py`. `requirements/workspace.py` re-exports them. This story does not decide a symlink.

**Epic:** [EP-03 SSDF security baseline and evidence](../EPIC.md)

**As a user**, I want Pack selection to reject identifiers that address directories outside the intended workspace, so that untrusted metadata cannot redirect reads or writes.

### SEC2-R01 — One directory name

**Already.** `_pack_id_name` raises `ModelError` when the id is empty or is not one directory name. `_timestamp_name` and `_version_name` do the same for the working-copy timestamp and the published version. `select_working_copy` uses the id and timestamp checks. `select_published_pack` uses the id and version checks. On 2026-12-11 a temporary workspace accepted `house`. The same calls rejected `../outside`, `/tmp/outside`, `house/../outside`, `..`, `.`, an empty id, `../external`, a version `../external`, and a version `/tmp/x`. POST `/select-pack` passes the form `pack_id` and `ref` to `mark_selected` or `mark_published_selected`, and those call the same functions. `do_POST` sends `ModelError` to the failure page. This update called the functions. It did not send the POST.

A pack id that is one directory name is still selected when that directory is a symlink to a directory outside the workspace. The returned path resolves outside the workspace.

`tests/cs/workspace_selector.py` raises `ModelError` from `save_pack` because the fixture pack has no `namespace`. The select functions are not called.

**Still.** Nothing.

The two failing cases in `curbpack-studio-review(2).zip` are no longer relevant. Do not treat them as the current selection. Do not mark that traversal a pilot release blocker.
