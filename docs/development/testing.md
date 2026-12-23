# Testing Curbpack during development

This page describes testing while developing Studio and curbcheck. Formal curbcheck procedures, traceability, and test records are in [Testing curbcheck](../testing/README.md). Test coverage and acceptance evidence follow the [Testing policy](../../policies/testing.md).

## During development

From the repository root, run the Studio functional suite:

```sh
make test
```

This discovers the Python tests under `tests/` through `scripts/ci/checks/tests.py`. It does not clone the reference product or run the separate `tests/check/` verification tree. While a story is in progress, run only that story's new or locked unittest module. Run `make test` once after the last story step, before the story is marked DONE.

## Before completing a change

Run the checks required by the affected story and subsystem. Run the PR pipeline's checks and native packaging locally with:

```sh
make cicd
```

This runs the Studio suite, Unix installer tests, installer packaging, and both native program builds with their real binary smoke tests. It stops with a nonzero exit status if any step fails. `ONLY` does not reduce this gate. Install the build dependencies first:

```sh
python3 -m pip install -r requirements-dev.txt pyinstaller
```

The Python interpreter must be the one used by Make (`.venv/bin/python` when available, or set `PYTHON`). Build outputs go to `dist/`. Native builds target the current host: macOS ARM64 or Linux x64. Cross-platform builds and native Windows PowerShell installer tests still require the corresponding CI runners; artifact upload remains in GitHub Actions. `make cicd` does not publish a release.

For a focused rerun, use `make test`, `make test-installers`, `make package-installers`, `make package-studio`, or `make package-curbcheck`. The PR workflow uses these same targets.

## Open a pull request

From a clean branch that is not the default branch:

```sh
make pr
```

This fetches origin first. If the default branch has commits that are not in this branch, it lists those commits and stops before the tests. The same check runs again after the suite, before the question. It then runs `make test` and `make quality-check`. Each line ends with `[PASS]` or `[FAIL]`, and the quality-check summary is repeated on that line. It then compares Python health on this branch with the merge-base of the remote default branch. A line that grew in size, complexity, nesting, or cloned lines is counted as `worse`. That comparison is printed in full. A worsening is `[NOTE]`. It does not stop the command. `[FAIL]` stops before any push.

When both gates pass, the command prints the summary and asks whether to push. Enter, or any answer other than `y` or `yes`, stops before push. `y` pushes the branch with `git push -u origin HEAD`, checks out the local default branch, and ends by printing the GitHub compare URL, with the title and body filled in. It does not call `gh`. A run without a terminal does not push. Native packaging remains `make cicd`. It is not part of `make pr`.

Start the next change from that default branch:

```sh
make feature add_x_field
```

The tree must be clean. The command fetches origin, checks out the default branch, rebases it onto origin, and switches to `<user>/add_x_field`. The user is the first non-empty of `USER` and `USERNAME`. A name that already exists is left as it is.

Record the commands and actual results, including failures, skips, and manual steps not executed. Approved story work also requires the review and verification steps in [the story workflow](../../.cursor/skills/story-workflow/SKILL.md).

For changes affecting curbcheck, also run its verification below. The Studio suite and curbcheck verification are separate; passing one does not establish that the other passed.

## Verify curbcheck during development

For a working tree with local changes:

```sh
DEVELOPER_MODE=TRUE make test-curbcheck
```

This starts a verification run, prepares R1 in the pinned reference product, runs the seven carried Checks, and reports the catalogue. It deletes and recreates this checkout's `tmp/`, clones the public HTTPS URL in `tests/cyberready-test-product.pin`, and writes `tmp/verification-run.sh`. Developer mode uses the current Studio working tree and records HEAD; it does not make those local changes part of the recorded commit.

The runner reads Packs and Claims from the clone's `external_test/curbpack/` fixture and copies them into the product's configured directories. Manual and outside catalogue rows are not passing automated evidence.

## Verify the installers

The [SYS-05](../agile/epics/done/01-pack-editor/stories/done/SYS-05-simple-installation.md) installer tests use temporary directories and fixture downloads:

```sh
python3 -m unittest tests.test_installers tests.test_release_publish
python3 scripts/build/package_installers.py
```

This verifies Studio-with-checker and checker-only selection, stable names, checksum failures, preservation of existing programs, version selection, repeat installation, Linux libc rejection, and the packaged installer/checksum artifacts. It does not establish native Windows behavior or publication of a release.

On a Windows CI agent, run the PowerShell scenarios too:

```powershell
powershell -NoProfile -File tests/installers-windows.ps1
```

Downloads and installation directories are fixtures. The native Windows PATH check saves and restores the agent's user and process PATH in `finally`; on a non-Windows runtime it explicitly reports that check as not run. The installer CI job runs the Unix fixture tests and the native Windows scenarios independently of the program build jobs.

Before calling a platform supported, verify a published release on that platform: follow the user installation command, start Studio, run `curbcheck --help`, and check the commands remain discoverable from a new terminal. Record the release tag, OS, architecture and actual result. Fixture success, an emulated Linux-container run and a native published-release check are distinct evidence.

## Run verification from a clean revision

For verification tied to the recorded Studio commit, tracked files must match HEAD. Untracked files may remain. From the repository root:

```sh
make start-verification-run
source tmp/verification-run.sh
```

The start command asks before replacing an existing `tmp/`. For non-interactive use, `CONFIRM_TMP_WIPE=1 make start-verification-run` confirms its deletion. Sourcing the generated file verifies the run configuration and recreates the disposable product clone at the pin. Follow [Test setup](../testing/procedures/README.md) for preparation and execution.

For the scripted carried verification from a clean revision:

```sh
DEVELOPER_MODE=FALSE make test-curbcheck
```

The explicit value overrides developer mode retained in an earlier run file. This target starts its own run and recreates `tmp/`; it does not require the manual setup above first. The product pin is in `tests/cyberready-test-product.pin`. Changing that pin is a separate maintainer decision.
