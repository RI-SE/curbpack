# CC-02 — Read the extra Check configuration files

**Status:** Done 2026-12-12. Evidence: `impl/CC-02.md`. Tests: `tests/test_cc02_check_configs.py`.
**Epic:** [EP-16 Check configuration](../../EPIC.md)
**Depends on:** [CC-01](CC-01-check-config-format.md). The formats in the two documents are the ones these tests use.
**Step:** 2 of 3.

**As curbcheck,** I want to read the shipped registry and each file listed in `check_configs`, so that an extra description can run a program this installation already has.

## How this step is done

1. Add the tests below. Run them and record that the new ones fail because the reader does not exist yet. Existing `exist` and `contents` tests still pass.
2. Teach curbcheck to read the files. Do not add a second runner, do not load code from the repository, and do not fetch a URL.
3. Run the new tests again. They pass. The same existing tests still pass.

The tests may use this repository as the product repository, against a file that is known to be present and a path that is known to be absent.

## Tests

### A valid extra file runs `exist`

**Given** a version 1 description whose `command` is `curbcheck-exist`, whose `id` is not a shipped id, and whose `args_schema` accepts `{ "paths": ["<a file in this repository>"] }`
**And** `check_configs` lists that file
**When** curbcheck runs a Claim that uses that id and those args
**Then** that Check is `pass`
**And** the program started is `curbcheck-exist`.

**Given** the same description and a `paths` entry that is not a file in the repository
**When** the run executes it
**Then** that Check is `fail` and the detail names the absent path
**And** the status is not `pass`.

### A bad file stops the run

**Given** `check_configs` lists a file that is not version 1, or is not the five keys, or names a `command` that contains a slash or whitespace
**When** curbcheck loads the repository for a run
**Then** the process exits non-zero and the message names that file
**And** no run-result file is written
**And** no Check program is started
**And** `curbpack.json` is unchanged.

### The shipped Checks still run

**Given** the current `exist` and `contents` tests
**When** they run after the reader change
**Then** they pass with the same results as before this step.

### Missing program

**Given** a valid extra description whose `command` is not installed
**When** a run reaches that Check
**Then** the Check is `fail`, the detail says the tool is unavailable, and `remediation_hint` is the string from the file, copied unchanged
**And** a later Check on the same Claim still gets a result.

**Given** that program does start and returns its own `fail` and its own `remediation_hint`
**When** the run executes it
**Then** the result keeps the program's detail and the program's hint.

### Writer

**Given** a product repository and a valid descriptor whose id is not shipped
**When** `curbcheck --add-check <descriptor.json> --repo <product-repo>` runs
**Then** the repository contains `check_configs/<id>.json` and `curbpack.json` lists that path
**And** no Check runs.

**Given** a descriptor whose id is already shipped, or whose `format_version` is not `1`
**When** `--add-check` runs
**Then** the process exits non-zero and the repository is unchanged.

`python3 -m checks` accepts the same `--add-check` flag.

## Rules that stay

- Lookup is the shipped registry first, then `check_configs` in order. A listed id does not replace a shipped id.
- An id in neither place is `fail` with the unknown-type detail, and no program starts.
- One Check's `fail` does not skip a later Check.
- The runner does not invent a hint. It copies one from the description only when that description's program cannot be started. A shipped row with no `remediation_hint` keeps today's unavailable detail and gains no hint.

## Out of scope

- Git Checks. That is CC-03.
- Editing the Check page.
