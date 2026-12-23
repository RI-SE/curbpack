# REL-02 — Update dialog: release notes, [UPDATE] or [Skip]

**Epic:** [EP-20 Release check at Studio start](../../EPIC.md)

**Status:** DONE 2026-12-19. Evidence: `impl/REL-02.md`. [UPDATE] starts a temporary copy of the Studio executable in updater mode. The SYS-05 installer script for the offered tag is fetched and available before ordinary Studio exits. That copy waits until ordinary Studio has exited, runs that script with the explicit offered tag, and restarts Studio after success. A failed install is shown by that updater, including when Studio can no longer start, and the new tag is not written. Changing `Include pre-releases` rechecks which release may be offered. CLI `curbcheck` never installs. Windows native failure display was not exercised on this Mac.

**As a person running an installed Studio**, I want a dialog that says an update is available, shows that update's release notes, lets me turn the two release settings on or off, and lets me choose [UPDATE] or [Skip]. [UPDATE] installs that release and restarts Studio.

## Acceptance behavior

The fixture is the contract. A live call to GitHub is not the acceptance evidence. Tests use fixtures and simulated processes. They do not perform a real installation, and they do not build a PyInstaller binary.

An installed start is a packaged executable whose real path is in `installation.directory` in `~/.curbpack/curbpack-studio.json`, and whose `installation` block has `tag`, `published_at`, `directory`, and `programs`.

### R1 — A newer release shows the update dialog

**Given** an installed Studio whose `installation.tag` is T and whose directory equals `installation.directory`
**And** REL-01 has shown a newer release U
**When** the page is shown
**Then** it shows a dialog that says an update is available
**And** the dialog shows that update's release notes
**And** the dialog shows the checkbox `Look for new releases when Studio starts`
**And** the dialog shows the checkbox `Include pre-releases`
**And** the choices are [UPDATE] and [Skip]
**And** the workspace, Packs, Claims, signatures, and the product repository are unchanged.

### R2 — [UPDATE] installs and restarts Studio

**Given** an installed Studio with a newer release U offered
**And** the update dialog offers [UPDATE]
**When** the person chooses [UPDATE]
**Then** Studio starts a temporary copy of the running Studio executable in updater mode
**And** that copy receives release U, `installation.directory`, and `installation.programs`
**And** the existing SYS-05 installer script for tag U is fetched and available before the ordinary Studio process exits
**And** the ordinary Studio process exits
**And** the copy waits until that Studio process has exited before it replaces any installed program
**And** before any installed program is replaced, `installation.status` is `updating to U`
**And** the copy runs that already available SYS-05 installer script with the explicit tag U, not `latest`
**And** the copy can start that script even when the installed Studio executable can no longer start
**And** `CURBPACK_INSTALL_DIR` is `installation.directory`
**And** the programs replaced are `installation.programs`
**And** those scripts download and checksum-verify every selected release asset before replacing any installed program
**And** the copy installs release U into `installation.directory`
**And** after that successful install, `installation.tag` is U
**And** `installation.status` is `OK`
**And** `installation.published_at` is that release's GitHub `published_at`
**And** the copy starts the new Studio
**And** no extra permanent updater is installed
**And** CLI `curbcheck` does not install
**And** the workspace, Packs, Claims, signatures, and the product repository are unchanged.

### R3 — A checkout and a start without an installed release show no update

**Given** a source checkout, or a packaged start whose directory does not equal `installation.directory`
**When** the page is shown
**Then** it shows no [UPDATE]
**And** it does not download
**And** it does not restart Studio for an update
**And** it does not start the updater copy.

### R4 — The notes do not depend on an asset lookup

**Given** an installed start with a newer release offered
**When** the page is shown
**Then** the notes are shown
**And** Studio does not fetch `SHA256SUMS` to decide to show them.

### R5 — [Skip] hides the update action

**Given** an installed start with a newer release offered
**And** the dialog offers [UPDATE] and [Skip]
**When** the person chooses [Skip]
**Then** the update action is gone for the rest of this process
**And** the installed tag and the notes stay
**And** Studio does not download, does not install, and writes nothing
**And** `releases.check_for_updates` and `releases.include_prerelease` are unchanged
**And** a later process, with a newer release still offered and `releases.check_for_updates` not `false`, shows the dialog again.

### R6 — The dialog can turn the two settings off or on

**Given** an installed start with a newer release offered
**And** the update dialog is shown
**When** the person unchecks `Look for new releases when Studio starts`
**Then** the user file `~/.curbpack/curbpack-studio.json` has `releases.check_for_updates` `false`
**And** the dialog shows `Studio will stop looking for new releases. To look again later, open ~/.curbpack/curbpack-studio.json and set check_for_updates to true.`
**And** the dialog still offers [UPDATE] and [Skip]
**When** the person checks that box again in the same dialog
**Then** the user file has `releases.check_for_updates` `true`
**And** that sentence is gone.
**When** the person unchecks `Include pre-releases`
**Then** the user file has `releases.include_prerelease` `false`
**And** Studio checks again with that setting
**And** if a newer allowed release exists, the dialog shows that release's notes
**And** if no newer allowed release exists, the dialog offers [OK] and does not offer [UPDATE]
**And** if that check fails, the dialog says the release check did not complete, and does not keep offering a release that the new setting no longer allows
**When** the person checks `Include pre-releases` again
**Then** the user file has `releases.include_prerelease` `true`
**And** Studio checks again with that setting
**And** if a newer allowed release exists, the dialog shows that release's notes
**And** if no newer allowed release exists, the dialog offers [OK] and does not offer [UPDATE]
**And** if that check fails, the dialog says the release check did not complete, and does not keep offering a release that the new setting no longer allows.
**And** after `Look for new releases when Studio starts` has been unchecked, `releases.check_for_updates` `false` still governs later starts and does not remove [UPDATE] or [Skip] from the current dialog.

### R7 — CLI curbcheck never installs

**Given** an installed standalone `curbcheck` with a newer release offered
**When** that program runs
**Then** it prints the warning
**And** it does not install
**And** it does not restart Studio
**And** it offers no [UPDATE]
**And** it does not start the updater copy.

### R8 — A failed update is reported and the new tag is not written

**Given** an installed start with a newer release offered
**When** the person chooses [UPDATE]
**And** the installation fails
**Then** `installation.tag` is unchanged
**And** `installation.published_at` is unchanged
**And** the updater copy shows:

```text
Update failed

Curbpack could not complete the update. Some program files may have been replaced.

To restore a working installation, reinstall Curbpack using the installation instructions at https://github.com/RI-SE/curbpack.

Your workspace and project files have not been modified.
```

**And** that text reaches the person even when the installed Studio executable can no longer start
**And** on Windows the updater may show that text in a simple error window
**And** on Unix the updater may use an available dialog, and prints the same text on the terminal when no dialog is available
**And** if a required asset is missing or a checksum does not match, no installed program has been replaced
**And** if a program file was already replaced, the new tag is still not written
**And** if a program file was already replaced, `installation.status` is `updating to U`
**And** the updater does not attempt to restore the installation automatically
**And** Studio does not treat the unchanged tag as proof that the installation is consistent
**And** a later installed start, when `installation.status` is not `OK`, shows `To restore a working installation, reinstall Curbpack using the installation instructions at https://github.com/RI-SE/curbpack.`

## Open

None.

## Boundaries

No silent install. No background run. No upgrade from a source checkout. CLI `curbcheck` never installs. SYS-05 still governs checksums, program selection, and the rule that a workspace is not an install target. A missing asset or a bad checksum fails the update before any installed program is replaced. Automatic rollback and recovery from interrupted installations are out of scope. No extra permanent updater is installed. PyInstaller onefile, GitHub Releases, and the existing SYS-05 installer scripts stay.
