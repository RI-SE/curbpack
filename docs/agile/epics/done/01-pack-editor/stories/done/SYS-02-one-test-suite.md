# SYS-02 — Keep the pilot on one test suite

**Epic:** [EP-01 Complete Functional Pilot](../../EPIC.md)
**Status:** DONE, 2026-12-12. Evidence: `impl/SYS-02.md`. `tests/cs/` stays. It is the cybersecurity suite, not a unit-test folder. Do not fold it into `tests/test_*.py` and do not delete it. Nothing is left.

**As a maintainer**, I want the cybersecurity cases to stay in their own suite, so it is obvious that they test trust boundaries and not ordinary unit behavior.

**Accept when:**

- `tests/cs/` remains, with its own runner. `make test` does not have to collect it.
- The cases in that directory are not copied into `tests/test_*.py` for the sake of having one suite, and they are not deleted because a unit test already touches the same area.

**Already covered, do not copy:**

- `read_source_text` rejects `../` and an absolute path: `tests/test_m2_discovery.py`
- A skip with a reason is not a green run: `tests/test_m4_checks.py`
- Compile rejects a changed claim digest: `tests/test_review_compile.py`
- A dirty worktree is not verification of that commit: `tests/test_review_compile.py` and `tests/test_e2e_annex_vii.py`
- An unsigned claim is not a verified signature: `tests/test_e2e_annex_vii.py`

**Out of scope:** Moving the flat suite into subsystem folders. Scanners (`sast`, `secrets`, `vuln`). Docker. Packs v2. EP-02. The pilot release itself. A new test runner.

**Conflict, closed 2026-12-10:** The earlier draft would have folded these cases into the functional suite and deleted `tests/cs/`. That move is withdrawn. The suite stays separate. Scanner checks that do not exist yet remain EP-03 SEC-04.
