# change-impact 0.1: reviewed implementation plan

Research question: can deterministic diff observations identify changes worth
reassessing? This standalone experiment is neither a scanner nor a release gate.
It does not modify Studio, curbcheck, existing test commands, or CI.

1. Isolate the package, CLI, standard-library runtime, unittest suite and schema
   documentation here. No network lookups, LLM runtime, product imports or database.
2. Parse unified diff text independently of Git. Preserve paths on both sides,
   line coordinates, added/deleted text, rename metadata, binary and empty diffs.
   Reject malformed input; distinguish unsupported content from no findings.
3. Implement six detector families: dependency manifests/locks, CI, deployment,
   named security configurations, test changes and heuristic sensitive paths.
   Prefer a narrower observation (e.g. lock entry changed) when a fragment does
   not prove the dependency identity/scope. Keep evidence, possible impacts and
   suggested checks separate. Isolate detector exceptions.
4. Support working tree against HEAD or one revision, two revisions, diff file,
   stdin and non-merge history (including root commits). Use read-only Git
   arguments, report excluded untracked files for working tree comparisons.
   JSON schema 0.1.0; history stays JSONL and continues with per-commit error
   records. No human-readable diagnostics on stdout.
5. Test exact observations, near misses, parser edge cases, CLI input modes,
   failure handling, Git state preservation, and a golden report. Verify against
   a bounded real history and inspect evidence. No claim of precision or recall
   without human labels. Document commands, schema and known limits.

Review changes to the draft: use the repository's unittest convention, keep all
files local to this tool, omit numeric confidence, make untracked treatment
explicit, and bound the experiment to available history (the checkout had 160
reachable commits at review; `HEAD~200` is not a valid baseline here). Manual
labels are evaluation data, not acceptance criteria for implementing a detector.
