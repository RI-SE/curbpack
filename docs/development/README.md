# Developing Curbpack

This guide is for people changing Curbpack Studio and curbcheck in this repository. Product teams using Studio on their own repository start with [Install](../user-guides/install.md) and [Using Studio in a product repository](../user-guides/developers.md).

## Run from a checkout

Run these commands from the repository root. Studio's Python dependency is `cryptography`, listed in `requirements.txt`.

macOS or Linux:

```sh
python3 -m pip install -r requirements.txt
make start
```

Windows:

```powershell
python -m pip install -r requirements.txt
python -m app
```

`make start` runs `python3 -m app`, or `python -m app` on Windows. Open the URL printed at startup, usually `http://127.0.0.1:8770`. `make stop` stops the process listening on port 8770.

A checkout and a frozen app both use `~/curbpack-studio/workspace`. For a disposable Studio workspace:

```sh
python3 -m app --workspace /absolute/path/to/disposable-workspace
```

Product data paths come from the chosen product repository's `curbpack.json`. See [Workspace configuration](../reference/workspace.md).

The cover shows Pack Editor, Discovery & Claims, and Verification Workflow. `/claims`, `/scaffold`, and `/requirement` are not linked from that cover. A GET opens each of those pages. POST `/prepare` builds a sample workspace and does not select the Pack for a product repository. A GET of `/prepare` is Unknown page.

## Run curbcheck from source

The checkout's command is `scripts/bin/curbcheck`. It takes the same arguments as the packaged binary:

```sh
scripts/bin/curbcheck --repo /path/to/product-repo -j
```

It reads the product's `curbpack.json` directory fields. `--packs` and `--requirements` take comma-separated id lists for one run. JSON output requires `-j` or `-o`; otherwise the result is printed on stdout. See [curbcheck](../reference/curbcheck-cli.md) for arguments, output, and exit codes.

## Development cycle

Run these commands from the repository root. `make feature` and `make pr` both refuse a dirty tree. `make help` lists every target.

```sh
make feature add_x_field
# read, change, and commit on that branch
make test
make quality-diff
make pr
```

1. **Start the branch.** `make feature add_x_field` fetches origin, checks out the default branch, rebases it onto origin, and switches to `<user>/add_x_field`. The user is the first non-empty of `USER` and `USERNAME`. A name that already exists is left as it is. The steps are in [Testing during development](testing.md#open-a-pull-request).
2. **Read the contract for the area you touch.** The table below is the map. Do not add a second specification in the change.
3. **Change and commit locally.** [CONTRIBUTING](../../CONTRIBUTING.md) says what a change needs. Approved story work follows [the story workflow](../../.cursor/skills/story-workflow/SKILL.md); stories live in [Agile](../agile/README.md). A verified story step is a red test commit and a later green commit. Engineering rules are [policies/](../../policies).
4. **Check while the work is open.** `make test` is the Studio suite. `make test-curbcheck` is the separate curbcheck run against a fresh product clone; a green Studio run is not that pass. `make quality-diff` compares the uncommitted Python with `HEAD` and counts measures that grew (`worse`) or shrank (`improved`).
5. **Open the pull request.** `make pr` fetches origin. If the default branch has commits that are not in this branch, it lists them and stops so you can rebase first. It then runs `make test` and `make quality-check`, prints the health comparison against the merge-base, and asks before it pushes. Enter, or any answer other than `y` or `yes`, leaves the branch unpushed. `y` pushes with `git push -u origin HEAD`, checks out the local default branch, and ends by printing the GitHub compare URL with the title and body filled in. It does not call `gh`. A worsening is `[NOTE]`. It does not stop the command. `[FAIL]` does. `make cicd` is the native package and installer gate. It is not part of `make pr`.
6. **Start the next change** with `make feature` again. You are already on the default branch.

[Testing during development](testing.md) has the gate details, the curbcheck verification run, and the installer checks. Formal curbcheck procedures are in [Testing curbcheck](../testing/README.md).

### What `make` runs

| Command | What it does |
| --- | --- |
| `make start` / `make stop` | Start Studio, or stop the process on port 8770. |
| `make test` | Studio functional tests under `tests/`. |
| `make test-curbcheck` | curbcheck against the pinned product clone. |
| `make quality-check` | Static analysis in `.venv-quality`. |
| `make quality-diff` | Python health of the working tree against `HEAD`. |
| `make feature <name>` | Update the default branch, then switch to `<user>/<name>`. |
| `make pr` | The cycle's gate, then ask before push and print the pull-request URL. |
| `make cicd` | Studio tests, installer tests and packaging, and both native builds with smoke tests. |
| `make test-installers` | Unix installer tests only. |
| `make package-studio` / `make package-curbcheck` | Build and smoke-test that program. `make package` runs both. |
| `make package-installers` | Package the installer scripts and checksums. |

### Where to read before editing

| Question | Read |
| --- | --- |
| How a change gets in | [CONTRIBUTING](../../CONTRIBUTING.md) |
| System contract | [Architecture](../arch/ARCHITECTURE.md), indexed by [Architecture documents](../arch/README.md) |
| Subsystem contract | `requirements/ARCHITECTURE.md`, `claims/ARCHITECTURE.md`, `checks/ARCHITECTURE.md`, `compile/ARCHITECTURE.md`, `review/ARCHITECTURE.md` |
| What an ordinary change may not rewrite | [Architecture policy](../../policies/architecture.md) and [working rules](../../policies/working-rules.md) |
| How a saved JSON document is loaded, converted, and written | [Serialized data policy](../../policies/serialized-data.md) |
| Pack, Requirement, Claim, signature, and result fields | [Packs v2](../reference/packs2.md) |
| Paths, selection, and where files live | [Workspace](../reference/workspace.md) and [Configuration](../reference/configuration.md) |
| Check command, exit codes, and `pass` beside `binding` | [curbcheck](../reference/curbcheck-cli.md) |
| A program curbcheck starts for one product | [Write a Check program](write-a-check.md). The product-team steps are [Extra Checks](../user-guides/extra-checks.md). |
| Stories and open decisions | [Agile](../agile/README.md) and [docs/agile/DECISIONS.md](../agile/DECISIONS.md) |
| Test evidence | [Testing policy](../../policies/testing.md) and [Testing during development](testing.md) |

## Build the programs

On Linux x64, macOS ARM64 or Windows x64:

```sh
make package-curbcheck
make package-studio
```

Each command builds and smoke-tests only its own program, using a separate script under `scripts/build/` and output directory under `dist/`. `make package` runs both. The CI jobs and platform matrices are separate too. See [Install](../user-guides/install.md) for released artifacts and checksum commands; build support does not mean a binary has already been published.

`python3 scripts/build/package_installers.py` packages four standalone installer scripts under `dist/installers/`, with `SHA256SUMS`. The Studio installers select both programs; the curbcheck installers select only the checker. The shared implementations are `scripts/install/unix.sh` and `scripts/install/windows.ps1`; packaging adds a fixed program selection to each standalone script, so installed users do not need these source files. The independent installer CI job tests and uploads those exact scripts. Release publishing reuses the tested scripts alongside the binaries. See [Install](../user-guides/install.md) for installer commands and the manual alternative.

## Product CI integration

The root [`action.yml`](../../action.yml) provides `uses: RI-SE/curbpack@<release-tag>` for GitHub Actions. It downloads the released checker, verifies its checksum, runs it against the product checkout, and retains the JSON result even when Checks fail. Its shell script is [`scripts/ci/curbcheck-action.sh`](../../scripts/ci/curbcheck-action.sh). Product workflow examples for GitHub, GitLab and Jenkins are in [CI/CD](../user-guides/ci-cd.md).

`curbcheck` supplies Check outcomes and a process exit status. The product team's own policies determine how those outcomes affect release decisions, approvals and publishing. Curbpack does not prescribe or execute the product's release process. The legacy Action's `prepare-release` step generated review material; it is not part of this Action. This repository's release workflow publishes Curbpack itself and is separate from any product release process.

## Maintainer notes

| Document | Purpose |
| --- | --- |
| [Official XML sources](xml-sources.md) | Obtain, refresh, and verify the pinned CRA and NIS2 Formex XML. |
| [Adding a regulation adapter](regulation-adapter.md) | Where an adapter lives, and how a text fixture differs from a Formex package. One page per adapter is linked from there. |
| [adapter-studio](../../adapter-studio/README.md) | Experimental research view of one adapter extraction. Not Studio, and not a release tool. |
