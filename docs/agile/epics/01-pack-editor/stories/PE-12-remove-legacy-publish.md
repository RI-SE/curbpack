# PE-12 — Remove the legacy Publish page

**Status:** Specified 2026-12-11. This story is the removal. It is not a new Publish workflow.

**Epic:** [EP-01](../EPIC.md)

**As a Pack editor**, I want the old Publish page gone, so that a Pack leaves the workspace as a ZIP and comes back through import, the same way an extracted Pack is opened.

ZIP export and import stay. They are [VL-02](../../done/11-pack-version-lifecycle/stories/VL-02-import-export.md). Signature bytes travel with the files. A missing or invalid signature does not block export or import. Signing a Requirement stays [PE-10](done/PE-10-sign-requirements.md). `seal_pack_directory` stays for a caller that seals a directory. Decided 2026-12-11 with the Update Pack directory question. Update does not read or write `published/`. That directory is not the local pack, the older pack, or the newer pack. This story still removes the writer. A directory that already sits there is not a version Update uses. Decided 2026-12-11. Studio does not publish to a remote and does not decide who may see a repository. A Pack leaves as a ZIP. Git is the customer's. This story does not add that publication.

### PE12-R01 — The page and the writer

**Already.** GET and POST `/requirements/publish` are served. POST calls `publish_pack`, which copies a sealed working copy to `published/<pack-id>/<version>` and refuses a copy whose seal does not verify. POST `/requirements/seal` seals the selected copy and returns to that page. A copy-page action with `next=publish` redirects there. `tests/test_requirements_publish.py` and `tests/test_requirements_ui.py` exercise that page.

**Still.**

**Given** the Pack Editor
**When** this story is done
**Then** `/requirements/publish` and `/requirements/seal` are gone
**And** `publish_pack` and `list_publication_blockers` are gone
**And** the Publish page module and its view-model are gone
**And** the copy page does not redirect to `/requirements/publish`
**And** tests do not POST those URLs or require a seal before `publish_pack`
**And** ZIP export and import still write and read the Pack directory
**And** `seal_pack_directory` still seals a directory when a remaining caller asks it to
