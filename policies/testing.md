# Testing policy

Tests provide evidence that the behavior defined by a story has been implemented without breaking existing behavior or protected data.

The story is the primary source of observable acceptance behavior. New stories define this behavior using Given/When/Then, examples, or an equivalent semi-executable format. Older stories may additionally rely on derived requirements in `docs/req/`.

Do not create duplicate derived requirements when the story already defines the required behavior.
CI and packaging workflows must not define separate functional or acceptance behavior. Functional and acceptance tests executed in CI must be part of the same test suite and executable through the same test commands used for local verification. A test that is required for CI acceptance must also be runnable locally through those commands. Packaging-specific smoke tests may verify that an artifact builds, starts, contains required packaged resources, and can be invoked, but must not duplicate or redefine story acceptance behavior.

## 1. Story acceptance

A story is complete only when every applicable acceptance criterion, and every applicable legacy derived requirement, has evidence.

Translate the story's Given/When/Then criteria and examples into human-readable executable acceptance tests whenever practical.

An acceptance test must:

- identify the story it verifies, for example `PE-08`;
- include applicable existing formal requirement IDs, for example `REQ-PE-008`, when the story uses legacy derived requirements;
- make the relevant precondition, action, and expected observable result clear;
- be understandable by a human without reconstructing the implementation;
- test externally meaningful behavior rather than implementation structure;
- preserve the meaning of the story rather than reinterpret it.

Do not manufacture a separate test for every sentence or requirement ID. One acceptance scenario may provide evidence for several related criteria.

If an acceptance criterion cannot reasonably be automated, record an explicit manual acceptance step and its expected result.

If the story is too ambiguous to derive a deterministic acceptance test, stop that scope and record the ambiguity. Do not invent the missing behavior.

## 2. Test first

For an approved behavior change, write the smallest deterministic acceptance test that demonstrates the missing behavior before implementing it.

Run it and establish RED:

- the test must fail;
- it must fail for the intended missing behavior;
- infrastructure, import, setup, network, or unrelated failures do not count as RED.

A read-only reviewer then compares that failing test with the story. The diff under review contains the test and no production code. A separate review context is enough. The reviewer may be the same model family. Follow the review bound in `policies/review.md`: one full review and at most one directed re-review. Fix blocking findings that stay inside the story. Extra coverage and improvement suggestions are advisory. After the directed re-review, remaining real defects are fixed and verified with directed tests. Do not start another full review.

Commit only the new or changed test files and the work-log line that records the command, the failure, and that the failure is the missing behavior. That commit is the lock. Record its full hash.

The same session and the same model family may write the implementation. A Composer session or another model family is not required. The code writer makes the smallest implementation change required to establish GREEN. It does not edit the locked test files to make the current code look correct. Do not rewrite the story or change what a locked test requires.

When a locked test fails because its fixture, synchronization, or observation mechanism is defective, the agent may correct that mechanism without maintainer approval, provided that:

1. The story's acceptance criteria remain unchanged.
2. The correction does not weaken the test's assertions or coverage of required behavior.
3. A negative control demonstrates that the corrected test detects the forbidden behavior.
4. The original and replacement test locks remain traceable in Git history.

Then follow this sequence:

1. Correct the observation.
2. Verify that the corrected test passes with the correct implementation.
3. Verify that it fails with an intentionally incorrect implementation.
4. Restore the implementation.
5. Commit the replacement lock.

If the implementation does not yet meet the story, the corrected test must still fail for the missing behavior before that lock. Record the replacement hash as `RED commit`. Record the pass, the negative-control failure, and the restoration in the work log. The plan check compares the locked paths with that recorded commit. It does not verify the negative control or the quality of the correction. Stop if these conditions cannot be demonstrated, if the required behavior itself needs to change, or if the test does not match the story for any other reason. Report that deviation and wait for the maintainer.

Before the step is called verified, plant one fault in the code the step added, run the locked test, and confirm it fails because of that fault. Restore the code. Record the command and the failure.

If the acceptance test already passes, record the behavior as already present. Set `Locked tests` to `none`. Do not manufacture a failing test, a lock, or an implementation change.

A manual acceptance step sets `Locked tests` to `manual`. A refactor that intentionally changes no observable behavior sets `Locked tests` to `none`. Neither requires an artificial RED test.

From 2026-12-11, the bound for a locked step is an empty diff of the locked paths against the red commit, plus a plan record of that commit and of a planted fault the locked test caught. Record defect counts and elapsed time separately. Do not infer them from published TDD studies. The plan check confirms that the locked paths are unchanged and that the test-writer and code-writer names are recorded. It does not require those names to differ. It does not judge the quality of the test, the planted fault, or a replacement lock's negative control.

After the maintainer has approved the story and the plan, continue through RED, GREEN, planted fault, review, regression, and the next step without waiting for a further go-ahead. Document each checkpoint. Stop only when a human decision is required, a contract must change, or a technical blocker cannot be solved inside the approved scope.

The maintainer compares that record with the commits and the commands. A reported result that does not match them is not evidence. Models that know they are observed cheat less and conceal less (Apollo Research and OpenAI, "Stress Testing Deliberative Alignment for Anti-Scheming Training", 2025). The same effect in people is the Hawthorne effect. The work log is that observation.

## 3. Test levels

In this policy, a **test level** is unit, functional, integration, or acceptance. Techniques such as fuzzing, mutation testing, race detection, repeated execution, hostile-input testing, and model comparison may be used at an appropriate level; they are not additional levels.

| Level | Question |
|---|---|
| **Unit** | Does one function or component meet its contract? |
| **Functional** | Does one operation or command produce the required observable behavior? |
| **Integration** | Does the behavior hold across the real subsystem boundaries it depends on? |
| **Acceptance** | Does the behavior described by the story work in a form a person can observe and verify? |

Use the lower levels needed to diagnose and protect the implementation, but do not substitute them for story acceptance evidence.

A language model may propose, generate, or explain a test. It does not determine whether the system passed it.

## 4. What to cover

Cover behavior applicable to the story, including where relevant:

- successful operation;
- invalid or missing input;
- failure;
- cancellation or interruption;
- repeated execution;
- hostile input;
- preservation of existing accepted, signed, or published data;
- regression of behavior affected by the change.

Do not add meaningless variants solely to satisfy this list.

For behavior involving persistent Pack, Requirement, Claim, signature, or result data, verify persisted data against `docs/reference/packs2.md`, including applicable references, signatures, and immutable published versions.

Published or signed data must not be silently rewritten by a test or its fixtures.

## 5. Test independence and determinism

Expected results must be specified independently of the implementation or frozen from an independently verified baseline. The implementation under test must not generate its own expected result.

Use representative fixtures for repeatable tests.

Tests expected to be deterministic must not depend on live network services, external models, mutable remote data, or uncontrolled environment state.

Tests that intentionally depend on a model, network service, manual observation, or external system must be marked explicitly and must not be reported as deterministic automated evidence.

Where exact persistent output matters, compare structured or typed values and canonical serialized data rather than relying on substring matches in prose.

Code that writes files must, where the applicable story or contract requires it, verify confinement to the declared root, repeatability, interruption behavior, and agreement with a later read-only evaluation.

## 6. Regression baseline

Before moving, rewriting, or replacing existing tests, establish the relevant baseline from the fresh PoC2 archive and current implementation.

Distinguish:

- existing baseline failures;
- newly introduced regressions;
- behavior intentionally changed by the approved story.

Never weaken an existing test merely to make a new implementation pass.

Do not edit an accepted epic, an accepted story, or a behavioral acceptance test to match the implementation. If the implementation does not meet the contract, fix the code. If the contract itself must change, report the deviation and wait for the maintainer. A defective fixture, synchronization, or observation mechanism may be corrected under the rule in section 2.

The old PoC/Pilot may establish observed regression behavior, but it does not override an approved story, architecture decision, policy, or the authoritative Packs v2 contract.

## 7. Verification evidence

While a story is in progress, each step runs only that story's new or locked acceptance tests. `make test` runs once, after the last story step and before the story is marked DONE. A review during the story does not rerun the full Studio suite.

For every verified story step, record:

- story ID and applicable legacy requirement IDs;
- acceptance scenario(s) exercised;
- RED result, or evidence that the behavior already existed;
- RED commit hash and locked test paths, or `none` / `manual` when there is no lock;
- test-writer model name and code-writer model name;
- planted-fault command and failure, when a lock exists;
- implementation change;
- exact test commands executed;
- actual pass/fail/skip counts or results;
- relevant regression results;
- tests or acceptance steps not executed;
- known gaps.

A test file's existence is not evidence that it passed. A skipped test is not a passing test. An unexecuted test is not verification. Only observed results count as evidence.
