# GEN-01 — A document reads its version first

**Epic:** [EP-23 A saved document loads by version](../EPIC.md)

**Status:** Accepted and locked 2026-12-19 by the maintainer. Copilot judged the epic and this story LEVEL 1 the same day. This page is not authorization to implement.

**As a person opening a saved file,** I want the class to migrate it one version at a time, so that an older file becomes the current object without a central chain.

## Acceptance behavior

### GEN1-R01 — The version is a bounded prefix

**Given** a saved file
**When** the class loads it
**Then** the reader takes the integer from the first 32 bytes and parses nothing else there
**And** a file that has no `format_version` key is version 0
**And** a file that names `format_version` and does not yield an integer is rejected
**And** that rejected file is not treated as version 0
**And** a file whose `format_version` is greater than the class constant is rejected
**And** the rest of the file is read only after that number, and only if the file is within 1 MiB.

### GEN1-R02 — Each version migrates only from the one before

**Given** data whose version is older than the class constant
**When** the class loads it
**Then** the safety check accepts it without requiring the current schema
**And** the current convert function calls the previous convert function when the data is still older
**And** each function adds or transforms only its own fields and returns a plain dict
**And** the class is constructed from that dict, which is the current-version validation.

### GEN1-R03 — Save keeps the prefix

**Given** a class that has loaded a document
**When** that class saves
**Then** it writes `format_version` as the first key, set to the class constant
**And** no other module writes that file.
