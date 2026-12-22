# EP-23 — A saved document loads by version

**Status:** FINISHED 2026-12-22. [GEN-01](stories/done/GEN-01-versioned-document.md) is DONE. The record is `impl/GEN-01.md`. This directory is `epics/done/23-versioned-load/`. Accepted and locked 2026-12-19 by the maintainer. Copilot judged the epic and GEN-01 LEVEL 1 the same day. On 2026-12-20 the maintainer authorized a temporary compatibility search when the first 32 bytes do not contain `format_version`, locked in-memory `upgraded` and `dirty` on the Pydantic class, kept the load path on the object, made the class the only reader and writer of its file, and moved the upgrade question from open to save. On 2026-12-21 the maintainer decided that a stored `format_version` is part of the version digest when that field is present in the saved representation. A saved file that lacks the key is hashed as saved. This page is part (a) of [EP-22](../../22-config-classes/EPIC.md). The architecture below is locked. A later change returns here before any story. Parts (b) through (e) of EP-22 may be planned after this lock. They are not started by it.

## Locked architecture

Locked 2026-12-19.

- One saved document is one Pydantic class. The class loads and saves its own file. No other module reads or writes that file.
- The loaded object is kept. A change goes through that object. Assignment uses the same setter. The setter sets `dirty`.
- The class owns its format version and each convert function. There is no central migration table and no second migration framework.
- Each convert function owns one version step, calls the previous step when the data is still older, and returns a plain dict.
- The class is built from that dict. That construction is the current-version validation.
- A missing `format_version` is version 0. A named `format_version` that is not an integer is rejected. A version greater than the class constant is rejected.
- The reader takes the integer from the first 32 bytes when those bytes contain `format_version`. If those bytes do not contain the key, one temporary compatibility function searches the whole file, still within 1 MiB. That function lives in one module. A later story removes it.
- The class holds `upgraded`, `dirty`, and the load path in memory only. Convert sets `upgraded`. Create starts `dirty` and not `upgraded`. Seal and any other in-memory change set `dirty`. A load from a file keeps that path. A later FastAPI body has no disk path. None of those values is written to the file.
- A signed document that was converted in memory and is not dirty stays signed. A stored `format_version` is part of the version digest of the saved representation. A saved file that lacks the key is hashed as saved. A change to a signed object removes `signed`. Seal adds `signed` and sets `dirty`.
- Opening a file does not ask and does not write. Without a change there is no save. The caller that writes to disk gives the path. Save writes the newest format, with `format_version` first. Nothing is written in an older format. The caller asks before a save of a dirty upgraded object. `Document.save` writes from `dirty` and `upgraded` and does not ask. The dialog recommends the upgrade. Declining does not write, and that no applies only to the current save. If the object has a load path, the person can revert, and revert loads the object again from that path. If the object has no load path, revert is not offered and the in-memory object is left as it is. A diff view is later. After a successful save, `dirty` and `upgraded` are false. The dialog may offer a checkbox that remembers an accepted upgrade for the rest of the Studio process. If that box is checked and the person accepts, that process asks only once and later dirty upgraded saves write the newest format. A later start of the process asks again. On 2026-12-21 the maintainer decided that a no is not remembered for the rest of the session.
- Seal saves every document that receives a seal in that action, each by its own class, in the newest format, by the same save procedure. Pack Seal saves `pack.json` and does not write Requirement files. Review Sign saves the report and `review-report_<tid>.items.json`, and keeps today's `review_locked` write on `review_items.json`. Sign Off keeps today's `remedy_locked` write on that file. When a signed report has `remove_retired_checks` true, Sign still updates the Claim files that report named.
- `curbcheck --add-check` refuses an older `curbpack.json`. It writes nothing and exits non-zero. The message says the file must be updated.
- The same load applies to a file and to a later FastAPI body.

## The general case

One saved document is one Pydantic class. The class loads and saves its own file. There is no central migration table.

`format_version` is an integer. A missing key is version 0. The class has a constant for the version it writes.

Load does these steps and no others:

1. Read a bounded prefix and take only the version number. If the first 32 bytes do not contain `format_version`, call the one temporary compatibility search of the whole file.
2. Check that the incoming value is safe to handle. This check does not require the current schema.
3. If the version is greater than the class constant, reject the file. Do not construct the class.
4. If the version is older than the class constant, call that class's convert function for the current version.
5. That function, if the data is still older, calls the previous convert function. Each function owns only the step from the version before it.
6. The function adds or transforms the fields that belong to its version and returns a plain dict.
7. The class builds itself from that dict. That construction is the validation against the current version.

A file that is already the current version skips the convert functions. The dict still passes through the class constructor. After load, `upgraded` is true only when a convert function ran, and `dirty` is false. A load from a file keeps that path on the object. Create starts `dirty` and not `upgraded`. Seal sets `dirty`. Opening does not ask and does not write.

Without a change there is no save. The caller that writes to disk gives the path. Save writes the newest format. `format_version` is the first key, so the next load can read it from the prefix. Nothing is written in an older format. The in-memory flags and the load path stay off the file. A save of a dirty upgraded object asks first. Declining does not write. If the object has a load path, the person can revert from that path. If it has no load path, the in-memory object is left as it is. After a successful save, `dirty` and `upgraded` are false.

The class has this shape. The version is the integer `format_version`. A missing key is 0. `convert_0_to_1` adds only the fields introduced at version 1 and returns a dict. `convert_1_to_2` calls `convert_0_to_1` when the data is still older than 1, then adds only the fields of version 2. `load` calls the newest function. No central table walks the steps.

```python
class MyConfig:
    VERSION = 2

    @classmethod
    def load(cls, incoming):
        data = validate_safe_input(incoming)
        if "format_version" not in data:
            data = dict(data)
            data["format_version"] = 0
        if data["format_version"] > cls.VERSION:
            raise ValueError("format_version")
        if data["format_version"] < cls.VERSION:
            data = cls.convert_1_to_2(data)
        return cls(**data)

    @staticmethod
    def convert_0_to_1(data):
        # Oldest step. Adds only the fields introduced at version 1.
        data = dict(data)
        data["format_version"] = 1
        return data

    @staticmethod
    def convert_1_to_2(data):
        if data["format_version"] < 1:
            data = MyConfig.convert_0_to_1(data)
        data = dict(data)
        data["new_field"] = "default"
        data["format_version"] = 2
        return data
```

The class above is the example of the chain. `new_field` is not a field of a saved Curbpack document.

## Every saved document

The file homes were decided on the canvas and recorded in [EP-21](../../21-config-file-cleanup/EPIC.md). Each file that remains its own document is one class with the load above. A file that moves into another file is a field of that class. A file that is removed is not a class.

| Document | Class |
| --- | --- |
| `~/.curbpack/curbpack-studio.json` and `<product>/curbpack-studio.json` | `CurbpackStudioConfig`. The two files stay separate. `open-repo.json` and `product_repos.json` become fields of the user file. `source_adapter.json` becomes a field of the product file. |
| `<product>/curbpack.json` | `CurbpackConfig`. No user overlay. |
| `packs/<id>/<version>/pack.json` | The pack class. |
| `<requirement-id>.json` in the pack directory | The requirement class. |
| `<claim-id>.json` in `claims_dir` | The claim class. |
| `run-result_<tid>.json` | The run-result class. |
| `<run>.files.json` | Its own class. It is not a field of the run result. |
| `review_items.json`, `review-report_<tid>.json`, `review-report_<tid>.items.json`, `remedy-report_<tid>.json` | One class each. |
| `discover-feedback/…`, `jobs/<job-id>.json`, `jobs/try-discovery-…` | One class each. |
| `sourcechart.json` and `llm.json` in the extract work directory | One class each. |
| `workspace/keys/keys.json` | Its own class. It is not a field of either configuration. |
| `~/.curbpack/check_configs/<id>.json` | Its own class. Not in the product repository. |

`registered_sources.json` is removed in EP-25. `selection.json` is removed in EP-21. They get no class. `provisions.json` and `coverage.json` have no home yet, so they get no class until that home is decided.

### The prefix

The first key is `format_version`. The reader looks at no more than 32 bytes, enough for `{"format_version":` and the integer. It parses that integer and nothing else in the prefix. If those bytes do not contain `format_version`, one temporary compatibility function searches the whole file, still under the existing bound of 1 MiB. That function lives in one module. No document class copies it. A later story removes it, so the reader stays on the prefix. A file that has no `format_version` key is version 0. That is the old file. A file that names `format_version` and does not yield an integer is rejected. A truncated value, a string, a boolean, and a missing number are that case. Those files are not version 0. A file whose `format_version` is greater than the class constant is rejected. The class is not built from that file. When the prefix yielded the number, the rest of the file is read only after that number, and only under the existing bound of 1 MiB.

The same prefix is what a later FastAPI body uses. The route does not bind the body to the current model until the convert functions have returned the dict.

## What this replaces

The eight document classes delegate `format_steps` to `PRODUCTION_FORMAT_STEPS` in `common/store.py`. `_shape` calls the current validator before `upgrade_format_0_to_1`. That function sets `format_version` to 1 and changes no other field. This epic changes that order: the convert functions run first and return a dict, and the class is built after that. It is not a rewrite of the current validator-first load. Studio settings, jobs, feedback, extract scratch, keys, and check descriptions have no such class. This epic is the load for every saved document in the table above, not only those eight. No second migration framework sits beside the class.

## Later, not in the first story

An overridable document is a holder of two instances of the same class, the user file and the project file. A reader takes a key from the project instance when that key is present, otherwise from the user instance. A writer is told which instance to write, user or project, and writes only that file. Each instance loads through the general case above. That holder is not specified further in this epic.

## Stories

| ID | User goal | Depends on |
| --- | --- | --- |
| [GEN-01](stories/done/GEN-01-versioned-document.md) | A saved document reads its version from a short prefix, migrates one step at a time, and returns the class. DONE. | — |

## Out of scope

Choosing a home. That record is EP-21. Implementing the override holder. A new Packs v2 field. A second migration engine beside the class. A class for `provisions.json` or `coverage.json` before their home is decided.
