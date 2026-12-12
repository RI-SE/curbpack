# Add a Check this installation does not ship

This page is for a product team. The Checks this build already runs are listed in [curbcheck — Which Checks run](../reference/curbcheck-cli.md#which-checks-run). What each of those asks is in [Evidence](../concepts/evidence.md). An id that is not in that list is an extra Check description.

The description is a JSON file. It names a program that is already installed. It does not contain the program. Writing that program is [Write a Check program](../development/write-a-check.md). The file format, the rejected values, and the process contract are [Extra Check descriptions](../reference/curbcheck-cli.md#extra-check-descriptions). This page is the order of work. It does not add a key.

## 1. Write the description

One file describes one Check. A version 1 file has exactly five keys: `format_version`, `id`, `command`, `args_schema`, and `remediation_hint`. `id` is a lowercase letter, then lowercase letters, digits, or `_`. `command` is one executable name: no directory, no spaces, no shell syntax. `args_schema` is the JSON Schema subset on the reference page. A keyword that page does not list is ignored, including `enum`, `pattern`, and `$ref`. `remediation_hint` is a non-empty string. A URL belongs in that text. curbcheck does not fetch it.

Of the programs this installation ships, only `curbcheck-exist` accepts an id it was not registered under. A new id whose `command` is `curbcheck-contents`, `curbcheck-git`, or `curbcheck-node` cannot pass. An id already in the shipped registry is refused.

This description reuses `curbcheck-exist` under the id `docs_exist`:

```json
{
  "format_version": 1,
  "id": "docs_exist",
  "command": "curbcheck-exist",
  "args_schema": {
    "type": "object",
    "additionalProperties": false,
    "required": ["paths"],
    "properties": {
      "paths": { "type": "array", "minItems": 1, "items": { "type": "string", "minLength": 1 } }
    }
  },
  "remediation_hint": "Install curbcheck so that curbcheck-exist is on PATH."
}
```

Save that object as its own file, for example `docs_exist.json`, outside the product repository or anywhere you can pass as a path. The next command copies it in.

## 2. Register it

From a product repository that already has `curbpack.json`:

```sh
curbcheck --add-check docs_exist.json --repo /path/to/your/product-repo
```

`python3 -m checks` accepts the same flag. The command validates the file, writes `check_configs/docs_exist.json`, and adds that relative path to `curbpack.json` `check_configs`. Both files are JSON with sorted keys and two-space indentation. The same id replaces that file and keeps its place in the list. No Check runs, and git is not invoked.

A path in `check_configs` is relative to the repository. It is not absolute and has no `..` segment. When the key is absent, there are no extra files. The shipped registry is still read first. A listed id does not replace a shipped id. Two files that describe the same id: the first listed file wins.

A rejected description exits 1, writes nothing, and leaves the repository as it was. A bad listed file on a later run stops before any Check program starts and before a run-result file is written. The message names the file.

## 3. Name it on the Claim

A Claim `checks[]` entry stays `{ "check", "args" }`. No Claim field is added. One entry for the description above:

```json
{ "check": "docs_exist", "args": { "paths": ["SECURITY.md"] } }
```

`args` must match that description's `args_schema`. Paths in `args` are relative to the repository. Put the entry in the Claim file under `claims_dir`. The rest of the Claim stays as [Packs v2](../reference/packs2.md) defines it.

## 4. Run it

```sh
curbcheck --repo /path/to/your/product-repo
```

The runner starts `<command> <check-id> --repo <absolute path> --args <json>` in an empty temporary directory. Apart from this installation's own `checks/bin`, a program that resolves inside the product repository is refused. That refusal, or a program that cannot be started, is `fail`. The detail says the tool is unavailable, and the file's `remediation_hint` is copied onto that result unchanged. A program that starts and returns its own `fail` keeps the program's detail and the program's hint.

Trust the `command` you write. It can name any program on the child's `PATH`, including a launcher such as `npx`. curbcheck does not install it and does not load Check code from the repository.

## Studio

`curbcheck` reads `check_configs`. Studio does not, yet.

A save of **Current Project** writes `curbpack.json` from a fixed list of keys and leaves `check_configs` out. The description file can still be on disk. The next run does not read it until the path is listed again.

A Claim page loads Checks from the shipped registry only. A Claim that names a listed id fails to load there with `unknown check type`. Discovery's check save uses that same shipped list.

Add the description and the Claim entry as files, and run `curbcheck`. Do not expect the Check page, the Claim editor, or **Current Project** to keep this setup.

## CI

The job's `PATH` must contain `command` before `curbcheck` starts. The pipeline examples in [CI/CD](ci-cd.md) do not install extra programs. A missing program fails that Check and copies `remediation_hint`. The other Checks still run.
