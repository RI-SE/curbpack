# CFG-03 — A save asks before it upgrades the file

**Epic:** [EP-22 A configuration is a class](../EPIC.md)

**Status:** Accepted 2026-12-18. This page is not authorization to implement. GEN-01 was accepted and locked 2026-12-19. On 2026-12-20 GEN-01 took upgrade-on-save for the eight existing document classes, including `CurbpackConfig`. GEN-01 decline leaves the file unwritten and offers revert only when the object has a load path. This story still waits until CFG-01 loads `CurbpackStudioConfig`.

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
