# REL-01 — Show the release we came from, and the latest notes

**Epic:** [EP-20 Release check at Studio start](../EPIC.md)

**Status:** Locked 2026-12-19. The installed tag is `installation.tag` in the user file. A newer release is one whose GitHub `published_at` is later than `installation.published_at`. This page is not authorization to implement. `plan/REL-01.md` stays `DRAFT`.

**As a person starting an installed Studio**, I want to see which release I am running and, when a newer published release exists, that release's notes, so that I can decide whether to upgrade.

## Acceptance behavior

The fixture is the contract. A live call to GitHub is not the acceptance evidence.

An installed start is a packaged executable whose real path is in `installation.directory` in `~/.curbpack/curbpack-studio.json`, and whose `installation` block has `tag`, `published_at`, `directory`, and `programs`.

### R1 — The installed tag is the release we came from

**Given** the running program is the packaged Studio executable
**And** the user studio file has `installation.tag` T, `installation.published_at` P, `installation.directory` equal to the directory of that executable, and `installation.programs` naming the programs that installer selected
**When** Studio starts and the fixture release tag is T and its `published_at` is P
**Then** the first page names T
**And** it does not present a newer release
**And** it does not present `0.0.1a` as the release
**And** it does not treat T as proof that every installed program matches T.

### R11 — A status other than OK asks for a reinstall

**Given** an installed start whose `installation.status` is present and is not `OK`
**When** Studio starts
**Then** the page shows `To restore a working installation, reinstall Curbpack using the installation instructions at https://github.com/RI-SE/curbpack.`
**And** it does not treat `installation.tag` as proof that the installation is consistent
**And** it shows no [UPDATE].

### R2 — A newer release shows that release and its body

**Given** an installed start whose `installation.tag` is T
**And** a fixture release whose tag is U, whose body is B, and whose `published_at` is later than `installation.published_at`
**When** Studio starts
**Then** the page names T and U
**And** it shows B as published, without a rewritten changelog.

### R3 — A source start is a checkout

**Given** Studio is started with `make start`
**And** the checkout is at commit C
**When** the process starts
**Then** the page says this run is a source checkout and names C
**And** it makes no request to the release endpoint
**And** it shows no [UPDATE]
**And** it names no install directory.

### R4 — A missing or incomplete installation is not an installed release

**Given** the running program is the packaged Studio executable
**And** the user studio file is missing, or has no `installation` block, or `installation.directory` is not the directory of that executable, or `installation.tag`, `installation.published_at`, `installation.directory`, or `installation.programs` is missing
**When** Studio starts
**Then** the page says this run is not an installed release
**And** it invents no tag
**And** it makes no request
**And** it shows no [UPDATE].

### R5 — The check does not stop Studio

**Given** an installed start and a fixture that refuses the release read
**When** Studio starts
**Then** the process still prints the local URL
**And** the page says the release check did not complete
**And** the product repository, `curbpack.json`, and any Pack are unchanged.

### R6 — A Studio file started as a checker command does not ask

**Given** the packaged Studio program, for example `curbpack-studio` or `curbpack-studio.exe`, started under a checker command name such as `curbcheck-exist`
**When** the process starts
**Then** it makes no request to the release endpoint.

### R7 — check_for_updates false does not ask

**Given** an installed start
**And** the user studio file has `releases.check_for_updates` `false`
**When** Studio starts
**Then** it makes no request to the release endpoint
**And** it shows no update dialog.

### R8 — Installed standalone curbcheck warns and never installs

**Given** the installed standalone checker program, for example `curbcheck` or `curbcheck.exe`, whose directory equals `installation.directory`
**And** that program is not the Studio file started under a checker command name
**And** the fixture offers a release whose `published_at` is later than `installation.published_at`
**And** `releases.check_for_updates` is not `false`
**When** the process starts
**Then** it prints the warning
**And** it does not install
**And** it offers no [UPDATE].

### R9 — An earlier published release is not offered

**Given** an installed start whose `installation.published_at` is P
**And** the fixture release's `published_at` is earlier than P
**When** Studio starts
**Then** it does not present that release as an update
**And** it shows no [UPDATE].

### R10 — An invalid time offers no update

**Given** an installed start
**And** `installation.published_at` is invalid, or the fixture release `published_at` is missing or invalid
**When** Studio starts
**Then** it offers no update
**And** it shows no [UPDATE].

## Open

None. Release order is GitHub `published_at`, locked 2026-12-19.

## Boundaries

No install and no download. That is REL-02, and only after [UPDATE]. CLI `curbcheck` never installs. No token. No second repository. No change to `tool_version` on a run result. No `curbpack-install.txt`.
