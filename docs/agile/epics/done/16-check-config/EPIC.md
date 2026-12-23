# EP-16 — Check configuration

**Status:** Done 2026-12-12 (CC-01, CC-02 and CC-03; no Git id was stopped). Specified 2026-12-10. CC-01 and CC-02 done 2026-12-12 (`impl/CC-01.md`, `impl/CC-02.md`). CC-03 done 2026-12-12 (`impl/CC-03.md`). All four Git ids run. SSH signatures are tested; a good or rejected OpenPGP signature is not, because `gpg` is not installed here. Not part of the Christmas pilot.

**Starts when:** CC-01 is the first step. CC-02 waits for CC-01. CC-03 waits for CC-02.

## Goal

curbcheck reads the Checks it ships and any further Check descriptions recorded for a product repository. A missing program fails with the install hint from that description. The Git Checks are then implemented on that reader.

This is sequential work. The three stories are the three steps. A later step does not start by inventing a format or a second reader.

## Where it sits

EP-01 owns the pilot pages. This epic does not. A Check id and its `args` on a Claim stay the Packs v2 `checks[]` entry. No new Claim field, Pack field, or run-result field.

The tool registry remains `checks/available_checks.json`. Additional descriptions are files named from the product repository. [TL-08](../09-standalone-tools/stories/done/TL-08-check-module-discovery.md) is not this design.

## Stories

| ID | Step | Depends on |
| --- | --- | --- |
| [CC-01](stories/done/CC-01-check-config-format.md) | Write down the file formats and the documents that define them. | — |
| [CC-02](stories/done/CC-02-read-check-configs.md) | Tests first, using `exist` and one bad file. Then curbcheck reads the extra files. New tests pass. Existing Check tests stay green. | CC-01 |
| [CC-03](stories/done/CC-03-git-checker.md) | Implement the Git checker. Tests use this repository. New tests pass. The same execution rules hold. | CC-02 |

The Git behavior contract is [CHK-05](stories/done/CHK-05-remaning-checks.md), moved here from EP-01. CC-03 implements it. CHK-05 is not a fourth step.

## Epic acceptance

- A product repository can name extra Check description files. The shipped registry is still read.
- One valid extra file can run the existing `exist` program under its own id.
- A description this curbcheck does not understand stops the run before a result file. The process exits non-zero.
- A program that cannot be started is `fail`, with that file's `remediation_hint` copied onto the result. It is not `pass`.
- The Git Checks in [CC-03](stories/done/CC-03-git-checker.md) run through that same reader.
- `exist` and `contents` keep their current results.

## Out of scope

- Pack Editor, Extract, and the Check page layout.
- Loading Check code from the repository, from Claim `args`, or from a URL.
- The `checks/families/` layout.
- EP-02's move of the `checks/` tree.
