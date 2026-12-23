# Instructions for coding agents

Stories and epics describe desired behavior. They are not permission to implement it.

## Checkout layout

This repository is Curbpack Studio. The checkout directory is `curbpack`. That directory was previously named `curbpack-studio`.

`git rev-parse --show-toplevel` is this repository. There is no git superproject. Paths in tracked files are relative to that toplevel. A path that starts with `../` is one directory above the toplevel, not relative to the file that mentions it:

- `../cyberready-test-product`

Do not write an absolute path to the directory that contains these checkouts. The program name `curbpack-studio`, the frozen workspace `~/curbpack-studio/workspace`, and a product fixture `external_test/curbpack` or `external_test/curbpack-studio` are names inside a product tree.

## Story work

For all planning, implementation, testing, review, or resumption of approved story work, follow `.cursor/skills/story-workflow/SKILL.md` (`/story-workflow`).

1. Read the epic/story in `docs/agile/` and the requirements defined in the story. Older stories may instead have derived requirements in `docs/req/`.
2. Acceptance behavior for new stories is defined in the story using Given/When/Then, examples, or an equivalent semi-executable form. Do not create duplicate derived requirements when the story already defines the required behavior.
3. The canonical live plan is `plan/<STORY-ID>.md`. When the story is verified DONE, it moves to `impl/<STORY-ID>.md`. Do not resume implementation from a file in `impl/`.
4. When a story is DONE, archive it in the existing catalog structure. Move the story to that epic's `stories/done/`. If every story in the epic is DONE, mark the epic FINISHED, move the epic to `docs/agile/epics/done/`, and update `docs/agile/README.md`. Update affected links and verify that the backlog index and those links still resolve.
5. Acceptance tests are derived directly from the story and must remain readable by a human as executable specifications. Do not invent behavior for unresolved decisions.
6. After the maintainer has approved the story and the plan, carry out every approved step autonomously: RED, lock, GREEN, planted fault, review, regression, checkpoint, and the next step. Document checkpoints without interrupting the work. Stop only when a human decision is required, a contract must change, or a technical blocker cannot be solved inside the approved scope.
7. The same model family may write the tests and the implementation. Keep a separate review context when one is available. A Composer session or another model family is not required.
8. Follow the review bound in `policies/review.md`: one full review and at most one directed re-review per review step, including Task 0. Only a concrete contract break, security break, or necessary verification failure blocks. Extra coverage and improvement suggestions are advisory. After the directed re-review, fix remaining real defects inside the approved contract and verify them with directed tests. Do not start another full review.

## Accepted requirements

An implementation agent must not edit an accepted epic, an accepted story, or a behavioral acceptance test to make the current code look correct. Archive of a DONE story, and of an epic whose stories are all DONE, may update status, location, and links. Acceptance behavior stays unchanged.

If the implementation does not meet the contract, fix the code.

If the contract itself must change, report the deviation and wait for the maintainer's decision.

When a locked test fails because its fixture, synchronization, or observation mechanism is defective, the agent may correct that mechanism without maintainer approval, provided that the story's acceptance criteria remain unchanged, the correction does not weaken the test's assertions or coverage of required behavior, a negative control demonstrates that the corrected test detects the forbidden behavior, and the original and replacement test locks remain traceable in Git history. Stop if these conditions cannot be demonstrated or if the required behavior itself needs to change.

## Authority and constraints

Before changing affected code, inspect the applicable:

- epic/story in `docs/agile/`;
- legacy derived requirements in `docs/req/`, when applicable;
- `docs/arch/ARCHITECTURE.md`;
- `docs/arch/SYSTEM_REQUIREMENTS.md`;
- subsystem `ARCHITECTURE.md`;
- `policies/`, including the testing, architecture, and working rules;
- existing implementation and tests.

Read `policies/serialized-data.md` only when the change loads, saves, or changes the shape of a saved JSON document.

For persistent Pack, Requirement, Claim, signature, and result data, `docs/reference/packs2.md` is authoritative. Do not invent fields or duplicate the persistent schema.

Resolve contradictions through the story workflow rather than silently choosing an interpretation.

## Change discipline

Implement only approved story scope, one verified step at a time. Preserve unrelated working-tree changes, existing behavior outside the approved change, and signed or published data.

Avoid speculative abstractions, duplicated schemas, unrelated refactoring, or architecture changes outside the approved scope. Do not weaken tests merely to make them pass.

## Git and external actions

Local commits made according to `/story-workflow` are allowed.

Do not push, publish, create releases or tags, modify remotes, rewrite history, perform destructive Git operations, or upload confidential material without explicit permission.
