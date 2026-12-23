# EP-20 — Release check at Studio start

**Status:** Accepted 2026-12-18, narrowed. On 2026-12-19 the maintainer moved this epic ahead of EP-22 so an installed Studio can see the next release. The same day the maintainer locked the decisions below. Later the same day the maintainer replaced the partial-update requirement in decision 6, and locked release order, format version 1, and the failure text. This page is not authorization to implement. The current loader reads the user file. EP-22 is not required for this epic. [EP-25](../25-config-cleanup-ii/EPIC.md) comes after this epic. REL-03 is DONE (`impl/REL-03.md`). REL-01 is DONE (`impl/REL-01.md`). REL-02 is DONE (`impl/REL-02.md`).

## Installation and settings, 2026-12-19

`curbpack-install.txt` is not part of this epic. There is no file beside the executable for the tag, the install directory, or the programs. Studio and curbcheck read `~/.curbpack/curbpack-studio.json`. They do not keep a second copy.

The installer writes the installation block after a successful install. It preserves existing user settings and updates only the installation metadata and the required format version. If the program files were installed but that metadata could not be saved, the installer reports failure and does not report the installation as successful. No rollback is required. Example:

```json
{
  "format_version": 1,
  "installation": {
    "tag": "2026-12-18",
    "published_at": "2026-12-18T12:00:00Z",
    "directory": "/home/user/.local/bin",
    "programs": ["curbpack-studio", "curbcheck"],
    "status": "OK"
  },
  "releases": {
    "check_for_updates": true,
    "include_prerelease": true
  }
}
```

A start is an installed release only when all of these hold: the running program is a packaged executable, for example `sys.frozen`; `installation.directory` names a directory; and the real path of the running executable is in that directory. A packaged binary whose path does not match `installation.directory` is not an installed release and does not offer [UPDATE]. A source start never asks GitHub. A missing `installation` block is not an installed release. No tag is invented. An existing Pilot installation that does not yet have `installation` in the user file is unregistered until the installer has been run again. No tag is guessed and no update is offered.

The fields are format version 1 of that file. A missing `format_version` is version 0, the rule locked in [EP-23](../done/23-versioned-load/EPIC.md). The current user file has no `format_version`. Until EP-22 exists, the current loader reads the file. A missing `releases.include_prerelease` means `true`. A missing `releases.check_for_updates` means `true`. The tag used for the installed release is `installation.tag`. That tag is the last tag written after a successful install. It is not proof that every installed program matches that release. A successful install also writes `installation.status` `OK`. Before any installed program is replaced, the installer writes `installation.status` to `updating to <tag>`, where `<tag>` is the release being installed. `installation.tag` stays the last successful tag until that install succeeds. A start whose `installation.status` is present and is not `OK` shows the reinstall sentence from locked decision 11.

## Locked decisions, 2026-12-19

1. One configuration file. `~/.curbpack/curbpack-studio.json` holds the installed tag, `installation.published_at`, the install directory, the installed programs, and the release settings. There is no `curbpack-install.txt`.
2. Installation identity. The program must be packaged, and its real path must match the registered installation.
3. The setting is `releases.check_for_updates`. The earlier name `automatic_updates` is not used.
4. Studio and standalone `curbcheck` both respect `check_for_updates`.
5. [UPDATE] and [Skip] stay on the dialog even when the person unchecks the update check. That setting governs later checks.
6. A separate process handles replacement and restart. [UPDATE] starts a temporary copy of the Studio executable in updater mode. That copy receives the offered release, `installation.directory`, and `installation.programs`. The existing SYS-05 installer script for that tag is fetched and available before ordinary Studio exits. Ordinary Studio then exits. The copy waits until that Studio process has exited, then runs that already available script with the explicit offered tag, not `latest`. All release assets must be downloaded and checksum-verified before replacing installed programs. If installation fails, the updater copy shows the failure text in locked decision 11 and the reinstall instructions, including when the installed Studio executable can no longer start. On Windows that copy may show a simple error window. On Unix it may use an available dialog, and prints the same text on the terminal when no dialog is available. No extra permanent updater is installed. Automatic rollback and recovery from interrupted installations are out of scope.
7. The tag and `installation.published_at` are written to the JSON only after a successful installation, including when SYS-05 is run by hand. Existing user settings are preserved. The installer updates only the installation metadata and the required format version. If installation fails after a program file has been replaced, the new tag is not written. If the program files were installed but the installation metadata could not be saved, the installer reports failure and does not report the installation as successful.
8. A different tag is not automatically a newer release. Studio must not offer an older release as an update.
9. Release order is GitHub `published_at`. A release is offered only when its `published_at` is later than `installation.published_at`. A missing or invalid time offers no update. Publication order defines newer. The tag text does not. This is a deliberate simplification, not a guarantee of the code's version order.
10. The user studio file written by this epic has `format_version` 1. A missing `format_version` is version 0.
11. A failed update shows this text:

```text
Update failed

Curbpack could not complete the update. Some program files may have been replaced.

To restore a working installation, reinstall Curbpack using the installation instructions at https://github.com/RI-SE/curbpack.

Your workspace and project files have not been modified.
```

The last sentence holds because the update flow does not modify those files. After a failed update, `installation.tag` may name an earlier successful install. Studio must not treat that tag as proof that the installation is consistent. The later start sees that `installation.status` is not `OK` and shows: `To restore a working installation, reinstall Curbpack using the installation instructions at https://github.com/RI-SE/curbpack.`

When EP-22 exists, the class does the convert step, and a save after an in-memory upgrade asks before it writes the new format.

[SYS-05](../01-pack-editor/stories/done/SYS-05-simple-installation.md) stays in force. It already installs and, on a repeat run, replaces the selected programs. It excludes automatic background updates. This epic does not reopen that exclusion.

## What was decided

Ten choices, accepted 2026-12-18, with the pre-release choice added the same day. Signing and a separate security branch are out of this epic. One person publishes one release. The notes carry the advisory.

1. **Three stories, in this order.** [REL-03](stories/done/REL-03-release-settings.md) holds the user-file fields. [REL-01](stories/REL-01-show-next-release.md) names the release this installed Studio came from and, when a newer published release exists, shows that release and its notes. [REL-02](stories/REL-02-upgrade-installed.md) shows a dialog for that update. The dialog says an update is available, shows that update's release notes, and offers [UPDATE] and [Skip]. [UPDATE] installs that release and restarts Studio. A silent upgrade with no notes stops this epic. CLI `curbcheck` never installs.
2. **An installed Studio asks GitHub, and so does an installed standalone curbcheck.** Both ask only when the running packaged executable sits in `installation.directory` from the user file. Studio shows the update dialog. The standalone curbcheck prints the warning, does not offer [UPDATE] or [Skip], and never installs:

   ```text
   [notice] A new release of curbcheck is available: 2026-12-10-Pilot -> 2026-12-18
   [notice] Update as soon as possible at https://github.com/RI-SE/curbpack/releases/latest
   [notice] This notice will not be repeated until tomorrow.
   ```

   The names are the installed release and the latest release. The notice is printed only when a newer release is offered. A successful read is recorded in `~/.curbpack/` and is not repeated until the next day. A failed read writes nothing. A source start does not ask. A checker command name, such as `curbcheck-exist`, does not ask. A Check, Review, or compile does not ask. `make start` runs `python -m app` and does not ask. When `releases.check_for_updates` is `false`, neither Studio nor standalone `curbcheck` asks. MUST-48 and MUST-81 stay: evaluation and review do not use the network.
3. **The release we come from is `installation.tag` in the user studio file.** It is not `TOOL_VERSION`. That string is `0.0.1a` in `common/version.py`. It is not compiled into the binary. `scripts/release/publish.py` chooses the tag after CI has built the bytes. The installer already resolved the tag (`CURBPACK_VERSION`, or GitHub latest). After a successful install, including a manual SYS-05 run, it writes `installation.tag`, `installation.published_at`, `installation.directory`, `installation.programs`, and `installation.status` `OK` into `~/.curbpack/curbpack-studio.json`. Before any installed program is replaced, it writes `installation.status` `updating to <tag>`. `installation.published_at` is the GitHub `published_at` of that same release. Existing user settings are preserved. The installer updates only the installation metadata and `format_version` 1. A failed install does not write a new tag or a new `published_at`. If the program files were installed but the installation metadata could not be saved, the installer reports failure and does not report the installation as successful. The recorded tag is the last successful write. It is not proof that the installed programs match that release. `installation.directory` is the directory the programs were installed into. That directory is the only install directory this start may name. A source start is a checkout. A packaged binary whose directory is not `installation.directory`, a missing `installation` block, and a missing user file are the same: this start is not an installed release. No tag is invented. No [UPDATE] is shown. No install directory is named. A Pilot installation without this block stays unregistered until the person runs the installer once more. The checkout, the current working directory, and the product repository are never install directories.
4. **A new release is a GitHub release on `RI-SE/curbpack` whose `published_at` is later than `installation.published_at`.** The ask happens only for an installed Studio, or an installed standalone curbcheck, whose executable directory matches `installation.directory`, and only when `releases.check_for_updates` is not `false`. A different tag is not by itself a newer release. Studio and `curbcheck` must not offer an older release as an update. The tag text is not a version number. A missing or invalid `installation.published_at`, or a missing or invalid release `published_at`, offers no update. Drafts stay out. The repository is fixed. The request carries no token, no workspace path, no product commit, and no machine id. The live releases `2026-12-10-Pilot`, `2026-11-26-Pilot-2`, and `2026-11-02-Pilot` each have a `published_at` value.

   The user file `~/.curbpack/curbpack-studio.json` holds `releases.include_prerelease`. The product file cannot set it. Absent means `true`. `true` reads the newest published release, which may be a prerelease: the first object from `GET /repos/RI-SE/curbpack/releases`. `false` reads the newest release whose `prerelease` field is false, which is what `GET /repos/RI-SE/curbpack/releases/latest` returns. Studio and the standalone curbcheck use that same value. The dialog can turn it off, and that writes `false` into the user file. The dialog then offers that ordinary release only when its `published_at` is later than `installation.published_at`, and otherwise says there is no update. In that no-update case the button is [OK]. While an update is offered the buttons stay [UPDATE] and [Skip].
5. **The notes are the GitHub release body, shown as published.** This epic does not add a changelog heading, and it does not parse the body into sections. A security fix is the next release. The body is the advisory.
6. **A failed or slow read still starts Studio.** The process prints the local URL without waiting on the check. The page says the release check did not complete. The check runs once per start and does not poll. Nothing is written into the product repository, `curbpack.json`, or a Pack. The only retained release-check record is the day stamp in `~/.curbpack/` from decision (2).
7. **Studio shows a dialog when a newer release is offered.** The dialog says that an update is available and shows that update's release notes. The choices are [UPDATE] and [Skip]. On 2026-12-18 the maintainer said CLI `curbcheck` only warns, and Studio is the UX that can install. On 2026-12-19 the maintainer restated that [UPDATE] makes Studio install the update and restart itself. Later the same day the maintainer locked the updater as a temporary copy of the Studio executable. [UPDATE] starts that copy in updater mode. The copy receives the offered release, `installation.directory`, and `installation.programs`. The existing SYS-05 installer script for that tag is fetched and available before ordinary Studio exits. Ordinary Studio then exits. The copy waits until that Studio process has exited, then runs that already available script. Those scripts download and checksum-verify every selected release asset before replacing any installed program. The copy replaces the programs in `installation.directory` and, after success, starts the new Studio. `CURBPACK_VERSION` is the offered tag, not `latest`. `CURBPACK_INSTALL_DIR` is `installation.directory`. The programs replaced are `installation.programs`. If installation fails, the updater copy shows the failure text in locked decision 11, including when Studio can no longer start. If a program file was already replaced, the new tag is not written. The copy does not attempt to restore the installation. No extra permanent updater is installed. Automatic rollback and recovery from interrupted installations are out of scope. [Skip] hides the dialog's update action for the rest of this process and writes nothing. The installed tag and the notes stay. The next process shows the dialog again when a newer release is still offered. Workspaces, Packs, Claims, signatures, and the product repository stay untouched. CLI `curbcheck` never installs and never restarts Studio.
8. **Studio does not inspect release assets to decide to show the notes.** The notes are shown when a newer release is offered. A missing asset or a bad checksum refuses the replacement, and no installed program is replaced. If installation fails after replacement has started, the updater copy shows the failure text in locked decision 11 and does not write the new tag. A source-only release says so in its body. The sentence is `SOURCE_NOTE` in `publish.py`.
9. **[UPDATE] is the Studio install. CLI `curbcheck` never installs.** Studio does not aim an install at a checkout, the current working directory, or the product repository. A source start shows no [UPDATE]. A packaged binary whose path does not match `installation.directory` shows no [UPDATE]. SYS-05 still excludes a silent background install: the person chooses [UPDATE]. The install directory is `installation.directory`. After success, `installation.tag` is the tag that was installed.
10. **The user studio file gains `format_version` 1 for the installation block and the release fields.** A missing `format_version` is version 0. These stories add no Packs v2 field and no run-result field. The settings and the installation block are on `~/.curbpack/curbpack-studio.json`. `releases.include_prerelease` is the pre-release choice. `releases.check_for_updates` is the check setting, recorded in [REL-03](stories/done/REL-03-release-settings.md). A created file writes both as `true`. A file that omits either key still loads, and the omitted key means `true`. The product file cannot set them, and it cannot set `installation`. The current loader reads them until EP-22 exists. Tests of the check use a fixture response. They do not call live GitHub. `docs/arch/SYSTEM_REQUIREMENTS.md` is not edited by these stories. The declared network use is this one read, from an installed Studio or an installed standalone curbcheck. `docs/agile/future_cicd.md` is not in force and is not the spec.

    On 2026-12-19 the maintainer decided the update dialog. When a newer release is found, the dialog shows two checkboxes, so the person can turn `check_for_updates` and `include_prerelease` on or off. The checkbox labels are for the customer. The labels are `Look for new releases when Studio starts` and `Include pre-releases`. Unchecking the first writes `releases.check_for_updates` `false` and shows: `Studio will stop looking for new releases. To look again later, open ~/.curbpack/curbpack-studio.json and set check_for_updates to true.` [UPDATE] and [Skip] stay on that dialog. A later installed start with that value `false` makes no GitHub request and shows no update dialog. The same `false` stops standalone `curbcheck` from asking. Checking the box again in the same dialog writes `true`. [UPDATE] still installs only after the person chooses it. SYS-05 still excludes a silent background install.

## What is already true

Studio and curbcheck share one version constant. `common/version.py` sets `TOOL_VERSION` to `0.0.1a`. A Check run records that string as `tool_version`. The `commit` on the same result is the product repository under check. It is not the Curbpack release that built the tool.

The installer resolves one tag and downloads the binaries and `SHA256SUMS` for that tag. Unix defaults the destination to `~/.local/bin`. Windows defaults it to `%LOCALAPPDATA%\Programs\Curbpack`. The installer replaces the selected program files in that directory and does not walk a tree. A successful install writes `format_version` 1 and `installation` into the user file and preserves existing user settings. `scripts/bin/curbcheck` is the source wrapper in a checkout. Pointing `CURBPACK_INSTALL_DIR` at that checkout by hand can replace a file of the same name. This epic never sets that variable to a checkout, the current working directory, or the product repository.

A packaged Studio is one file. Started under a checker command name, that file runs curbcheck. Started under Studio's name, it serves the local UI. A checkout started with `make start` is source.

Release notes on GitHub are the notes `publish.py` generates. They are not a separate changelog.

## Stories

The Given/When/Then blocks record the decisions above. REL-03 is DONE. REL-01 is DONE. REL-02 is DONE.

| Order | Story | Depends on |
| --- | --- | --- |
| 1 | [REL-03](stories/done/REL-03-release-settings.md) — the user file holds `installation` and `releases.check_for_updates` and `releases.include_prerelease` | (10) |
| 2 | [REL-01](stories/REL-01-show-next-release.md) — show the installed tag, and the notes when a newer release is offered | REL-03, (2), (3), (4), (5), (6), (10) |
| 3 | [REL-02](stories/REL-02-upgrade-installed.md) — dialog: an update is available, its release notes, two setting checkboxes, [UPDATE] or [Skip] | REL-01, plus (7), (8), (9), (10) |

## Acceptance

REL-01, observable:

- A packaged Studio whose directory matches `installation.directory`, and whose `installation.published_at` is not earlier than the fixture release's `published_at`, shows `installation.tag` and no newer release.
- The same installed start, when the fixture release's `published_at` is later, shows the installed tag, that release tag, and the fixture body.
- The same installed start, when the fixture release's `published_at` is earlier than `installation.published_at`, does not offer that release as an update.
- An invalid `installation.published_at`, or a missing or invalid fixture `published_at`, offers no update.
- `make start` shows a source checkout and its commit, makes no request, shows no [UPDATE], and names no install directory.
- A packaged start whose directory does not match `installation.directory`, whose user file has no `installation` block, or whose `installation` block lacks `tag`, `published_at`, `directory`, or `programs`, shows that this run is not an installed release, makes no request, and shows no [UPDATE].
- A failed fixture read on an installed start still starts Studio, and the page says the check did not complete.
- The packaged Studio file started under a checker command name, such as `curbcheck-exist`, makes no request. An installed standalone `curbcheck` prints the warning when a newer release is offered, never installs, and otherwise makes no request. When `releases.check_for_updates` is `false`, that curbcheck makes no request. A curbcheck that is not installed makes no request.
- The product repository is unchanged.

REL-02, observable:

- An installed start with a newer release shows a dialog. The dialog says an update is available, shows that update's release notes, offers the two setting checkboxes, and offers [UPDATE] and [Skip].
- [UPDATE] starts a temporary copy of the Studio executable in updater mode. The SYS-05 installer script for the offered tag is fetched and available before ordinary Studio exits. That copy waits until ordinary Studio has exited, runs that script with the explicit offered tag, installs that release into `installation.directory`, writes `installation.tag` and `installation.published_at` only after success, and starts the new Studio. All selected release assets are downloaded and checksum-verified before any installed program is replaced. If installation fails, the updater copy shows the failure text in locked decision 11, including when Studio can no longer start, and does not write the new tag. No extra permanent updater is installed. CLI `curbcheck` never installs.
- Unchecking `Look for new releases when Studio starts` writes `releases.check_for_updates` `false` and shows the sentence in decision (10). [UPDATE] and [Skip] stay on that dialog. A later installed start with that value makes no request and shows no update dialog.
- Changing `Include pre-releases` writes `releases.include_prerelease` and checks again with that setting. A newer allowed release shows that release's notes. No newer allowed release offers [OK]. A failed recheck says the release check did not complete and does not keep offering a release the new setting no longer allows.
- [Skip] hides the update action for the rest of the process. The installed tag and the notes stay. Nothing is written. The next process shows the dialog again when a newer release is still offered.
- A source checkout, and a packaged start that is not an installed release, shows no [UPDATE] and does not download.
- The notes are shown when a newer release is offered. Studio does not fetch `SHA256SUMS` to decide to show them.
- The workspace is unchanged.

## Out of scope

A changelog format. Code signing and a separate security branch. Automatic rollback, a transaction log, recovery after a power loss, and a custom recovery system. An extra permanent updater. Velopack, tufup, and a directory-swap updater. Phone-home from a source checkout, from a checker command, from a Check, or from Review. An installed standalone `curbcheck` may ask at program start, as decision (2) says. A token, a proxy setting, or a choice of repository. Background updates, or a timer. CLI `curbcheck` installing a release. Offering an older release as an update. Unchecking `Look for new releases when Studio starts` is the persistent off switch in decision (10); editing the user file turns it back on. Choosing an install directory other than `installation.directory`. `curbpack-install.txt`. Package-manager packages, a GUI install wizard, publishing a release, or editing `TOOL_VERSION`. Writing the notice into a Pack, a run result, or the product repository. [EP-15 Update Pack](../15-update-pack/EPIC.md), which is about Pack contents. [EP-02](../02-modularize-studio/EPIC.md).
