# CLN-09 — A Check description is installed with its program

**Epic:** [EP-21 Clean up stray configuration files](../EPIC.md)

**Status:** Accepted 2026-12-18. This page is not authorization to implement.

**As a person opening a Claim on a machine,** I want a missing Check description to leave the Claim readable, so that the description can be installed with its program on another server.

The description is the five fields `format_version`, `id`, `command`, `args_schema`, and `remediation_hint`. It lives in the user's `.curbpack` directory, `~/.curbpack/check_configs/<id>.json`. It is not in the product repository, and it is not a field of either studio file.

A Claim that names a Check whose description is not installed still loads. That Check is not a pass, and no program is started. The Claim file is not rewritten.

## Acceptance behavior

### CLN9-R01 — The description is not in the product repository

**Given** a Check program installed with its description
**And** a product repository whose Claim names that Check id
**When** a run uses that description
**Then** the description is `~/.curbpack/check_configs/<id>.json`
**And** the product repository has no `check_configs/<id>.json`
**And** `curbpack.json` does not list that description.

### CLN9-R02 — A Claim without the description still opens

**Given** a Claim that names a Check id
**And** that description is not installed on this machine
**When** the Claim is opened
**Then** the Claim is shown
**And** that Check is not a pass
**And** no Check program is started
**And** the Claim file is unchanged.

### CLN9-R03 — Living pages follow the installation

**Given** `docs/reference/workspace.md`, `docs/reference/configuration.md`, `docs/reference/curbcheck-cli.md`, and `docs/user-guides/extra-checks.md`
**When** this story is done
**Then** they say a Check description is `~/.curbpack/check_configs/<id>.json`
**And** they do not say the product repository stores `check_configs/<id>.json`
**And** finished stories and `impl/` are left as they were.
