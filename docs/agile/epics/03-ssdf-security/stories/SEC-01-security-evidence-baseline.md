# SEC-01 — Verify the security baseline

**Status:** Updated 2026-12-11 against `tests/cs/`, `docs/ssdf/harness.md`, and `.github/workflows/ci.yml`. The rows marked Already are in the code. The rows marked Still are the rest of this story. This story is not authorization to implement the remaining work.

The five scripts live in `tests/cs/`. [SYS-02](../../done/01-pack-editor/stories/done/SYS-02-one-test-suite.md) keeps that directory. `make test` discovers `tests/test*.py` and does not run these scripts. Scanner checks stay [SEC-04](../EPIC.md).

**Epic:** [EP-03 SSDF security baseline and evidence](../EPIC.md)

**As a maintainer**, I want the current security controls and gaps verified against current HEAD, so that follow-up work is justified by evidence, not names of scripts or policies.

### SEC1-R01 — The five scripts

**Already.** On 2026-12-11, `python3 tests/cs/path_boundary.py` passed 3, `python3 tests/cs/review_signature.py` passed 4, `python3 tests/cs/check_result_integrity.py` passed 4, and `python3 tests/cs/git_provenance.py` passed 2. `python3 tests/cs/workspace_selector.py` raised `ModelError` three times in `save_pack` because the fixture pack has no `namespace`. That script does not call `select_working_copy` or `select_published_pack`. The fixture repair is [SEC-02](done/SEC-02-confine-pack-selection.md).

**Still.** Nothing.

### SEC1-R02 — Paths, signatures, Check results, and Git

**Already.** `path_boundary.py` reads a file inside the repository. `run_exist`, `run_contents`, and `read_source_text` raise `ModelError` for `../private.md`, an absolute path, and `docs/../../private.md`. A symlink to a file outside the repository raises `ModelError`, and `iter_markdown` does not return that file. `review_signature.py` starts from a signed report. A changed Check result, a changed decision, a substituted signer or trust key, and a corrupt signature do not verify. `check_result_integrity.py` fails a run when one file is missing. A skip with a reason is not a green exit. A blank skip reason raises `ModelError`. Compile raises `ModelError` for a changed Claim digest and for changed Check arguments. `git_provenance.py` reads an unsigned commit as not a verified signer. A dirty worktree is `dirty`, and the sentence says it is not verification of that commit.

**Still.** Nothing.

### SEC1-R03 — CI and the evidence map

**Already.** `.github/workflows/ci.yml` runs `make test` on a pull request and on a push to `main`. It does not run `tests/cs/`. It does not run `make quality-check`. That local target names Bandit, Semgrep, Detect Secrets, and pip-audit. This story did not run it. `.gitignore` lists `.env` and `/data/workspace/`. `docs/ssdf/harness.md` maps PO.1, PO.4, PO.5, PS.1, PW.1, PW.2, PW.5, PW.7, PW.8, and RV.1 to a rule and a gap. The map has no observation date and no status Verified, Gap, Not applicable, or Not assessed. `policies/security.md` says a policy is not SSDF compliance.

**Still.**

**Given** `docs/ssdf/harness.md`
**When** PO.1, PO.4, PO.5, PS.1, PW.1, PW.2, PW.5, PW.7, PW.8, and RV.1 are read
**Then** each row names the control, the file or test that shows it, the date 2026-12-11, the gap, an owner, and one status: Verified, Gap, Not applicable, or Not assessed
**And** a row whose control this story did not run stays Not assessed
**And** the map does not say the repository complies with SSDF.

The copies in `curbpack-studio-review(2).zip` are no longer relevant. The scripts in `tests/cs/` are the copies in this tree. The ZIP tally of 14 PASS and 2 FAIL is not the result above. Filing defects for those ZIP failures is no longer relevant.
