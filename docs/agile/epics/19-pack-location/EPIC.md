# EP-19 — Where a Pack is read

**Status:** Proposed 2026-12-17 for the product owner to accept, reject, or narrow. This page is not authorization to implement. No story is opened until the decisions below are accepted. A contract change returns here before any story is written.

VL-01 stays in force until a later story, after these decisions, says otherwise. [EP-15 Update Pack](../15-update-pack/EPIC.md) is not this epic and is not started by it.

## What to decide

Twelve choices. The proposal under each one is a starting point, not a decision. Rejecting (1) or (2) stops the epic. The others can be narrowed.

1. **An owned Requirement is written in the product repository, not into the publisher checkout.** Project A takes Requirement X. Project B takes Requirement Y. Every Requirement neither project has taken is read from the publisher. The publisher tree is not the place a product writes. Writing into a shared checkout would make A's edit the file B reads.
2. **Taking ownership copies that one Requirement.** The rest of the Pack is not copied. Copying the whole Pack, which is what [VL-01](../done/11-pack-version-lifecycle/stories/done/VL-01-fork-pack-req-at-edit.md) does today, freezes every Requirement at the copy. A read-only publisher does not block this. The write goes to the product repository.
3. **The publisher location is a directory that is already on disk, plus one git ref.** The ref is a branch or a commit. A branch means the Requirements the product does not own are whatever that branch points at when the run reads them. A commit means those Requirements stay put until a person changes the ref. The first slice does not clone, fetch, or check out. `file://` and `https://` are not locations.
4. **The publisher bytes are the tree at that ref.** A dirty worktree in the publisher checkout is not what the run reads. The product's own owned Requirements are the files in the product repository, dirty or not. Dirty there is the product's git status. Curbpack does not commit it.
5. **`packs_dir/<pack-id>/<version>/` remains how a Pack with no location is found.** Today's files keep loading. A Pack that has a location is not also loaded from that directory. The version segment is not how two projects hold two releases. `version` inside `pack.json` stays the publisher's hand-set label. It is not a git commit and it does not select bytes.
6. **The next format version is 2 for every document that shares the chain.** `curbpack.json` is the file whose fields change. Pack, Requirement, Claim, run result, review items, review report, and remedy report get a 1-to-2 step that sets `format_version` and changes no other field. Splitting a separate version number per document is a larger contract change and is not this proposal.
7. **Owned Requirements live in a directory the product repository owns, one file per taken Requirement, keyed by namespace and pack id.** The proposed path is `<packs_dir>/owned/<namespace>/<pack-id>/<requirement-id>.json`. Namespace is in the path because pack id alone collides. The directory is not a second `<version>` release.
8. **Two selected Packs may share a pack id when their namespaces differ.** The selection identity is namespace plus pack id. The same pair twice is an error. A pack id is still not a path.
9. **`requirements` and `exclude_requirements` stay flat id lists.** A location does not move them onto the Pack entry. The same requirement id in two selected Packs stops the run. The identity that binds a Claim stays namespace, pack id, and requirement id, plus `requirement_digest`.
10. **A publisher path may sit outside the product repository.** It may be absolute or contain `..`. That exception is the location field only. Pack ids, `packs_dir`, `claims_dir`, `results_dir`, `reports_dir`, and `check_configs` stay repository-relative and still reject `..`. [SEC-02](../03-ssdf-security/stories/done/SEC-02-confine-pack-selection.md) still rejects a pack id that is not one directory name.
11. **The run does not seal the mix.** Publisher Requirements keep the signatures on the bytes read at the ref. An owned Requirement is unsigned until someone in the product signs it. `origin` names the publisher Requirement it was taken from. The run result records, for each Requirement it read, whether the bytes came from the publisher ref or from the owned file, and the digest of those bytes. No new seal covers the combination.
12. **No network and no credentials.** `curbpack.json` holds a path and a ref. It does not hold a token, a password, or a URL that curbcheck fetches. A missing checkout, or a ref that is not in that checkout, fails the run before a result file.

## The situation this epic is about

A company has many product repositories. CRA lives in one git repository. A house Pack lives in another. Each product also has Requirements it has changed and does not want replaced. Those three are not the same directory.

Today `curbpack.json` lists pack ids. The bytes are the single directory `<packs_dir>/<pack-id>/<version>/`. The version in use is `version` on that `pack.json`. Nothing fetches. Two projects that need two releases each carry their own copy. Two namespaces with the same pack id do not both fit, because the directory name is the pack id and a second version directory is an error.

Editing a Pack from another namespace copies the whole Pack into the product and leaves the source directory unchanged. After that copy, the product no longer sees a newer publisher Requirement unless someone brings the bytes in again.

## What a product repository would contain

One Pack entry names where the publisher bytes are. The product repository stores only the Requirements it has taken.

```text
Publisher checkout (read at the named ref)
  CRA requirement X at the ref
  CRA requirement Y at the ref
  CRA requirement Z at the ref

Product A
  owns X
  reads Y and Z from the publisher ref

Product B
  owns Y
  reads X and Z from the publisher ref
```

A later move of a branch ref changes Y and Z for product A, and X and Z for product B. The owned file does not move. Claims that were bound to a publisher digest that no longer matches are the affected Claims already described by [VL-06](../done/11-pack-version-lifecycle/stories/done/VL-06-review-aff-claims-at-req-chng.md). This epic does not add a second claim rule.

Taking ownership is explicit, one Requirement, and it writes one file. Cancel writes nothing. The publisher checkout is not modified. There is no second copy whose path the person has to choose.

## Format version 2

[FMT-01](../done/15-file-format-versions/stories/done/FMT-01-version-and-upgrade-chain.md) is the chain. Production has one step, 0 to 1, and that step only sets `format_version`. Load of a version greater than 1 is rejected and the file is left as it is. `validate_format_version` accepts an absent key or the integer 1.

The extension point is a new step, 1 to 2, registered beside that one, plus the current version becoming 2. It is the step the format epic left for a later story. It is not already wired.

`version_digest` ignores `format_version`. A 1-to-2 step that only sets the key does not change a Requirement digest. The `curbpack.json` step is the one that changes a field: a `packs` array of ids stays readable, and in memory each id is an entry with no location, which means the directory under `packs_dir` as today. Saving a file that was opened and not converted stays on the rule FMT-01 already has: a normal save does not bump an old file by itself. Convert writes version 2 for the file the person converts.

Studio's save of `curbpack.json` rebuilds the file from the form. A new field that the save does not copy will disappear, which is what happens to `check_configs` today. The story that writes the new entry has to round-trip location and ref. That is a requirement of the story, not a separate product choice.

## What stays

- Pack identity is namespace plus pack id. Requirement identity is namespace, pack id, and requirement id.
- `pack.json` `version` is the publisher's label, set by hand. Git history is the history of the files. Curbpack does not commit, stash, branch, or push.
- A Claim binds to `requirement_digest` of the bytes it names.
- Import of a ZIP still writes a Pack into `packs_dir` when the entry has no location. Export still writes a Pack directory. Neither becomes a git remote.
- `namespace_base` still names the namespace a Pack or Requirement receives when this product takes it: `namespace_base` plus the Pack name.

## Acceptance, once a story exists

No story exists yet. If the decisions are accepted, the stories open in this order.

| Order | Story | Observable result |
| --- | --- | --- |
| 1 | Format 1 to 2 | An old `curbpack.json` loads in memory as version 2 with pack ids and no locations. A file whose `format_version` is greater than 2 is rejected and not written. Other document kinds load and, on convert, store `format_version` 2 with no other field change. |
| 2 | Read a publisher ref | A Pack entry with a path and a ref reads Requirements from that git tree. A missing path, a ref the checkout does not have, or a dirty publisher worktree does not change which bytes are read. The dirty publisher worktree is not the source. |
| 3 | Own one Requirement | Confirming ownership writes one Requirement file in the product repository, sets namespace and origin, and drops `signed`. The publisher checkout is unchanged. The other Requirements in that Pack are still read from the ref. Cancel writes nothing. |
| 4 | Two products | Product A owns X and product B owns Y against the same publisher ref. A's run reads A's X and the publisher's Y. B's run reads B's Y and the publisher's X. |
| 5 | Run result | The result names, per Requirement, publisher-or-owned and the digest. A Claim bound to the previous publisher digest is not silently rebound when the ref moves. |

A Pack with no location still runs from `<packs_dir>/<pack-id>/<version>/`, including a second version directory being an error, as today.

## Out of scope

Cloning, fetching, or checking out a repository. `file://` and `https://` locations. A git hash on each Requirement. A seal over the mix of publisher bytes and owned bytes. Studio publishing to a remote, choosing who may see a repository, or committing the dirty product tree. Rewriting [VL-01](../done/11-pack-version-lifecycle/stories/done/VL-01-fork-pack-req-at-edit.md) in place. The Update Pack page and its three-way apply. Turning `docs/ssdf/harness.md` into a Pack. A central namespace server. Automatic claim rebinding.
