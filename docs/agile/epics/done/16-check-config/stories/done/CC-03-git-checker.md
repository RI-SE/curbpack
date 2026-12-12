# CC-03 — Implement the Git checker

**Status:** Done 2026-12-12. Evidence: `impl/CC-03.md`. Tests: `tests/test_cc03_git_checker.py` (locked), `tests/test_curbcheck_package.py` (one test edited), `tests/test_cc03_replace_refs.py`. SSH signature tests pass. OpenPGP signatures were not tested because `gpg` is not installed.
**Epic:** [EP-16 Check configuration](../../EPIC.md)
**Depends on:** [CC-02](CC-02-read-check-configs.md). The Git Checks use that reader. They do not add another one.
**Step:** 3 of 3.
**Behavior:** [docs/req/checks.md](../../../../../../req/checks.md) CHK-R06 through CHK-R13, and the Git rows already stated in `docs/reference/packs2.md` and `docs/reference/curbcheck-cli.md`. This story does not reopen those decisions and does not invent a case they do not state.

**As a person checking evidence in a Git repository,** I want the Git Checks to run through curbcheck, so that freshness, signature, author, and signer each return their own result.

## How this step is done

1. Add tests for the Git Checks below. Run them and record that the new ones fail where the checker does not yet match the contract. The CC-02 tests and the existing `exist` and `contents` tests still pass.
2. Implement the checker behind the shipped registry rows. One program may serve several ids. Each id keeps its own args schema and its own result.
3. Run the new tests again. They pass. The CC-02 tests and the existing Check tests still pass.

## Tests

Use this repository as the product repository. Where the expected commit, author, or signature fact comes from Git, the test reads that fact from Git and compares the Check result to it. Do not freeze a commit id that the next commit would make wrong.

- A tracked file in this repository, with args that the contract says should pass, is `pass` for that Check.
- A missing path, an untracked path, and a path with uncommitted changes are each `fail`, and the detail names which of those it is.
- `git_fresh`, `git_signed`, `git_author`, and `git_signer` on one Claim each produce their own row. One `fail` does not hide another row's `pass`.
- Author and signer stay distinct, as CHK-R10 states.
- A missing `git` program, a missing signature, or a rejected signature is `fail` with the detail CHK-R09 names. None of these is `pass`.
- An id that Packs v2 does not name is not added to the shipped registry. Stop that id rather than publishing a second catalog.

## Rules that stay

- The command is the one executable name in the registry. The runner still starts it as `<command> <check-id> --repo <path> --args <json>`.
- A Check returns `pass`, `fail`, or `skipped` only. `skipped` remains the caller's skip of the whole Claim.
- No new Claim field and no new run-result field.
- The CC-02 reader is unchanged: shipped registry plus `check_configs`. These Git ids are shipped rows, not extra files, unless a test deliberately loads a copy through `check_configs` to show the same program still runs.

## Out of scope

- `owned`, `dep_ban`, CVE, SBOM, and Trivy.
- A new Check page, and any change to how Pack Editor stores a Requirement.
