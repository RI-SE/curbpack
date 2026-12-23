# REL-03 — The user file holds the installation and the release settings

**Epic:** [EP-20 Release check at Studio start](../../EPIC.md)

**Status:** DONE 2026-12-19. Evidence: `impl/REL-03.md`. Load, create, and Unix installer criteria are evidenced. Start-time silence stays REL-01. Windows installer fixtures were not run because PowerShell did not start.

**As a person starting Studio,** I want the installation identity and the release settings in my user file, so that a missing key still means Studio looks for a new release and includes pre-releases.

The file is `~/.curbpack/curbpack-studio.json`. The product file cannot set `installation` or the `releases` keys. A file written by this story has `format_version` 1. A missing `format_version` is version 0. The current loader reads the file. EP-22 is not required for this story. There is no `curbpack-install.txt`.

## Acceptance behavior

### REL3-R01 — A missing key means true

**Given** a user studio file with no `releases.check_for_updates` and no `releases.include_prerelease`
**When** the file is loaded
**Then** `check_for_updates` is `true`
**And** `include_prerelease` is `true`
**And** the file bytes are unchanged.

### REL3-R02 — A created file writes both keys

**Given** no user studio file
**When** Studio creates `~/.curbpack/curbpack-studio.json`
**Then** the file contains `format_version` 1
**And** it contains `releases.check_for_updates` `true`
**And** it contains `releases.include_prerelease` `true`
**And** the product file `curbpack-studio.json` does not contain those keys.

### REL3-R03 — The product file cannot set them

**Given** a product `curbpack-studio.json` that names `installation`, `releases.check_for_updates`, or `releases.include_prerelease`
**When** that file is loaded
**Then** the load is rejected
**And** the user file is unchanged.

### REL3-R04 — False means Studio and curbcheck do not look

**Given** a user studio file whose `releases.check_for_updates` is `false`
**When** an installed Studio starts
**Then** Studio makes no request to the release endpoint
**And** it shows no update dialog
**And** the file bytes are unchanged.
**When** an installed standalone `curbcheck` starts
**Then** it makes no request to the release endpoint
**And** it prints no update warning.

### REL3-R05 — A successful install writes the installation block

**Given** a successful installer run, including a manual SYS-05 run, that places the selected programs in directory D for tag T
**And** `~/.curbpack/curbpack-studio.json` already contains `bind`, `model`, `prompts`, `paths`, `researcher_mode`, `releases.check_for_updates`, and `releases.include_prerelease`
**When** the install has finished
**Then** `~/.curbpack/curbpack-studio.json` has `format_version` 1
**And** it has `installation.tag` T
**And** it has `installation.published_at` equal to that release's GitHub `published_at`
**And** it has `installation.directory` D
**And** it has `installation.programs` naming those programs
**And** it has `installation.status` `OK`
**And** no `curbpack-install.txt` is written beside the programs
**And** all existing user settings are preserved
**And** the installer updates only the installation metadata and the required format version.

### REL3-R06 — A failed install does not write a new tag

**Given** an installation block whose `installation.tag` is T
**And** an installer run that fails
**When** the install has stopped
**Then** `installation.tag` is still T
**And** `installation.published_at` is unchanged
**And** if a program file was already replaced, the new tag is still not written
**And** if a program file was already replaced, `installation.status` is `updating to` the tag that install tried to write
**And** if the program files were installed but the installation metadata could not be saved, the installer reports failure and does not report the installation as successful.

### REL3-R07 — A Pilot install without the block is unregistered

**Given** a packaged executable from an installation that has no `installation` block in the user file
**When** that program starts
**Then** the start is not an installed release
**And** no tag is guessed
**And** no update is offered.

### REL3-R08 — A missing format version is version 0

**Given** a user studio file with no `format_version`
**When** the file is loaded
**Then** the file is version 0
**And** the file bytes are unchanged.

## Open

None. The user studio file written by this story has `format_version` 1.
