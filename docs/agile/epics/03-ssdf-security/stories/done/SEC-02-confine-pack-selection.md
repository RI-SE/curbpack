# SEC-02 — Keep Pack selection inside its workspace

**Status:** DONE, 2026-12-12. Evidence and completed plan: `impl/SEC-02.md`. The script is `tests/cs/workspace_selector.py`. The code commit is `df431f176850ea9e788682c98236697dc618c7b3`. There is no locked test: the change is the fixture inside that script. Every row below is Already. Nothing is left.

The checks live in `studio/pack/impl/workspace.py`. `requirements/workspace.py` re-exports them. Decided 2026-12-11: a symlink is not a further check. A write the user may not make is rejected by the operating system. `publish_pack` is not part of this story. Exchange is the VL-02 ZIP. Signature bytes travel with the files, and a missing or invalid signature does not block export or import. The old Publish page, its seal gate, and `publish_pack` are deleted by [PE-12](../../../done/01-pack-editor/stories/done/PE-12-remove-legacy-publish.md).

**Epic:** [EP-03 SSDF security baseline and evidence](../../EPIC.md)

**As a user**, I want Pack selection to reject identifiers that address directories outside the intended workspace, so that untrusted metadata cannot redirect reads or writes.

### SEC2-R01 — One directory name

**Already.** `_pack_id_name` raises `ModelError` when the id is empty or is not one directory name. `_timestamp_name` and `_version_name` do the same for the working-copy timestamp and the published version. `select_working_copy` uses the id and timestamp checks. `select_published_pack` uses the id and version checks. On 2026-12-11 a temporary workspace accepted `house`. The same calls rejected `../outside`, `/tmp/outside`, `house/../outside`, `..`, `.`, an empty id, `../external`, a version `../external`, and a version `/tmp/x`. POST `/select-pack` passes the form `pack_id` and `ref` to `mark_selected` or `mark_published_selected`, and those call the same functions. `do_POST` sends `ModelError` to the failure page. This update called the functions. It did not send the POST. Decided 2026-12-11: this story does not require that POST. The rejection run is the function call in `tests/cs/workspace_selector.py`. A valid POST stays in `test_pilot_pack_selection.py`.

A pack id that is one directory name is still selected when that directory is a symlink to a directory outside the workspace. The returned path resolves outside the workspace.

`tests/cs/workspace_selector.py` gives each fixture pack `"namespace": "RISE/Example"`. `save_pack` succeeds, and the three tests reach `select_working_copy` and `select_published_pack`. `python3 tests/cs/workspace_selector.py` — Ran 3 tests, OK. `house` selects. `../outside` and `../external` raise `ModelError` from those functions. The script stays in `tests/cs/`. `make test` does not collect it: discover of `tests` loads 821 tests and none from this script.

**Still.** Nothing.

The two failing cases in `curbpack-studio-review(2).zip` are no longer relevant. Do not treat them as the current selection. Do not mark that traversal a pilot release blocker.
