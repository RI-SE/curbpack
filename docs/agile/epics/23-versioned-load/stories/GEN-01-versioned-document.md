# GEN-01 — A document reads its version first

**Epic:** [EP-23 A saved document loads by version](../EPIC.md)

**Status:** Accepted and locked 2026-12-19 by the maintainer. Copilot judged the epic and this story LEVEL 1 the same day. On 2026-12-20 the maintainer authorized a temporary compatibility search: if the first 32 bytes do not contain `format_version`, one shared function looks through the whole file. That function is removed in a later story. The same day the maintainer locked in-memory `upgraded` and `dirty` on the Pydantic class. Convert sets `upgraded`. Create starts `dirty` and not `upgraded`. Seal sets `dirty`. The class keeps the load path in memory. Save writes to that path. Opening a file does not ask and does not write. A save of an upgraded object asks before it writes the newest format. The dialog may offer a checkbox that stops asking for the rest of the session. Declining does not write. The class is the only reader and the only writer of its file. A change to a signed object removes `signed`. Seal adds `signed` and sets `dirty`. Without a change there is no save. The caller that writes to disk gives the path. Seal saves every document that receives a seal in that action, each by its own class, in the newest format, by the same save procedure. Review Sign also keeps today's `review_locked` write on `review_items.json`. Sign Off keeps today's `remedy_locked` write on that file. When a signed report has `remove_retired_checks` true, Sign still updates the Claim files that report named. The session is the Studio process. After a successful save, `dirty` and `upgraded` are false. Declining the upgrade can offer revert when the object has a load path; without a path the in-memory object is left as it is. Checking the stop-asking box and declining declines later dirty upgraded saves in that process without asking, and logs a warning. `curbcheck --add-check` refuses an older `curbpack.json`, writes nothing, and exits non-zero. This page is not authorization to implement.

**As a person opening a saved file,** I want the class to migrate it one version at a time, so that an older file becomes the current object without a central chain.

## Acceptance behavior

### GEN1-R01 — The version is a bounded prefix

**Given** a saved file
**When** the class loads it
**Then** the reader takes the integer from the first 32 bytes when those bytes contain `format_version`, and parses nothing else there
**And** if those bytes do not contain `format_version`, the class calls one temporary compatibility search of the whole file, still within 1 MiB
**And** that search lives in one module, and no document class copies it
**And** a file that has no `format_version` key is version 0
**And** a file that names `format_version` and does not yield an integer is rejected
**And** that rejected file is not treated as version 0
**And** a file whose `format_version` is greater than the class constant is rejected
**And** when the prefix yielded the number, the rest of the file is read only after that number, and only if the file is within 1 MiB
**And** no other module reads that file.

### GEN1-R02 — Each version migrates only from the one before

**Given** data whose version is older than the class constant
**When** the class loads it
**Then** the safety check accepts it without requiring the current schema
**And** the current convert function calls the previous convert function when the data is still older
**And** each function adds or transforms only its own fields and returns a plain dict
**And** the class is constructed from that dict, which is the current-version validation
**And** `upgraded` on the class is true when load called a convert function, and false otherwise
**And** `dirty` on the class is false after load
**And** neither flag is written to the file
**And** a load from a file keeps that path on the object, in memory only
**And** a load that did not come from a file has no disk path.

### GEN1-R03 — Save keeps the prefix

**Given** a class that writes the current format
**When** that class saves
**Then** it writes `format_version` as the first key, set to the class constant
**And** it writes to the path kept from load, when that path is present
**And** a create that is saved is given the disk path by the caller that writes the file
**And** no other module writes that file
**And** `upgraded`, `dirty`, and the load path stay off the file.

### GEN1-R04 — Save uses the in-memory flags

**Given** a loaded document
**When** the object is changed in memory
**Then** that change goes through the object
**And** `dirty` on the class is true.

**Given** a new document
**When** it is created
**Then** `dirty` is true
**And** `upgraded` is false.

**Given** a document
**When** it is sealed
**Then** `dirty` is true
**And** every document that receives a seal in that action is saved
**And** each of those files is saved by its own class in the newest format by the same save procedure.

**Given** Pack Seal
**When** the pack is sealed
**Then** `pack.json` is saved
**And** Requirement files in that pack directory are not written.

**Given** Review Sign
**When** the report is sealed
**Then** the review-report file is saved
**And** `review-report_<tid>.items.json` is saved
**And** `review_locked` is set on `review_items.json`.

**Given** a signed review report with `remove_retired_checks` true
**When** Review Sign runs
**Then** the Claim files that report named are updated as today.

**Given** a signed document that load converted in memory
**And** `dirty` is false
**When** the signature is checked
**Then** the document is still signed.

**Given** a signed document
**When** the object is changed
**Then** `signed` is removed
**And** `dirty` is true.

**Given** a saved file whose stored version is older than the class
**When** the class loads it
**Then** the file is not written
**And** the person is not asked to upgrade.

**Given** a loaded object that is not dirty
**When** a save is requested
**Then** the file is not written.

**Given** a dirty upgraded object
**When** a save of that object is requested
**Then** a dialog asks whether to upgrade the file
**And** the dialog recommends the upgrade
**And** the file on disk is still the older format until the person accepts.

**Given** that dialog
**When** the person declines
**Then** the file is not written
**And** if the object has a load path, the person can revert
**And** revert loads the object again from that path
**And** if the object has no load path, revert is not offered
**And** the in-memory object is left as it is.

**Given** that dialog
**When** the person accepts
**Then** that same object writes the file
**And** the file is the newest format
**And** the file is not written in an older format
**And** `dirty` is false
**And** `upgraded` is false.

**Given** that dialog
**When** the person checks the box that stops asking for this session
**And** accepts
**Then** that session asks only that once
**And** a later save of a dirty upgraded object in the same Studio process writes the newest format without asking
**And** a later start of that process asks again.

**Given** that dialog
**When** the person checks the box that stops asking for this session
**And** declines
**Then** the file is not written
**And** a later save of a dirty upgraded object in the same Studio process does not ask and does not write
**And** a warning is logged
**And** a later start of that process asks again.

**Given** a signed document that was changed
**When** it is saved
**Then** the saved file has no `signed` block.

**Given** a `curbpack.json` whose stored version is older than `CurbpackConfig`
**When** `curbcheck --add-check` runs
**Then** the process exits non-zero
**And** `curbpack.json` is not written
**And** the check description file is not written
**And** the message says the file must be updated.
