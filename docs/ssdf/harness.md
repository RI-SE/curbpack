# Agentic development harness — NIST SSDF evidence map

**Historical source:** PoC2 `impl/pilot/REQUIREMENTS_IMPLEMENTATION_PLAN.md`. This file maps existing controls; it does not replace these rules.

**Reference:** NIST SP 800-218 SSDF v1.1 (2022), https://csrc.nist.gov/pubs/sp/800/218/final. Mapping is a control plan, **not a claim of SSDF compliance**. The automated plan check validates structure and, when a plan names locked tests, that those files match the recorded RED commit. It does not validate secure behavior.

| SSDF practice | Project rule / control | Observable evidence | Remaining gap / verification |
| --- | --- | --- | --- |
| PO.1 — security requirements | Story → approved system requirements before implementation | `docs/req/` ID and plan mapping | Review each item's security relevance and acceptance; not yet audited across all stories |
| PO.4 — criteria for security checks | Defined test-first acceptance, a locked red test, and no unverified PASS | Plan checkpoint, red commit, `policies/testing.md` | CI/security gates and severity thresholds need project-specific decisions. Defect counts and time for the locked-test split are not yet measured |
| PO.5 — secure development environments | Restrict secrets, generated workspaces and cloud use | `.gitignore`, staged diff review, `policies/security.md` | Verify local machine, Cursor, secrets handling and approved toolchain separately |
| PS.1 — protect code | `policies/working-rules.md` rule 13, plus the story workflow: a locked red test commit, then a green commit, and the plan records both hashes | Git commit history, the plan's commit hashes, staging diff, explicit approvals | GitHub branch protection/access rules are **not** established by this harness. The policy text is not a verified control. |
| PW.1/PW.2 — secure design and review | Review requirements, Packs v2 and subsystem architecture before code | Approved plan and documented conflicts / risks | Threat-model depth and independent reviewer not automatically supplied |
| PW.5 — secure coding | Minimum in-scope change, strict boundary and input validation review | Code diff and completed review log | Coding standards and static analyzer config require verification |
| PW.7 — code review/analysis | The red test is reviewed before production code exists. The code diff is reviewed before the green commit. Review uses a separate context when one is available. The same model family may write the tests and the code | Actual review results logged in per-story plan | Human review and SAST coverage are not automatically present |
| PW.8 — code testing | RED commit, GREEN, impacted regression, and one planted fault caught by the locked test | Test commands, observed results, planted-fault log, reproducible fixtures | Security test breadth, CI execution and coverage require separate validation |
| RV.1 — identify and confirm vulnerabilities | Record actionable security findings and blockers | Plan work log + issue/decision record | No vulnerability intake/triage process yet demonstrated |

**Before claiming any practice implemented:** inspect actual configuration, run/observe its control and record dated evidence. Security Agents, SAST, dependency scanners and cloud integrations are optional until explicitly approved and correctly configured for RISE data classification.
