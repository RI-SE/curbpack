# FMT-01 — Read an older file up to the current format version

**Status:** DONE 2026-12-15. Behavior already in the code as of 2026-12-10. Nothing in the product is left. Evidence: `impl/FMT-01.md`.

`format_version` is an integer on the saved file. A missing key is version 0. The Pack release stays `version` in `pack.json`. The on-disk directory stays `<packs_dir>/<pack-id>/<pack-version>/`.

The same load and save rule covers `curbpack.json`, `pack.json`, a Requirement, a Claim, a run result, review items, a review report, and a remedy report.

**Epic:** [EP-15 File format versions](../../EPIC.md)

**As a person opening a saved file,** I want an older file to load as the current format in memory, so that I can read it and convert that one file when I choose.

### FMT1-R01 — Load returns version 1 and leaves the bytes

**Already.** A missing `format_version` is version 0. Load returns version 1 in memory and does not write. A retired `{check, args}` Claim loads as the current Claim shape and is not written on load. `version_digest` ignores `format_version`.

**Given** a file whose `format_version` is greater than 1, or is not an integer
**When** it is loaded
**Then** the load is rejected and the file bytes stay.

### FMT1-R02 — The production chain is 0 to 1

**Already.** The production chain is only 0 to 1. That step sets `format_version` to 1 and changes no other field. `apply_format_chain` applies one function per step. Production does not register a later step.

### FMT1-R03 — Open, save, and Convert

**Already.** Opening a file does not ask and does not write. A normal save of a version-0 Requirement (`save_working_requirement`) or an existing Claim without the key (`write_claim`) keeps the key absent.

Convert is one form per older file on the Requirement editor, Pack sources, Claims, `curbpack.json`, and review items. Convert writes `format_version` 1 for that file only. Cancel leaves the bytes. Check and opening a sealed file do not ask and do not write.

**Still.** Nothing. A later contract change is a new story that adds the step 1 to 2. This story does not add it.
