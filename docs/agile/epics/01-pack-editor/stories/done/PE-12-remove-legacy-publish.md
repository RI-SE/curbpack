# PE-12 — Remove the legacy Publish page

**Status:** DONE, 2026-12-11. Evidence and completed plan: `impl/PE-12.md`. Every row below is Already. Nothing is left. The removal was checked on the restarted Studio on 2026-12-11. This story is the removal. It is not a new Publish workflow.

**Epic:** [EP-01](../../EPIC.md)

**As a Pack editor**, I want the old Publish page gone, so that a Pack leaves the workspace as a ZIP and comes back through import, the same way an extracted Pack is opened.

ZIP export and import stay. They are [VL-02](../../../done/11-pack-version-lifecycle/stories/VL-02-import-export.md). Signature bytes travel with the files. A missing or invalid signature does not block export or import. Signing a Requirement stays [PE-10](PE-10-sign-requirements.md). `seal_pack_directory` stays for a caller that seals a directory. Decided 2026-12-11 with the Update Pack directory question. Update does not read or write `published/`. That directory is not the local pack, the older pack, or the newer pack. This story still removes the writer. A directory that already sits there is not a version Update uses. Decided 2026-12-11. Studio does not publish to a remote and does not decide who may see a repository. A Pack leaves as a ZIP. Git is the customer's. This story does not add that publication.

### PE12-R01 — The page and the writer

**Already.** `/requirements/publish` and `/requirements/seal` are gone, for GET and for POST. Studio answers both as it answers any unknown path. The Pack Sources page no longer names Publish or Seal, and the copy page does not redirect to `/requirements/publish`. `publish_pack` and `list_publication_blockers` are gone from `studio/pack/impl/workspace.py` and from `requirements/workspace.py`. The Publish page module `requirements/ui/publication_page.py` and its view-model `app/publication_model.py` are gone. The tests do not POST those URLs or require a seal before `publish_pack`; `tests/test_pe12_remove_publish.py` asserts that the routes, the functions, and the modules are absent. ZIP export and import still write and read the Pack directory, as `tests/test_vl02_exchange.py` and `tests/test_requirements_export.py` assert. `seal_pack_directory` still seals a directory for a remaining caller. Signing a Requirement is unchanged: the editor still offers Sign.

**Still.** Nothing in this story. One thing outside it: Export Pack on a Pack Sources row of an open repository, such as `cra-baseline`, answers `catalog: field document: expected a known document, not cra-baseline`. The button sends the pack id as the document, and Export reads the workspace catalog. That was true at `3a2859c`, before these stories, and PE-12 did not change it. It is not a Publish page and this story does not add a new export workflow. It is recorded as a defect for a story of its own.
