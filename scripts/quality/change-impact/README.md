# change-impact

Which parts of a change might need another look? This offline experiment reads
a two-way unified diff and reports evidence, not vulnerabilities or approvals.
It is independent of Studio and is not part of CI.

## Run from the repository root

Python 3.9+; Git is needed only for Git inputs. No installation is required:

```sh
export PYTHONPATH="$PWD/scripts/quality/change-impact/src"
python3 -m change_impact                            # tracked working tree vs HEAD
python3 -m change_impact HEAD~1                      # working tree vs a revision
python3 -m change_impact HEAD~1 HEAD                 # compare two commits
python3 -m change_impact --diff scripts/quality/change-impact/tests/fixtures/golden_sample.diff --pretty
git diff HEAD | python3 -m change_impact --stdin
python3 -m change_impact history HEAD~20..HEAD --output /tmp/change-impact-20.jsonl
python3 -m change_impact history --all               # all refs, excludes merges
python3 -m change_impact --sensitive-path 'billing/**' HEAD~1 HEAD
python3 -m unittest discover -s scripts/quality/change-impact/tests
```

Alternatively install with `python3 -m pip install ./scripts/quality/change-impact`
in a virtual environment and use `change-impact` instead of `python3 -m change_impact`.
For direct Python use: `from change_impact.analyse import analyse`, then
`report = analyse(diff_text)`. No repository is needed for that call.

## How to read the code

Start at `src/change_impact/analyse.py`: parse the text, call the functions
listed in `detectors/__init__.py`, then summarise the returned observations.
`diff_parser.py` tracks the old and new sides of each hunk. Only `git_source.py`
talks to Git; `cli.py` selects the input and writes the result. The tests use
ordinary `unittest`, synthetic diffs and temporary Git repositories.

The rules cover Python/npm/.NET dependencies, CI configuration, containers and
deployment, named security configurations, selected changes to tests, and changes
in sensitive areas. The last category is explicitly heuristic. The rules don't
execute changed code, resolve packages, or determine whether evidence is still
valid. Local Git hooks, changes in application semantics, and changes outside
the recognised formats can go unnoticed. A hunk may omit a manifest section
header or test context. Renaming or moving code can look like removing it.

## Outgoing Python dependencies

`functional-dependency` is separate from package dependency changes. It measures
changes in **which names a changed Python file imports** and **which imported
targets its functions call**. Git inputs compare the old and new source of
changed `.py` files without importing them. For example, changing
`from legacy import verify` to `from signing import verify` changes the outgoing
edge from `check → legacy.verify` to `check → signing.verify` even when the
line `return verify(data)` in `check` has not changed. The import diff is the
evidence. Calling the same target twice in `check` is still one relationship.

Filter the JSON by `category`; the `relation` object describes the change:

```sh
python3 -m change_impact HEAD~1 HEAD |
  jq '.findings[] | select(.category == "functional-dependency") | .relation'
```

For imports, look at `scope`, `target` and `alias`; for calls, `file`, `caller`
and `callee`. Both have `action` (`added` or `removed`) and `context`.
With `--stdin` or `--diff`, a fragment may only support a `partial-diff`
observation. Check `limitations` before interpreting missing findings.
These are static, outgoing relationships, not counts of executions, a list of
incoming callers across the repo, or proof of a runtime target. The detector
doesn't infer the type of `obj` in `obj.method()` or resolve dynamic imports.

## Output contract (schema `0.1.0`)

- `source`: input `type`; for Git, repository basename and resolved `from`/`to`.
  `to: "working-tree"` includes staged and unstaged tracked changes together;
  `dirty` describes changes relative to HEAD. `excluded_untracked` lists
  non-ignored untracked paths, **not** their contents. History assigns `commit`
  and uses a null `from` for a root commit.
- `summary`: number of file diffs, findings, and highest reassessment priority
  (`info < low < medium < high < critical`, or null for no findings).
- `findings`: each includes a stable `id`, `category`, `title`, `detection`
  (`deterministic` or `heuristic`), and `severity`. `evidence` names the file,
  line (old for `-`, new for `+`, null for file metadata), observed `change`
  and explanatory `detail`. `possible_impacts` and `suggested_checks` are
  hypotheses and follow-ups, not observations. No numeric confidence is assigned.
- `limitations` and `errors`: binary contents are not inspected; detector failures
  are recorded without suppressing results from the other detectors.
- History emits one compact JSON object per non-merge commit in oldest-first
  topological order, including roots. A per-commit failure has an additional
  `error` object with stage, type and message. Do not count it as a negative.
  `--pretty` does not break JSONL framing. Fatal input errors exit non-zero;
  diagnostics go to stderr. Check record errors even when the command succeeds.

The [synthetic diff](tests/fixtures/golden_sample.diff) and its
[complete expected report](tests/fixtures/golden_report.json) illustrate the
distinction: the added `requests>=2.32` declaration on line 19 is evidence;
additional transitive dependencies are only a possible impact. The PNG in the
same diff counts as a changed file, not inspected content.

## First Curbpack run

Before the outgoing Python dependency detector was added, at `c301300aae` the latest 20 commits produced 50 findings across 6 commits;
32 came from `3a2859cb96` alone. Over all 160 reachable non-merge commits, 37
had findings (127 in total), 123 had none, and no commit or detector failed.
By category: testing 76, supply-chain 17, deployment 15, delivery 10,
security-config 5, security-sensitive-code 4. By reassessment priority:
48 high, 78 medium, 1 low.

Two spot checks illustrate why both positive and negative samples need review:
`b881a86` flagged `common/signing.py`, but the actual edit in that file was
to a docstring. Conversely, `6761f6a` introduced a pre-push guard and got no
finding: local Git hooks are outside the CI path rules. These are measurements
of rule coverage, not estimates of accuracy. A human-labelled evaluation of
whether reassessment was warranted remains open.
