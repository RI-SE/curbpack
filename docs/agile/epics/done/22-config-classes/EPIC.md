# EP-22 — A configuration is a class

**Status:** FINISHED 2026-12-22. CFG-01, CFG-02, and CFG-03 are DONE. The records are `impl/CFG-01.md`, `impl/CFG-02.md`, and `impl/CFG-03.md`. This directory is `epics/done/22-config-classes/`. Accepted 2026-12-18. On 2026-12-19 [EP-20](../../20-release-check/EPIC.md) moved ahead of this epic, so the first release can use the current loader. [EP-25](../../25-config-cleanup-ii/EPIC.md) comes after EP-20. Part (a) is [EP-23](../23-versioned-load/EPIC.md). The maintainer accepted and locked EP-23 and GEN-01 on 2026-12-19.

## What this epic does

One epic fixes the versioned classes. The parts are in this order.

a. **The generic load.** [EP-23](../23-versioned-load/EPIC.md). A safety check reads `format_version` from a short prefix. If those bytes do not contain the key, one temporary compatibility function searches the whole file. Each version converts from the one before it and returns a dict. The class is built from that dict. The class holds `upgraded`, `dirty`, and the load path in memory only. The class is the only reader and the only writer of its file. Opening does not ask. A save of an upgraded object asks first.
b. **The classes exist.** `CurbpackStudioConfig` and `CurbpackConfig` are those classes. Each one loads and saves its own files, including the format version and each translation to a newer format. A missing `format_version` is version 0.
c. **Reads go through the class.** No other module loads the studio files or `curbpack.json`. There is no scatter of load parameters.
d. **A save that follows an upgrade asks first.** The object loaded at start is the object the save checks. When that object was upgraded from an older file, the save opens a dialog asking to upgrade the file. The recommendation is to upgrade. Declining does not write the file. If the object has a load path, the person can revert from that path. If it has no load path, the in-memory object is left as it is.
e. **Saves go through the same object.** An accepted upgrade, and any later change, is written by that object. No other module writes the file.

## What was decided

A configuration is one Pydantic class in one module. That class loads and saves its own files. The file-format version and each translation to a newer format live in the class. A missing `format_version` is version 0. How a class reads that number and migrates is [EP-23](../23-versioned-load/EPIC.md).

The two configurations are:

1. **`CurbpackStudioConfig`.** It loads `~/.curbpack/curbpack-studio.json` and then `<product-repo>/curbpack-studio.json`. The two documents stay separate. A reader returns the value that applies: a project key that is present, otherwise the user value, otherwise the built-in default. A writer takes the target, user or project, and writes only that file. The project file still accepts only the allowed override keys.
2. **`CurbpackConfig`.** It is the class for `curbpack.json` at the product repository root. That file has no user overlay. Packs, claims, results, and reports for that repository come from that file. The class is the only reader and the only writer.

`app/server.py` is not that architecture. Studio settings are loose functions in `discovery/studio.py`. Several writers save `curbpack.json` without going through `CurbpackConfig`. `_claim_requirement_catalog` prefers a workspace pointer over the product file, and no page calls it.

A file whose home is not decided yet does not become a field of either class. Jobs, feedback, and extract scratch wait for that decision. Keys stay out of both classes. The homes of `open-repo.json`, `product_repos.json`, and `source_adapter.json` are [EP-21](../../21-config-file-cleanup/EPIC.md) CLN-05–CLN-07. `selection.json` goes away in CLN-08. This epic does not move them.

The rule is already stated in `docs/agile/epics/02-modularize-studio/CURBPACK_ARCHITECTURE.md` under Runtime configuration, in `docs/reference/workspace.md`, and in `docs/reference/configuration.md`. These stories keep those pages true.

## Stories

| ID | User goal | Depends on |
| --- | --- | --- |
| [GEN-01](../23-versioned-load/stories/done/GEN-01-versioned-document.md) | (a) A document reads its version from a short prefix, or from one temporary whole-file search when those bytes lack the key, and migrates one step at a time. DONE. | Accepted and locked 2026-12-19. Compatibility search authorized 2026-12-20. Load path, only reader, and upgrade-on-save authorized 2026-12-20 |
| [CFG-01](stories/done/CFG-01-studio-config-class.md) | (b, c, e) Studio settings are loaded and saved only by `CurbpackStudioConfig`. DONE. | GEN-01 |
| [CFG-02](stories/done/CFG-02-curbpack-config-owns-its-file.md) | (b, c, e) `curbpack.json` is loaded and saved only by `CurbpackConfig`. DONE. | GEN-01 |
| [CFG-03](stories/done/CFG-03-upgrade-on-save.md) | (d) A save after an in-memory upgrade asks before writing the new format. DONE. | CFG-01, CFG-02 |

## Out of scope

EP-25 CLN-01–CLN-04. Those fix Create Pack and remove `registered_sources.json` after EP-20. Choosing a home for a workspace file that is still undecided. Pack, Requirement, Claim, and report classes, which already own their documents. A new config key beyond the homes EP-21 already named. [EP-20](../../20-release-check/EPIC.md), which adds the pre-release field after this epic. Rewriting `app/server.py` beyond the calls that read or write these two configurations.
