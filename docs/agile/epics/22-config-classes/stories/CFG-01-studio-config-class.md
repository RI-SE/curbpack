# CFG-01 — Studio settings have one class

**Epic:** [EP-22 A configuration is a class](../EPIC.md)

**Status:** Accepted 2026-12-18. This page is not authorization to implement.

**As a person changing how Studio runs,** I want one class to load and save the two studio files, so that a setting has one owner.

## Acceptance behavior

### CFG1-R01 — One class loads both files

**Given** a user file `~/.curbpack/curbpack-studio.json` and a project file `<product-repo>/curbpack-studio.json`
**When** Studio reads its settings
**Then** `CurbpackStudioConfig` loads the user file and then the project file
**And** the two documents stay separate
**And** a reader returns the project value when that key is present, otherwise the user value, otherwise the built-in default
**And** no other module reads either file.

### CFG1-R02 — A write names its target

**Given** a setting that `CurbpackStudioConfig` owns
**When** a caller sets that setting
**Then** the call names the target, user or project
**And** only that file is written
**And** a project write rejects a key the project file is not allowed to hold
**And** no other module writes either file.

### CFG1-R03 — The class owns the file format

**Given** a studio file whose `format_version` is absent
**When** `CurbpackStudioConfig` loads it
**Then** the class treats that file as format version 0 and applies its own upgrade steps
**And** a save writes the current format version
**And** `docs/reference/workspace.md`, `docs/reference/configuration.md`, and the Runtime configuration section of `docs/agile/epics/02-modularize-studio/CURBPACK_ARCHITECTURE.md` still name this class as the owner.
