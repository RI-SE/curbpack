# UP-01 — Select and identify three Pack snapshots

**Status:** Updated 2026-12-11 against `_pack_version_dir`, the requirement page, and pack import. The rows marked Already are in the code. The rows marked Still are the rest of this story. This story is not authorization to build them. The start line that waited on Pilot 2 and VL-00–VL-02 is no longer relevant. Those VL stories are done.

The open repository is the one [SYS-03](../../done/01-pack-editor/stories/done/SYS-03-one-repo-door.md) selected. `packs` lists pack ids. The version on disk is `<packs_dir>/<pack-id>/<pack-version>/pack.json`. `_pack_version_dir` loads that directory when there is exactly one. `origin` records the published pack and version that were copied. The signature is a separate reading. The Extract again form is [PE-08](../../done/01-pack-editor/stories/done/PE-08-re-extract-and-compare.md). `/requirements/compare` compares two workspace copies.

**Epic:** [EP-15 — Update Pack](../EPIC.md)

**As a product maintainer**, I want to name the local pack, the published version it records, and a newer pack, so that an update does not guess the files.

**Implementation note:** Preserve `curbpack.json` and Packs v2. `origin` stays `namespace`, `pack`, `version`, and `requirement`. Do not add a digest. Do not add a second version directory under the pack id. Namespace is not a directory name. The same pack id in two namespaces is not a second directory. Decided 2026-12-11. Apply writes the one directory the open repository loads, `<packs_dir>/<pack-id>/<version>/`. When the newer version is taken in, that directory's `pack.json` says that version. Git keeps the previous files. The older pack is the publisher file named by `origin.version`. It is read and left unchanged. When those bytes are not in the worktree, the person points at the directory that holds them, and that pointing writes nothing. The newer pack is the file the person supplies. It is shown and compared, and it is not installed as a second version directory. Dated working copies are the draft of that same local pack during editing. `published/` is none of these three places. This story does not choose a new directory layout.

### UP1-R01 — The loaded version and the declared origin

**Already.** Pack Sources and Check load the one directory `_pack_version_dir` resolves. Zero directories and more than one are errors. The requirement page shows namespace, pack id, and requirement id. When `origin` is present it shows each key that is set. The copy line names the published pack and version the requirement was taken from. Signature status is valid, invalid, or unsigned, from `read_digest`. `working_copy` and `accept_published_version` set `origin` from the published pack id and version, and from namespace and requirement id when the source has them. The pages do not call `accept_published_version`. `take_ownership` writes `origin` on the new workspace copy and leaves the source directory unchanged. A zip import installs a workspace copy. When a working copy of that pack id was already selected, the redirect opens the Extract again list.

**Still.**

**Given** the pack the open repository loads, the published version named by `origin.version`, and a newer pack the person supplies
**When** they start Update
**Then** the page shows each path, namespace, pack id, version, and the origin keys
**And** the local path is the one version directory the open repository loads
**And** the older path is the publisher file named by `origin.version`, or the directory the person points at when that file is not in the worktree
**And** the newer path is the file the person supplies
**And** the files are unchanged
**And** the newer pack is not installed as a second version directory under that pack id
**And** none of the three paths is `published/`.

### UP1-R02 — A missing predecessor, or a different pack

**Already.** `origin.version` is the published version stored on the requirement. The loaded directory is the one version `_pack_version_dir` found. Import refuses an archive that repeats the same namespace, pack id, and version.

**Still.**

**Given** `origin.version` names a published version and that snapshot is not available
**When** Update starts
**Then** Apply is not offered
**And** the page names the missing version
**And** the person can point at a directory that holds it
**And** pointing at that directory leaves the local pack unchanged.

**Given** the supplied pack's namespace or pack id differs from `origin`
**When** the person treats it as the newer pack
**Then** the page reports the mismatch
**And** it leaves both packs unchanged.

### UP1-R03 — One directory, and a safe path

**Already.** `_pack_version_dir` errors when the pack id has no version directory or more than one. The path is the pack id, so the loader does not choose between two namespaces. `select_published_pack` and `select_working_copy` require a single directory name. Import rejects an absolute member, `..`, and a symlink member, and writes only inside its temporary directory.

**Still.** Nothing. The selection in UP1-R01 uses these checks.

### UP1-R04 — Reading the three packs writes nothing

**Already.** Opening the requirement page or `/requirements/compare` leaves both copies unchanged. The Extract again form writes only on Apply, and that Apply is PE-08. There is no stored update record.

**Still.** Nothing, once UP1-R01 shows the three packs and writes nothing. Do not add an update record.

**No longer relevant.** The start gate that waited on Pilot 2 and VL-00–VL-02. Treating the Extract again list as Update Pack.
