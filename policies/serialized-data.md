# Serialized data policy

Read this file only when a change loads, saves, or changes the shape of a saved JSON document. It is the living rule for those documents. It does not depend on an archived epic or story.

Pack, Requirement, Claim, signature, and result fields stay in `docs/reference/packs2.md`. File homes and current keys stay in `docs/reference/workspace.md` and `docs/reference/configuration.md`. This policy decides load, convert, and save.

## Ownership

One saved document is one class. That class loads and saves its own file. No other module reads or writes that file. A change goes through the loaded object and sets `dirty`.

A file that moves into another file becomes a field of that document. A file that is removed is not a class.

An overridable document holds two instances of the same class: the user file and the project file. A reader takes the project value when that key is present, otherwise the user value, otherwise the built-in default. A writer names the target and writes only that file. The project file accepts only the keys its contract allows.

## Format version

`format_version` is an integer. It is not a Pack release `version`, not `origin.version`, and not a directory name.

A missing `format_version` is version 0. A named value that is not an integer is rejected and is not treated as version 0. A version greater than the class constant is rejected. The class is not built from that file.

When the key is stored, it is part of the version digest. A saved file that lacks the key is hashed as saved.

## Changing the shape

A new, removed, or changed key is a new format version.

- Raise the class constant by one.
- Add one convert function for that step.
- That function changes only the fields of the new version and sets `format_version` to the new constant.
- If the data is still older, the function first calls the previous convert function.
- Load converts in memory and writes nothing.
- Save writes the newest format.

Do not add a key and leave `format_version` unchanged. Do not write an older format. Do not keep a second reader for the previous shape.

When one delivery changes several keys of the same document, that delivery is one format version. The convert function adds every field of that update. The plan may still have one step per observable behavior.

## Load

1. Read at most the first 32 bytes and take only `format_version`.
2. If those bytes lack the key, use the one temporary whole-file search, still within 1 MiB. That search lives in one module.
3. Check that the input is safe to handle. Do not require the current schema yet.
4. Reject a version greater than the class constant.
5. If the version is older, run the convert chain, one step at a time.
6. Build the class from the converted dict. That construction is the current-version check.

A current file skips convert. After load, `upgraded` is true only when convert ran, and `dirty` is false. `upgraded`, `dirty`, and the load path stay in memory only.

The same load applies to a file and to a later request body.

## Save

Opening a file does not ask and does not write. Without a change there is no save.

Save writes the newest format, with `format_version` first. The caller asks before saving a dirty upgraded object. The class save does not ask. Declining does not write, and that no applies only to the current save. A no is not remembered for the rest of the session.

If the object has a load path, the person can revert from that path. After a successful save, `dirty` and `upgraded` are false.

`curbcheck --add-check` refuses an older `curbpack.json`, writes nothing, and exits non-zero.

## Keys

The current format accepts only its own keys. An unknown key is rejected. A missing required key is rejected. Convert may supply a field the older file lacked. After convert, the current validator is the check.
