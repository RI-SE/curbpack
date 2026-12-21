# Review policy

Review changes against the user story, Packs v2 contract, applicable architecture and actual test results.

- Verify the intended user behavior, incorrect-input behavior, and that existing functions still work.
- Check that the change adds no unnecessary entity, policy, adapter layer or duplicated source of truth.
- For extraction/edit/sign/publication, look specifically for lost provenance, silent overwrites and signatures remaining valid after content changes.
- State findings with file locations and reproduction steps. A review without evidence is not a passed verification.
- The maintainer decides whether a change is accepted; an agent's review is not a substitute for that decision.

## Review bound

Each review step has one full independent review and at most one directed re-review. This bound applies to Task 0 plan review, RED test review, and GREEN code review.

The full review compares the work with the accepted contract. The directed re-review checks only the previously identified blocking findings and whether the correction itself introduced a concrete contract, security, or verification failure. It does not start a new search for improvements.

A finding is blocking only when it identifies a concrete break of an accepted requirement, a relevant security rule, or a necessary verification condition. The finding must state:

1. The exact requirement or rule.
2. The concrete fault or a reproducible counterexample.
3. Why the existing tests do not catch the fault. For a RED test review, this means the test can be locked, and GREEN can pass, while the accepted requirement is broken because the test does not observe that requirement.
4. The smallest necessary correction.

Extra coverage, style, and hypothetical improvements are advisory. They are recorded and do not block the step.

After the directed re-review, remaining real defects inside the approved contract are fixed and verified with directed tests. Do not start another full review. Two review rounds are not permission to leave a real defect unfixed. Stop only when a correction needs a new human decision or lies outside the approved contract.

When a story already reviewed a shared mechanism, a later class or step reviews that class's own validation, migration, remaining readers and writers, and integration. It does not re-review the shared mechanism from the beginning. For GEN-01, `Document.from_file` and `Document.save` are that shared mechanism.
