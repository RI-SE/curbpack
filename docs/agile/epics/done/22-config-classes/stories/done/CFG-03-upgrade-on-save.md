# CFG-03 — A save asks before it upgrades the file

**Epic:** [EP-22 A configuration is a class](../../EPIC.md)

**Status:** DONE 2026-12-22. Evidence: `impl/CFG-03.md`.

**As a person saving a configuration,** I want to be asked before an older file is rewritten, so that a declined save does not drop the changes.

The object is the one loaded when the program started. The save checks that object.

## Acceptance behavior

### CFG3-R01 — An upgraded object asks

**Given** a configuration file whose `format_version` is older than the class
**And** the class loaded it at start, converted it in memory, and set `upgraded`
**When** a save of that object is requested
**Then** a dialog asks whether to upgrade the file
**And** the dialog recommends the upgrade
**And** the file on disk is still the older format until the person accepts.

### CFG3-R02 — Declining keeps the file and drops the save

**Given** the dialog from CFG3-R01
**When** the person declines
**Then** the file is not written
**And** the changes from this save are not kept.

### CFG3-R03 — Accepting writes through the object

**Given** the dialog from CFG3-R01
**When** the person accepts
**Then** that same object writes the file
**And** the file is the current format version
**And** no other module writes it.
