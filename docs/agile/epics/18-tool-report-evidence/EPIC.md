# EP-18 — Saved tool reports as evidence

**Status:** Proposed 2026-12-16 for the product owner to accept, reject, or narrow. This page is not authorization to implement. No story is opened until the decisions below are accepted. A contract change, including a new Check or a second repository in the run result, returns here before any story is written.

## What to decide

Three choices. The proposal under each one is a starting point, not a decision.

1. **A Check reads a report that already exists.** It does not run Trivy, Semgrep, or the next scanner, and it does not enter that tool's pipeline. The report file is the evidence a reviewer can open.
2. **The report lives outside the product commit it describes.** A parallel repository of quality reports is the proposal. The smaller alternative is the next commit in the same repository, adding only the report file.
3. **The report names the Git tree that was scanned.** A pass means that tree is the revision under review, the report is fresh by the clock recorded in the report, and the findings sit inside a limit a person set. A pass does not mean a later commit was scanned, and it does not mean the product conforms.

Rejecting (1) stops this epic. (2) and (3) can be narrowed without dropping the epic.

## The mix-up this epic is about

A scanner has to run against a fixed set of bytes. Saving its output as a file changes the tree. One commit cannot both be the scanned product and the file that says what the scan found.

```text
Scan commit A. Commit the Trivy report.
  The repository is now commit B.
  The report is about A. B was not scanned.

Scan a dirty tree. Commit the code and the report together. Call that commit A.
  A did not exist when the scan ran.
  Nothing in the report shows that every committed byte was in the scan.
```

Today a run already records HEAD and whether the worktree was clean or dirty. A dirty worktree is not verification of that commit. A Git Check fails when the file differs from the blob in HEAD. Both sequences above stay inside that rule. Neither sequence is a pass for "this commit was scanned".

The rule that separates them: produce the report from a clean tree, and write that tree's id into the report. The report file arrives afterwards. The Check asks whether the named tree is the revision under review.

## Which work this is

Three kinds of work sit on the way from a statute to a Check. This epic is only the third.

| Work | Who decides | This epic |
| --- | --- | --- |
| Turn the legal text into a Requirement a person can stand behind | The person who interprets the source and signs the Requirement. Extraction can propose text. It does not decide that the Requirement is verifiable. | Out of scope. [EP-14](../done/14-regulation-adapters/EPIC.md) extracts CRA annex text. It does not choose the Checks. |
| Say which artefact supports that Requirement, and why | The person who writes and signs the Claim | Out of scope. The Claim stays a human statement. This epic does not generate Claim text. |
| Ask a technical question of a report a tool has already written | A Check on that Claim: the file is a report from the named tool, it is about a named tree, it is not older than the allowed age, and its findings meet the configured limit | This epic, and only after the decisions above are accepted |

One report is one piece of evidence. Several questions about that report belong on the same Claim. The next tool is the same pattern on another file, scheduled as its own story after the first one has been seen to work. Trivy is the example, because a vulnerability report is easy to point at. It is not a promise to wrap every scanner.

## What a reviewer can point at

The product team runs the scanner in whatever way they already run it. They keep the report. Curbpack reads the report later.

The report has to carry four facts, or the Check has nothing stable to read: the tool and its version, the vulnerability-database or rule-pack version, the time the report was produced, and the Git tree id of the bytes that were scanned. When a commit already existed at scan time, the report may also name that commit. Age is read from the time in the report, measured from a fixed `as_of` on the Check, the same way `git_fresh` already measures age. The time of the commit that added the report file answers a different question.

A Claim signature covers the Claim. It does not seal the bytes of the report. The run result is what a later reader uses to find the report that was evaluated. Pointing at a report in another repository means the run must name that repository's commit as well as the product commit. That is a change to the run result and is not invented here.

## Where the file can live

**Parallel repository (proposal).** Quality reports live in their own repository. Each report names the product tree it describes. The product history stays the product history. Trivy, coverage, and later reports do not have to be mixed into product commits. The Check fails when the newest report names an older tree than the one under review.

This does not fit the current evidence rule. A Check reads a file inside the product repository. A path outside that repository is rejected. Accepting a parallel repository means a new evidence source, decided in `docs/reference/packs2.md` before a story is written. Studio still does not commit, push, or create that repository.

**Next commit in the product repository (smaller alternative).** Commit A is the product. Commit B adds only the report. The Check requires the report's tree id to be A's tree, and the only path that differs between A and B to be the report. Product bytes are unchanged. HEAD on a clean run of B is the evidence commit. The result says B contains a report about A. It does not say B was scanned.

Both placements keep Curbpack out of the scanner's pipeline. The difference is whether the product repository is also the filing cabinet.

## What a pass would mean

For one configured report, a pass means all of the following held for the revision that was evaluated:

- the file is present and is a report the Check knows how to read;
- the tree id inside the report is the product tree under review;
- the report time is within the age the Claim allows, measured from the Check's `as_of`;
- the findings are within the limit the Claim states, for example no finding above a named severity.

A missing file, a report about another tree, a stale report, a report older than `as_of` can explain, or a finding outside the limit is a fail. A report the Check cannot read is a fail or a skip with a reason, never a pass. A dirty product worktree remains not verification of the recorded commit.

The result does not say the product meets the legal Requirement, and it does not say the product is certified.

## Acceptance, once a story exists

No story exists yet. If the decisions are accepted, the first story is one tool and one report file, with the placement chosen above. Its acceptance is observable:

- a report about the tree under review, fresh enough, inside the limit, passes;
- the same report committed so that it changes product bytes, or naming another tree, fails;
- a report older than the allowed age fails, including when the report file itself was committed recently;
- a dirty worktree is recorded as dirty and is not presented as verification of that commit;
- the Check does not invoke the scanner;
- an existing `exist`, `contents`, or Git Check on other evidence is unchanged.

## Out of scope

Translating a statute into Requirements. Deciding which Claim wording is sufficient. Running scanners, installing them, or adopting a product team's CI. Wrapping more than the one tool the first story names. Putting the report into the same commit as the scanned code by amending or rewriting history. Studio committing, stashing, branching, or pushing. A conformity assessment, a certificate, or a CE decision. A general plugin system for arbitrary tools. [EP-03](../03-ssdf-security/EPIC.md) SEC-04, which is about security scripts for this project's own development, is a different piece of work.
