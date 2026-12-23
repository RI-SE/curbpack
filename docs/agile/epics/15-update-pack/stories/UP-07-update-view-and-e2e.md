# UP-07 — Update Pack view and end to end

**Status:** Updated 2026-12-11 against the pack pages, Check's stored Git snapshot, and Review. The rows marked Already are in the code. The rows marked Still are the rest of this story. This story is not authorization to build them. A thin TypeScript page for an unfinished EP-02 adapter is no longer relevant. Pack pages are Python in `studio/pack/pages.py`.

There is no Update page. The walk below is that page, using UP-01 through UP-06. The Extract again form is [PE-08](../../done/01-pack-editor/stories/done/PE-08-re-extract-and-compare.md).

**Epic:** [EP-15 — Update Pack](../EPIC.md)

**As a product team**, I want one Update page from a newer pack to the decisions I have to make, so that I can see which Claims are touched.

**Implementation note:** Preserve `curbpack.json` and Packs v2. The page shows the open repository's Git status now, from `git_snapshot`. The `commit` and `worktree` stored on an earlier Check run stay on that run. The page does not commit, stash, branch, or push. It does not poll for updates, and it does not store an update status. Decided 2026-12-11. The page is Python, like the requirement editor, in `studio/pack/pages.py`. It is thin: it shows the choices and posts them. The update rules stay in `studio/pack/impl/`. A later TypeScript conversion moves this page with the other pack pages. This story does not start that conversion.

### UP7-R01 — The page is not in the product

**Already.** Pack Sources, the requirement editor, `/requirements/compare`, and the Extract again form are the pack pages. None of them is an Update page. None of them shows the three packs, the three-way fields, and the affected Claims together. Pack pages do not commit, stash, branch, or push.

**Still.**

**Given** the open repository, a local pack with Claims, and a newer pack
**When** the person opens Update, resolves a conflict, applies, opens a Claim, rebinds, and runs Check
**Then** the local pack holds the accepted result
**And** Review shows that run with the existing Review page
**And** the origin version, the newer pack, and earlier signed reports are unchanged
**And** a Claim whose requirement digest is unchanged stays byte for byte as it was and is absent from the action list
**And** `stale` and `match` follow the digests.

**Given** a preview
**When** the person cancels, the origin version is missing, the path is unsafe, the namespace does not match, or the files changed after the preview
**Then** the page says what stopped it
**And** the loaded pack is unchanged
**And** the choices the person had entered are still there when the page stays open.

**Given** origin, a missing source, or a signature that does not verify
**When** Update shows the origin check
**Then** the page shows the stored origin and the signature reading as two facts.

### UP7-R02 — Git status of the open repository

**Already.** A Check run stores `commit` and `worktree` when `git_snapshot` succeeds. `worktree` is `clean` or `dirty`. When `git_snapshot` fails, the run result omits both keys. Review can show the stored worktree. Technical details show unavailable when the stored value is neither `clean` nor `dirty`. That is the run that was stored. The Check result row does not show the commit. No pack page shows the repository's Git status now.

**Still.**

**Given** an open product repository that is clean, has uncommitted changes, or whose Git status cannot be read
**And** zero or more earlier Check runs stored their own Git status
**When** the person opens Update
**Then** the page shows the current status as clean, uncommitted changes, or unavailable
**And** that line is the open repository now
**And** it is separate from the Git status stored on a Check run.

**Given** the open repository has uncommitted changes, or its Git status is unavailable
**When** the person selects versions, previews, and confirms Apply
**Then** those steps stay available
**And** Update does not commit, stash, branch, or push.

**No longer relevant.** A thin TypeScript Update page tied to an unfinished EP-02 HTTP adapter. The hand-authored RISE 1.0 and 1.1 counts are an example in the epic. They are not a fixture in the tree, and this story does not require those counts.
