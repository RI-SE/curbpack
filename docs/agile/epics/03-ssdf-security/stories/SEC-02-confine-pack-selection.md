# SEC-02 — Keep Pack selection inside its workspace

**Status:** Updated 2026-12-11 against `select_working_copy` and `select_published_pack`. The rows marked Already are in the code. The rows marked Still are the rest of this story. This story is not authorization to implement the remaining work.

The checks live in `studio/pack/impl/workspace.py`. `requirements/workspace.py` re-exports them. Decided 2026-12-11: a symlink is not a further check. A write the user may not make is rejected by the operating system. `publish_pack` is not part of this story. Exchange is the VL-02 ZIP. Signature bytes travel with the files, and a missing or invalid signature does not block export or import. The old Publish page, its seal gate, and `publish_pack` are deleted by [PE-12](../../01-pack-editor/stories/done/PE-12-remove-legacy-publish.md).

**Epic:** [EP-03 SSDF security baseline and evidence](../EPIC.md)

**As a user**, I want Pack selection to reject identifiers that address directories outside the intended workspace, so that untrusted metadata cannot redirect reads or writes.

### SEC2-R01 — One directory name

**Already.** `_pack_id_name` raises `ModelError` when the id is empty or is not one directory name. `_timestamp_name` and `_version_name` do the same for the working-copy timestamp and the published version. `select_working_copy` uses the id and timestamp checks. `select_published_pack` uses the id and version checks. On 2026-12-11 a temporary workspace accepted `house`. The same calls rejected `../outside`, `/tmp/outside`, `house/../outside`, `..`, `.`, an empty id, `../external`, a version `../external`, and a version `/tmp/x`. POST `/select-pack` passes the form `pack_id` and `ref` to `mark_selected` or `mark_published_selected`, and those call the same functions. `do_POST` sends `ModelError` to the failure page. This update called the functions. It did not send the POST. Decided 2026-12-11: this story does not require that POST. The rejection run is the function call in `tests/cs/workspace_selector.py`. A valid POST stays in `test_pilot_pack_selection.py`.

A pack id that is one directory name is still selected when that directory is a symlink to a directory outside the workspace. The returned path resolves outside the workspace.

`tests/cs/workspace_selector.py` raises `ModelError` from `save_pack` because the fixture pack has no `namespace`. The select functions are not called. Decided 2026-12-11: the fixture gains `namespace` so the three tests reach `select_working_copy` and `select_published_pack`. The script stays in `tests/cs/`. `make test` does not collect it.

**Still.** The fixture packs in `tests/cs/workspace_selector.py` include `namespace`. A normal id still selects. `../outside` and `../external` still raise `ModelError` from the select functions. `make test` does not collect the script.

The two failing cases in `curbpack-studio-review(2).zip` are no longer relevant. Do not treat them as the current selection. Do not mark that traversal a pilot release blocker.
