# curbcheck

`curbcheck` evaluates the Claims in a product repository. The process exit code is the result a person or a CI job uses. Stdout is the text summary. JSON is written only when requested with `-j`/`--json` or `-o`/`--out`. Path locations are the string fields in the product's `curbpack.json` ([workspace.md](workspace.md) §2). The Check page in Curbpack Studio calls the same runner.

There is one repository command. It does not scan, init, heal, export, attest, or prepare a release. Pack choice lives in `curbpack.json`. The question a Check asks lives in that Claim's `checks[]`. The data contract is [Packs v2](packs2.md) §2.3–§2.5 and §4. The run-result JSON contract is [Outputs — Run result](outputs.md#run-result). This page is how you start the program and how you read what it prints.

A source checkout and a packaged binary take the same arguments. Skip is the `--skip` flag; the Check page has no skip control. Created-file defaults for a new `curbpack.json` come from `curbcheck --defaults` and the same Python function Studio calls.

## Start

The command is `curbcheck`. In a source checkout that is `scripts/bin/curbcheck`, which starts the checks module. A packaged build is the `curbcheck-<host>` file from `make package-curbcheck`. Both take the same arguments.

```bash
curbcheck --repo /path/to/product
```

When the current directory contains `curbpack.json`, the repository argument can be omitted:

```bash
curbcheck
```

That reads `<repo>/curbpack.json` and uses its `packs_dir`, `claims_dir`, and `results_dir`. Packs load from `<packs_dir>/<pack-id>/<pack-version>/pack.json`. Claims load from `<claims_dir>/*.json`. With neither `-j` nor `-o`, stdout is the summary and no run-result file is written.

```bash
curbcheck --defaults
```

prints the created-file `curbpack.json` object and exits 0. No repository is required.

`-j` / `--json` also writes `{results_dir}/run-result_<YYYYMMDDTHHMMSSZ>.json`. `-o PATH` / `--out PATH` also writes that JSON object to `PATH`. `--packs` and `--requirements` are optional comma-separated **id** lists of what this run checks, not directories.

`make package-curbcheck` builds and smoke-tests the checker alone on the matching host. `make package-studio` builds Studio separately; `make package` runs both. Each package has its own output directory and `SHA256SUMS`:

| Host | File |
| --- | --- |
| macOS ARM64 | `dist/curbcheck/curbcheck-macos-arm64` |
| Windows x64 | `dist/curbcheck/curbcheck-windows-x64.exe` |
| Linux x64 | `dist/curbcheck/curbcheck-linux-x64` |

Run that file with the same arguments. Git is the `git` already on the machine. The Studio application file is a different program and does not contain the check tools.

`-h` prints the flags. The usage line names whatever file started the process. There is no `--version` flag. The build string is `tool_version` inside the result. In this tree that string is `0.0.1a`, from `common/version.py`.

## Arguments

| Flag | Required | Meaning |
| --- | --- | --- |
| `--defaults` | no | Print the created-file `curbpack.json` object on stdout and exit 0. No repository. No run-result file. |
| `--repo` | when `./curbpack.json` is absent | Product repository. The process reads `<repo>/curbpack.json`. |
| `--packs` | no | Comma-separated pack ids for this run. Default: the `packs` array in `curbpack.json`. Pack files still load under that file's `packs_dir`. A value that contains `/` or `\` exits 2. |
| `--requirements` | no | Comma-separated requirement ids for this run. Default: the file's `requirements` / `exclude_requirements` selection. Claim files still load under `claims_dir`. A value that contains `/` or `\` exits 2. |
| `-j` / `--json` | no | Also write `{results_dir}/run-result_<YYYYMMDDTHHMMSSZ>.json`. New file per run. |
| `-o` / `--out PATH` | no | Also write the run-result JSON object to `PATH` (relative or absolute). Parent directories are created. |
| `--skip` | no | `claim-id=reason`. Repeat the flag to skip more than one Claim. See [Skip](#skip). |
| `--add-check DESCRIPTOR` | no | Validate and write `check_configs/<id>.json` in `--repo` and list it in `curbpack.json` `check_configs`. No Check runs. Exit 0 on success, 1 on rejection with a message on stderr. See [Extra Check descriptions](#extra-check-descriptions). |

`--repo` is a path. `--packs` and `--requirements` are id lists. `--repo` is required when the current directory has no `curbpack.json`. `--skip` without an `=` exits 2 and writes nothing:

```text
skip needs claim-id=reason, got 'nope'
```

There is no global `--as-of`, `--heal`, or `--diff`. `git_fresh` carries its own `as_of` inside the Claim. Stdout is always the text summary. JSON is opt-in with `-j` and/or `-o`.

## What the run reads

`curbpack.json` sits at the repository root. The runner validates the required workspace.md §2.2 fields (`packs`, `search_hints`, `packs_dir`, `claims_dir`, `results_dir`, `reports_dir`, `namespace_base`) plus optional `requirements` or `exclude_requirements`. The single key `curbpack` is rejected. It uses `packs` together with either `requirements` or `exclude_requirements` to decide which Requirements are in scope, unless `--packs` / `--requirements` overlay that selection for this run without writing the file. A valid `search_hints` block stays in the file; the run does not walk its globs or discovery sources. The key `hunt` is rejected, and no result is written.

`packs` is a list of pack ids. Use either `requirements` (only these ids) or `exclude_requirements` (every Requirement in the selected packs, minus these ids). A file that sets both stops before a result is written. An id in `requirements` that is not in the loaded packs stops the same way.

```json
{
  "packs": ["house-policy", "cra-baseline"],
  "search_hints": { "sources": [{ "source": "documents" }, { "source": "git" }] },
  "packs_dir": "curbpack/packs",
  "claims_dir": "curbpack/claims",
  "results_dir": ".curbpack",
  "reports_dir": "curbpack/reports",
  "namespace_base": "RISE"
}
```

For each selected pack id, the runner loads `<packs_dir>/<id>/<pack-version>/pack.json` and the Requirement JSON files beside it (every `*.json` in that version directory except `pack.json`). The result records that pack's `id`, the `version` string from `pack.json`, and a digest of the pack directory. It does not fetch a newer pack, and it does not read `CURBPACK_PACKS_DIR` or `.curbpack.json`.

Claims are the `*.json` files directly inside `claims_dir`, in filename order. Files in subdirectories are not loaded. Each file is one Claim, in the shape in Packs v2 §2.4. A Claim whose `checks` array is empty is omitted: it is a saved proposal, and it adds no row. A Claim whose `requirement_id` is outside the selection is omitted; selected Claims still run. A Requirement that has no executed Claim adds no row either. The runner does not invent one.

The runner does not read `discovery_hints`, `note`, the Requirement's `remediation_hint`, or the Claim `description` to decide pass or fail. A Check tool may return its own optional `remediation_hint` on a failure. The runner copies that string onto the Check result and does not use it to choose status, binding, or whether the Check runs. A missing or invalid Claim signature is not turned into a failed Check. Signing and the review report are later steps.

## What the run prints

Stdout is always the text summary, including when no JSON file is written. Claim status is padded to seven characters. A row that carries `binding` prints that word on the same line. `stale` then prints the recorded Requirement digest and the digest of the Requirement this run loaded. `missing` prints the unresolved namespace, pack id, and requirement id. The process exit code stays the Check result. Each configured Check follows, indented, with its zero-based index. A `detail` is appended after an em dash when that Check has one. A `wrote {path}` line is printed only for each JSON file this run actually wrote.

A passing Claim whose Requirement matches, with `-o /path/to/run.json`:

```text
wrote /path/to/run.json
claims 1 exit 0
pass    HOUSE-SECURITY-MD binding match
  pass    [0] exist
  pass    [1] contents
```

A passing Check whose Requirement digest has changed:

```text
claims 1 exit 0
pass    HOUSE-SECURITY-MD binding stale
  requirement <recorded digest> actual <loaded digest>
  pass    [0] exist
```

A Claim whose file exists and whose content probes do not:

```text
wrote /path/to/run.json
claims 1 exit 1
fail    HOUSE-SECURITY-MD binding match
  pass    [0] exist
  fail    [1] contents — SECURITY.md is 17 bytes, not >= 80; SECURITY.md has 3 words, not >= 20
```

`claims` is the number of rows in the result: Claims that had at least one Check. It is not a count of every file under `claims/`.

When the repository is a Git checkout with a commit and `git status --porcelain` is non-empty, one extra line is printed:

```text
worktree dirty: this result is not verification of that commit's exact content
```

The snapshot is taken before any JSON file is written. A dirty tree can still exit 0 when every executed Check passed. A later run records `dirty` again if Git sees a result file, or any other change, inside the repository.

## The result file

The JSON structure, complete field descriptions, digest and status rules, and an observed output example are defined in [Outputs — Run result](outputs.md#run-result).

When `-j` or `-o` is set, a finished run writes that object, including a run that exits 1 because a Check failed or was skipped, and including a run whose `claims` array is empty. Without those flags, no result file is written. The exit code is not a JSON field.

## Exit codes

| Code | When |
| --- | --- |
| 0 | At least one Check ran, and every Claim row and every Check is `pass`. A dirty worktree does not change this. |
| 1 | A Check failed or was skipped, or no Check ran. Also the process status when the run stops with an exception before writing. The summary line then shows `exit 1`, or the exception text is the whole error. |
| 2 | The arguments could not be parsed, a `--skip` value has no `=`, or `--packs` / `--requirements` contains `/` or `\\`. Nothing is written. |

Exit 0 is the repository gate. A Check tool's own process often exits 0 even when its JSON says `fail`; that code belongs to the tool, and CI should use the repository command.

## Skip

```bash
curbcheck --repo /path/to/product \
  -o /path/to/run.json \
  --skip HOUSE-SECURITY-MD='not this build'
```

The Claim is not executed. Every configured Check on that Claim is `skipped`, and each `detail` is the reason with surrounding whitespace removed. The Claim status is `skipped`. The process exits 1:

```text
wrote /path/to/run.json
claims 1 exit 1
skipped HOUSE-SECURITY-MD
  skipped [0] exist — not this build
  skipped [1] contents — not this build
```

Repeat `--skip` for another Claim. The same id twice keeps the last reason. The reason may contain `=`; the split is on the first one. An id that is not an executed Claim in this run is ignored, and the other Claims still run. A reason that is empty or only whitespace stops the run, writes nothing, and exits 1:

```text
claim HOUSE-SECURITY-MD: field detail: expected a reason for skipped
```

Skip is per Claim, not per Check index. It does not delete the Claim file and it does not hide a missing path inside a Check that still runs.

## Which Checks run

`checks/available_checks.json` is the registry this installation ships: Check id, command name, and args schema. A row may also carry `remediation_hint`. The product repository may also list extra Check description files in `curbpack.json` `check_configs` ([Extra Check descriptions](#extra-check-descriptions)). The runner reads the shipped registry and then those files. It validates each `checks[]` entry against the args schema of its id, then starts the command. One Claim may list several Checks, including the same id with different arguments. A failure on one Check does not stop the later Checks in that Claim, or the later Claims.

Paths in args are relative to `--repo`. An absolute path, or a path that contains a `..` segment, fails that Check before a tool starts. A symlink that resolves outside the repository fails that Check; the outside bytes are not read and do not appear in `detail`.

| Check id | Command | In this build |
| --- | --- | --- |
| `exist` | `curbcheck-exist` | Runs |
| `contents` | `curbcheck-contents` | Runs |
| `git_fresh` | `curbcheck-git` | Runs |
| `git_author` | `curbcheck-git` | Runs |
| `git_signed` | `curbcheck-git` | Runs |
| `git_signer` | `curbcheck-git` | Runs |
| `dep_ban` | `curbcheck-node` | Node: inspects root `package.json` dependency maps for an exact banned version string. |
| `npm_dep_ban` | `curbcheck-node` | Registry alias id of `dep_ban`. |
| `manifest_dep_ban` | `curbcheck-node` | Registry alias id of `dep_ban`. |
| `fresh` | `curbcheck-fresh` | Registered so a discovery form can save it. Not a Packs v2 §4 id. The command is not installed, so the Check fails. |
| `owned` | `curbcheck-owned` | Registered so a discovery form can save it. Not a Packs v2 §4 id. The command is not installed, so the Check fails. |

An id that is not in the registry fails that Check with a detail that names the unknown type. The result file is still written. A missing command is recorded as `fail` with a detail such as `check tool 'curbcheck-node' is unavailable`. The next Check still runs. None of these are `skipped`, and none of them are `pass`.

`file_present` is not a Check id.

### `exist`

Every entry in `paths` must be a file. The bytes are not read. Anything that is not a file fails the Check, and `detail` says that path is absent (`SECURITY.md is absent`). Several paths are joined with `; `.

```json
{ "check": "exist", "args": { "paths": ["SECURITY.md"] } }
```

`paths` is required and must contain at least one non-empty string. A single `path` field is the wrong shape for `exist`.

### `contents`

The same files, then the probes. `path` is one file. `paths` is the same probes on each file. Exactly one of those two shapes, plus `probes` with at least one probe.

A missing file fails the Check and the detail says the file is absent. Probes are not reported for a file that is absent. When every file is present, each probe runs, and the failures are joined with `; `.

| Probe `kind` | Other fields | Passes when |
| --- | --- | --- |
| `size` | `bytes` (integer), `op` | The file's length compared with `bytes`. `op` is `>`, `>=`, `<`, or `<=`. |
| `words` | `n` (integer), `op` | The whitespace-separated word count, same operators. |
| `headers` | `headers` (one or more strings) | Each string occurs as a literal substring. The first missing header is named. This is not a regular expression. |
| `token` | — | The text contains the repository directory name, a `name` from `package.json`, or a `module` line from `go.mod`. |
| `pattern` | `pattern` | The regular expression matches nothing in the file. A match fails the Check: the pattern is forbidden text. An invalid expression fails the Check and names the expression error. |
| `placeholder` | — | None of this build's placeholder patterns match. |

The placeholder patterns in this build, from `checks/filecheck.py`, are case-insensitive: the words `lorem ipsum`, `TODO`, `TBD`, `FIXME`, and `placeholder`, and the text `<placeholder>`.

```json
{
  "check": "contents",
  "args": {
    "path": "SECURITY.md",
    "probes": [
      { "kind": "size", "bytes": 80, "op": ">=" },
      { "kind": "words", "n": 20, "op": ">=" },
      { "kind": "headers", "headers": ["# Security"] }
    ]
  }
}
```

A size miss reads `SECURITY.md is 17 bytes, not >= 80`. A word miss reads `SECURITY.md has 3 words, not >= 20`. A header miss reads `SECURITY.md is missing header '## Identified Risks'`. A forbidden match reads `SECURITY.md matches forbidden pattern 'SECRET'`. A placeholder reads `SECURITY.md contains placeholder text 'TODO'`.

### `git_fresh` and `git_author`

Both ids are subcommands of `curbcheck-git`. Each has its own args and its own result. The relevant commit is the last commit reachable from HEAD that changes `path`. History is not followed across a rename. The run-level `commit` stays HEAD. These Checks do not add a field of their own; on failure, `detail` names the cause and, when a commit was found, that commit id.

The path must be a regular file or a symlink, tracked, and the same blob as HEAD. A missing path, an untracked path, or a worktree entry that differs from HEAD fails that Check even when other files are clean. The run-level dirty warning is separate: another dirty file can leave `worktree` as `dirty` while this path still passes.

All four Git Checks use `git` from `PATH`. If the binary is missing, the detail is `git is unavailable`. The child process drops `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE`, `GIT_OBJECT_DIRECTORY`, `GIT_ALTERNATE_OBJECT_DIRECTORIES`, `GIT_COMMON_DIR`, `GIT_NAMESPACE`, `GIT_GLOB_PATHSPECS`, and `GIT_NOGLOB_PATHSPECS`. It sets `GIT_LITERAL_PATHSPECS=1` to treat paths literally and `GIT_NO_REPLACE_OBJECTS=1` so Git ignores replace refs for all four Checks.

`git_fresh` asks how old that commit is, measured from `as_of`, not from the wall clock.

```json
{
  "check": "git_fresh",
  "args": {
    "path": "SECURITY.md",
    "max_age_days": 90,
    "as_of": "2026-10-23T06:00:00Z"
  }
}
```

`max_age_days` is an integer greater than or equal to 0. `as_of` is an RFC 3339 instant with a time and a `Z` or numeric offset (`2026-10-23T06:00:00Z`). A date alone is rejected. Age in whole days is `floor((as_of - committer_time) / 86400)`. The Check passes when that age is less than or equal to `max_age_days`. A committer time after `as_of` fails. A miss reads `SECURITY.md commit <id> is 12 days old, max 2`, or `SECURITY.md commit <id> is after as_of`.

`git_author` compares the author name and email on that commit. It does not verify a signature. Supply `name`, `email`, or both. Comparison is exact and case-sensitive.

```json
{
  "check": "git_author",
  "args": {
    "path": "SECURITY.md",
    "name": "Anna",
    "email": "anna@example.com"
  }
}
```

A mismatch reads `SECURITY.md author name 'Other' and email 'other@example.com'; commit <id>`, listing only the fields that were supplied and differed. An author record that is not UTF-8, or that Git did not return as three fields, fails with its own detail.

### `git_signed` and `git_signer`

Both check the last commit reachable from HEAD that changed `path`, without following renames, just like `git_fresh` and `git_author`. An absent or untracked path or one that differs from HEAD fails before signature verification. Each Check has its own result. Neither reads the Claim's `signed` block.

| Check id | Args |
| --- | --- |
| `git_signed` | `path`, plus exactly one of `allowed_signers` (a relative path) or `openpgp` with the value `repo` |
| `git_signer` | `path`, `signer`, plus that same one trust input |

The environment the child process gets, and the use of `git` from `PATH`, are the ones described above for all four Git Checks. `git_signed` passes only when Git reports a good signature (`%G?` = `G`) in the requested format. `git_signer` also requires `signer` to match Git's verified identity (`%GS`) exactly, including case and whitespace. This is the one principal Git reports for SSH, never the author or committer.

- `allowed_signers` selects SSH and requires Git 2.34 or later and `ssh-keygen`. Supply a repository-relative path with no `..` segment. It must resolve to a regular file inside the repository. The checker passes the resolved path as `gpg.ssh.allowedSignersFile` with `gpg.format=ssh`. It rejects escaping symlinks without reading or displaying the outside file. Packs v2 does not specify untracked or dirty trust files. This build requires a tracked file that matches HEAD. For a symlink, both the link and its target must be tracked and clean. A directory symlink in the supplied path fails the Check.
- `"openpgp": "repo"` selects the repository's OpenPGP Git configuration. An SSH signature cannot pass under this setting, even if the repository trusts the SSH key. Verification of actual OpenPGP signatures was not tested here because `gpg` is not installed.

**Trust the Git configuration before running these Checks.** Git reads its usual system, global and repository settings and inherits `GIT_CONFIG_*` overrides. The repository can choose the verifier Git runs through `gpg.ssh.program`, `gpg.program` or `gpg.openpgp.program`. Claim arguments do not select an executable. The checker adds no trust store and does not request keys itself, but it cannot prevent an OpenPGP verifier from fetching keys.

The checker does not sandbox the verifier or impose a subprocess timeout. [System requirements](../arch/SYSTEM_REQUIREMENTS.md) lists MUST-41 (untrusted command arguments), MUST-44 (resource limits) and MUST-45 (repository configuration that can run commands) as not implemented.

A `pass` has no `detail`. A `fail` names the commit id when found and distinguishes these causes:

- `missing signature`: the commit has no signature header.
- `rejected signature`: the signature format does not match, or Git cannot confirm a good signature, including a key not listed in the SSH trust file.
- `missing trust input`: the SSH file is absent, not a regular file, outside the repository or otherwise unusable as a clean tracked file; or the args do not name exactly one valid trust input. The args schema normally stops the second case before the tool runs.
- `git is unavailable`: the `git` binary is missing.
- `signer mismatch`: `git_signer` received an empty identity or one different from `signer`.
- `signer is not UTF-8`: `git_signer` could not decode the identity Git returned.

### `dep_ban`, `fresh`, and `owned`

`dep_ban`, `npm_dep_ban`, and `manifest_dep_ban` take `package` and `banned_versions` (one or more strings) and run as subcommands of `curbcheck-node` against root `package.json` — same shape as Git Checks on `curbcheck-git`. `fresh` takes `path` plus either `max_age_days` or `since_ref`. `owned` takes `path`, `bind_repo_token` set to `true`, and an optional `name` or `email`. `fresh` and `owned` are not installed, so a run records `fail` and the detail says the check tool is unavailable.

### Extra Check descriptions

**Only list descriptions you trust.** The author chooses `command`, which can name any program on the child's `PATH` (`checks/bin` first in a source checkout). curbcheck does not install anything, fetch a URL, or load Check code from the repository or Claim `args`. It does not block a launcher such as `npx` chosen by the repository author. The launcher can download and run code.

A listed Check runs in an empty temporary working directory with an absolute `--repo` path. Apart from the installation's own `checks/bin`, curbcheck refuses to start a program that resolves inside the product repository. That refusal or a failure to create the temporary directory gives the same `check tool '<command>' is unavailable` detail and `remediation_hint` as a missing program.

**Shipped registry.** `checks/available_checks.json` stays the list of Checks this installation ships. A row is `id`, `command`, and `args_schema`. A row may also carry `remediation_hint`, a non-empty string. The registry is read on every run, as well as the files listed in `check_configs`. A listed id never replaces a shipped id, and the product repository does not hold a second copy of the shipped rows. Lookup is the shipped registry first, then `check_configs` in order.

Of the shipped programs, only `curbcheck-exist` accepts an id it was not registered under. A new id that names another shipped program cannot pass. A separately installed program must support the new id and the command interface below.

**One description file.** One JSON file describes one Check. A version 1 file has exactly these five keys:

| Key | Meaning |
| --- | --- |
| `format_version` | Required. The integer `1`. A missing version, or any other value, is not this format. |
| `id` | A lowercase letter, then lowercase letters, digits, or `_`. |
| `command` | One executable name: the first character is a letter or digit, and the rest are letters, digits, `.`, `_`, `+`, or `-`. No directory separator, no whitespace, no shell syntax. |
| `args_schema` | A JSON object describing that Check's `args` in the JSON Schema subset below. |
| `remediation_hint` | A non-empty string. What to install when `command` cannot be started. A URL belongs in this text. |

**Argument validation.** Every schema, including each nested schema, must be an object. All applicable constraints must hold together, even alongside `oneOf` or `const`. Type-specific constraints apply to values of that kind even when `type` is omitted.

- `type` must be one of `object`, `array`, `string`, `boolean`, `integer`, `number`, or `null`. Other values, including arrays of types, are rejected. `integer` accepts integers only; `number` also accepts floating-point values. Neither accepts booleans.
- `const` compares the value with the supplied JSON value using Python equality (`true` equals `1` and `false` equals `0`). `oneOf` must be a non-empty array of schemas; exactly one must match.
- Objects: `properties` maps names to schemas for fields that are present. `required` is an array of field names that must be present. `additionalProperties` must be boolean: `false` rejects unlisted fields; `true` or omission allows them.
- Arrays: `items` is one schema applied to every item. `minItems` is a non-negative integer giving the minimum count.
- Strings: `minLength` is a non-negative integer giving the minimum character count. `format` must be a string. Only `date-time` is checked (an RFC 3339 instant); other format names are ignored.
- Numbers: `minimum` is an inclusive lower bound, integer or floating-point.

All other keywords, including `enum`, `pattern`, and `$ref`, are ignored.

```json
{
  "format_version": 1,
  "id": "docs_exist",
  "command": "curbcheck-exist",
  "args_schema": {
    "type": "object",
    "additionalProperties": false,
    "required": ["paths"],
    "properties": {
      "paths": { "type": "array", "minItems": 1, "items": { "type": "string", "minLength": 1 } }
    }
  },
  "remediation_hint": "Install curbcheck from https://example.com/curbcheck so that curbcheck-exist is on PATH."
}
```

The file holds no script, no path to execute, and no URL that curbcheck fetches.

**Which files a repository uses.** `curbpack.json` may contain `check_configs`, an array of repository-relative paths. Each path is one description file. A path is not absolute and has no `..` segment. When the key is absent, there are no extra files. The key does not change `format_version` on `curbpack.json` ([Workspace](workspace.md) §2.2).

**Studio limitation.** `curbcheck` and `python3 -m checks` read `check_configs`. Curbpack Studio pages do not yet pass listed Checks to the Claim loader, so a Claim using a listed id can fail to load with `unknown check type`. Studio saves `curbpack.json` from a fixed list of keys and drops `check_configs`. Preserving it in Studio is a separate change outside this step. The product-team steps are [Extra Checks](../user-guides/extra-checks.md). Writing the program is [Write a Check program](../development/write-a-check.md).

**Writer.** `curbcheck --add-check <descriptor.json> --repo <product-repo>` validates the descriptor, writes it to `check_configs/<id>.json`, and re-serialises `curbpack.json` with that relative path in `check_configs`. Both files are written as JSON with sorted keys and two-space indentation. The same id replaces that file and keeps its place in the array. The command does not run Checks, does not write a run-result file, and does not invoke git. An id that is already in the shipped registry is refused, and `curbpack.json` is left unchanged. `python3 -m checks` accepts the same flag.

**Rejected.** An absent file, invalid JSON, a missing or extra description key, or a value outside the format above stops the run. This includes an unknown `format_version`, a path or whitespace in `command`, an empty `remediation_hint`, or a malformed `args_schema` even in an unused property or `oneOf` alternative. The process exits 1 with a message naming the file before any run-result file is written or Check program starts. `curbpack.json` is not changed. When `--add-check` rejects a descriptor, it exits 1, no program starts, and the repository files stay as they were.

**Missing program.** When the `command` of a described Check cannot be started, that Check is `fail`. The detail says the tool is unavailable, and the file's `remediation_hint` is copied onto that result unchanged. The next Check still runs. When the program does start and returns its own `fail` with its own `remediation_hint`, the result keeps the program's detail and the program's hint. The runner does not invent a hint: a shipped row with no `remediation_hint` keeps the unavailable detail and gains none.

**What does not change.** A Claim `checks[]` entry is still `{ "check", "args" }`. No Claim field, Pack field, or run-result field is added. `remediation_hint` on a failed Check is the optional key the run result already has ([Outputs — Run result](outputs.md#run-result)). The runner still starts `<command> <check-id> --repo <path> --args <json>`.

## The programs the runner starts

A repository run does not ask you to pick a tool. For each Check, the runner starts the command named in the registry or listed description:

```text
<command> <check-id> --repo <repo> --args <json object>
```

Stdout is one JSON object, `{"status":"pass"}` or `{"status":"fail","detail":"..."}`. The repository command copies that into the run result. A pass is kept only when the tool exits 0 and the object says `pass`. Anything else becomes `fail`.

From a source checkout the runner puts `checks/bin` on the child's `PATH` and the repository root on `PYTHONPATH`, then starts the script. A packaged build is that same entry in one file. When the file is started with argv0 set to `curbcheck-exist`, `curbcheck-contents`, `curbcheck-node`, or `curbcheck-git`, it runs that tool. The Studio application file stays a separate program.

Starting a tool by hand is a debugging interface. Its `-h` lists `check`, `--repo`, and `--args`. A usage error from the tool exits 2. A tool that parsed its arguments and printed a result exits 0, including when `status` is `fail`. Judge the repository command, or the JSON `status`, for the Check outcome.

## Runs that write nothing

These stop with an exception on stderr and exit 1. The run result file is left as it was, including left absent.

| Situation | What you see |
| --- | --- |
| `<repo>/curbpack.json` is missing | `FileNotFoundError` naming that path |
| That file, a pack file, or a Claim file is not JSON | `ValueError` naming the path |
| `requirements` and `exclude_requirements` are both set | `ModelError` on `curbpack.json` |
| A `requirements` id is not in the loaded packs | `ModelError` naming that id |
| A selected pack directory has no `pack.json` | `ModelError` naming the directory it expected |
| A Claim's `requirement_id` is not selected | That Claim is omitted; the run continues |
| `--skip` has an `=` and the reason is empty | `ModelError` asking for a reason |
| A file listed in `check_configs` is absent, is not JSON, or is not a version 1 description | An error that names that file. No Check program starts. See [Extra Check descriptions](#extra-check-descriptions). |
| A Claim file contains Check arguments that violate the Check's schema | A `ModelError` while loading the Claim, before any Check program starts. |

Once the Claims have loaded, a Check that fails during execution or whose tool is missing gets a `fail` row. The run can still write a result file.

## Related pages

| Page | What it settles |
| --- | --- |
| [Configuration](configuration.md) | `curbpack.json`, pack selection, and repository paths |
| [Outputs](outputs.md#run-result) | The result document |
| [Packs v2](packs2.md) §4 | The Check argument contract |
| `checks/ARCHITECTURE.md` | What the runner loads, and which sentences the current code follows |
| `docs/user-guides/ci-cd.md` | Using this exit status as a job result |
| [Extra Checks](../user-guides/extra-checks.md) | Add a description and name it on a Claim |
| [Write a Check program](../development/write-a-check.md) | The executable that description names |
| `docs/testing/README.md` | `make test-curbcheck` on a prepared clone. That target is the suite, not an extra curbcheck command |
