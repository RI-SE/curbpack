# PE-02 — List Packs

**Status:** DONE, 2026-12-11. Evidence and completed plan: `impl/PE-02.md`. Every row below is Already. Nothing is left. The unresolved row was clicked on the restarted Studio on 2026-12-11. It was a copy of `cyberready-test-product` with one extra id, `ghost-pack`, because `curbpack.json` in `../cyberready-test-product` was not edited.

The open repository is the one [SYS-03](SYS-03-one-repo-door.md) selected. This story does not open a second door and does not bring back the `curbpack` key. The list is the ids in `packs`, read under `packs_dir` in that repository's `curbpack.json`.

**Epic:** [EP-01 Pack Editor](../../EPIC.md)

**As a Pack author**, I want to see the Packs I work with so that I can open the right one.

**Already.** Pack Sources shows one row for each id in `packs` when `_pack_version_dir` resolves one version. The Pack Name cell is the namespace. Official name is `source.instrument`. The adapter is the one whose source URL equals the Pack URL, or `manual` when none does. The URL cell shows that URL, or Manual Content, and the pack directory under it. **Edit Sections** opens Pack Editor for that Pack. The sections on that page are that Pack's. A document that exists only in the workspace catalog is not a row. With no open repository, or with no `curbpack.json`, the page lists no Packs.

An id that `_pack_version_dir` cannot resolve, because it finds no version directory or more than one, is still one row. The row shows that id and the word `missing`, the same word Check uses. It does not say `manual`. Pack Name and official name are empty. The row has no **Edit Sections**, **Edit Pack Source**, or **Export Pack**. The id stays in `curbpack.json`.

The row also has **Edit Pack Source**. A resolved Pack also has **Export Pack**. The page has **Import From zipped Pack**. This list does not publish. Export stays on [PE-11](PE-11-publish-pack.md). Importing a Pack is not this card.

**Still.** Nothing.
