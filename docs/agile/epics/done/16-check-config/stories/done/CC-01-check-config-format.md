# CC-01 — Write down the Check configuration formats

**Status:** Done 2026-12-12. The formats are in `docs/reference/curbcheck-cli.md` (Extra Check descriptions) and `docs/reference/workspace.md` §2.2 (`check_configs`). Evidence: `impl/CC-01.md`. The reader is [CC-02](CC-02-read-check-configs.md).
**Epic:** [EP-16 Check configuration](../../EPIC.md)
**Step:** 1 of 3. Documentation only. No runner change.

**As a person who will add a Check,** I want the description file and the list of those files written down, so that the tests and the reader in CC-02 have one format to follow.

## Formats

### Shipped registry

`checks/available_checks.json` stays the list of Checks this installation ships. A row is `id`, `command`, and `args_schema`, as it is today. A row may also carry `remediation_hint`, a non-empty string. The document does not gain a second copy of those rows inside the product repository.

### One extra description

One JSON file describes one Check. `format_version` is required. The only value this step accepts is `1`. A missing version, or any other version, is not this format.

A version 1 file has exactly these keys:

| Key | Meaning |
| --- | --- |
| `format_version` | Integer `1`. |
| `id` | Lowercase letter, then lowercase letters, digits, or `_`. |
| `command` | One executable name. No directory separator, no whitespace, no shell syntax. |
| `args_schema` | JSON Schema for that Check's `args`. |
| `remediation_hint` | Non-empty string. What to install when `command` cannot be started. A URL belongs in this text. |

Any other key is not this format. The file does not contain a script, a path to execute, or a URL that curbcheck fetches.

### Which extra files a repository uses

`curbpack.json` may contain `check_configs`, an array of repository-relative paths. Each path is one description file. No absolute path, and no `..` segment. The key may be absent, and absent means no extra files. The key does not change `format_version` on `curbpack.json`. Paths and the other existing keys stay as `docs/reference/workspace.md` already states them.

`curbcheck --add-check <descriptor.json> --repo <product-repo>` is the writer. It validates the descriptor, copies it to `check_configs/<id>.json` in that repository, and records that relative path in `check_configs`. The same id replaces that file and keeps its place in the array. It does not run Checks and it does not invoke git. An id already in the shipped registry is refused, and `curbpack.json` is left unchanged. `python3 -m checks` accepts the same flag.

## Documents this step updates

Write the formats above into:

- `docs/reference/curbcheck-cli.md`, in the section that says which Checks run
- `docs/reference/workspace.md` §2.2, as the optional `check_configs` key

Those two documents are the ones CC-02 and CC-03 implement. This story does not change `checks/run.py`, `checks/dispatch.py`, or tests.

## Acceptance

1. Both documents name the version 1 keys, the `check_configs` array, the `--add-check` write, and the rule that a missing program is `fail` with the stored `remediation_hint` copied onto the result.
2. Both documents say an unknown `format_version`, a path or whitespace in `command`, an empty hint, or an extra key is rejected, the repository files stay unchanged, and no program is started.
3. Both documents say the shipped registry is read as well as the listed files, and a listed id does not replace a shipped id.
4. Claim `checks[]` is still `{ "check", "args" }`. No new result field is introduced. `remediation_hint` on a fail row is the existing key.

## Out of scope

- Making the reader or the tests. That is CC-02.
- The Git Checks. That is CC-03.
