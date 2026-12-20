# Configuration

[Workspace](workspace.md) decides where product and Studio config live, which keys exist, and the on-disk paths. [Packs v2](packs2.md) §2.3 decides how `curbpack.json` selects packs and requirements, and how `search_hints` merges. This page repeats that contract. It does not add a key or a path.

`curbpack.json` sits at the product repository root. Studio settings are the user file `~/.curbpack/curbpack-studio.json` and the product file `<product-repo>/curbpack-studio.json`. A project key that is present replaces the user value for that field only.

One configuration is one Pydantic class, and that class loads and saves its own files. `CurbpackStudioConfig` loads the user file and then the project file, keeps the two documents apart, and upgrades each file's format on load. A reader returns the value that applies. A writer names the target, user or project, and writes only that file. `CurbpackConfig` is the class for `curbpack.json`. That file has no user overlay.

| File | Read by | Job |
|------|---------|-----|
| `curbpack.json` | `curbcheck`, Studio Check / Compile / Discover | Pack selection, requirement exclude/include, `search_hints`, directory paths for packs / claims / results / reports |
| `~/.curbpack/curbpack-studio.json` | Studio | User settings: bind, model, prompts, paths, `format_version`, `installation`, and `releases` |
| `<product-repo>/curbpack-studio.json` | Studio | Allowed project overrides only |

`model.api_key` is empty or a `$NAME` placeholder. The value is read from `~/.curbpack/.env`. A missing name yields an empty key. A literal key is rejected and not written. The key is sent only when the effective `model.endpoint` comes from the user file.

`curbpack.json` is not JSON-sealed. It is covered by git (optionally signed commits). Studio import verifies the pack/requirement seal before writing into `packs_dir`. `.curbpack.json` is not `curbpack.json`.

## `curbpack.json`

Missing file: Studio asks whether to create one; `curbcheck` stops.

A created file lists every required key below with concrete values. `format_version` is optional, and a created file omits it. A present `1` is that integer and is accepted. Readers use the file as written. A missing required key is rejected, and so is an unknown key, before a run file is written. The key `hunt` is not accepted. Accepted keys are only the fields in the table.

Selection mode is exactly one of: `exclude_requirements`, or `requirements`, or neither (all requirements in `packs`). A file that sets both `requirements` and `exclude_requirements` is rejected.

### Fields

| Field | Required | Created-file value | Meaning |
|-------|----------|--------------------|---------|
| `packs` | yes | pack ids ticked in the dialog | Pack ids. On disk: `<packs_dir>/<pack-id>/<pack-version>/`. That directory's `pack.json` carries the same `id` and `version`. |
| `exclude_requirements` | no | requirement ids left unticked in the dialog | Removed from the selected packs. |
| `requirements` | no | omitted; hand/CLI only | Only these requirement ids. Each id belongs to a selected pack. |
| `search_hints` | yes | see example | Shared discovery scope. |
| `packs_dir` | yes | `"curbpack/packs"` | Relative to the repo. Pack tree: `<packs_dir>/<pack-id>/<pack-version>/pack.json` plus requirement `*.json` in that version directory. |
| `claims_dir` | yes | `"curbpack/claims"` | Claim `*.json` directly in this directory: `<claims_dir>/<claim-id>.json`. |
| `results_dir` | yes | `".curbpack"` | Directory for run-result JSON when JSON output is requested. |
| `reports_dir` | yes | `"curbpack/reports"` | Directory for review-report JSON from Compile / Review. |
| `namespace_base` | yes | `"RISE"` | Publisher base namespace. A new Pack namespace is this value, a slash, and the Pack `name`. |
| `format_version` | no | omitted | Integer contract version of this file. Absent means version 0 and is accepted. The only present value accepted is `1`. It is not a pack release version. |
| `check_configs` | no | omitted | Array of repository-relative paths to [extra Check descriptions](curbcheck-cli.md#extra-check-descriptions). Absent means no extra files. |

`packs` lists pack ids. It does not list versions. The version in use is `version` on the local `pack.json` for that id. Keeping that file is what makes the choice reproducible. A newer publication is visible when its `pack.json` has reached `packs_dir`. Nothing fetches one.

Each of `packs_dir`, `claims_dir`, `results_dir`, and `reports_dir` is its own required field. Docs and code resolve those strings. There is no single `curbpack` directory key, and temp is not a field of this file.

**Dialog → file:** packs and requirements as checkboxes. Ticked packs → `packs`. Unticked requirements → `exclude_requirements`.

### `search_hints`

The object is the one [Packs v2](packs2.md) §2.3 uses: `sources`, `exclude_path_globs`, and `prefer_path_globs`.

Search merge: the repository `search_hints`, then that requirement's `discovery_hints` ([Packs v2](packs2.md) §2.7). A requirement that sets `sources` uses that list. Otherwise the repository `search_hints` list is used.

### Example (created / checked-in)

```json
{
  "packs": ["house-policy", "cra-baseline"],
  "exclude_requirements": [
    "CRA-ART14-PATH"
  ],
  "search_hints": {
    "sources": [
      { "source": "documents" },
      { "source": "git" }
    ],
    "exclude_path_globs": [
      "**/node_modules/**",
      "**/.git/**",
      "**/dist/**",
      "**/build/**"
    ],
    "prefer_path_globs": [
      "**/docs/**",
      "**/SECURITY*",
      "**/README*"
    ]
  },
  "packs_dir": "curbpack/packs",
  "claims_dir": "curbpack/claims",
  "results_dir": ".curbpack",
  "reports_dir": "curbpack/reports",
  "namespace_base": "RISE"
}
```

Semantics: evaluate all requirements whose pack is in `packs`, minus `exclude_requirements`.

Explicit include, hand/CLI only. A real file still carries every required key:

```json
{
  "packs": ["house-policy"],
  "requirements": [
    "HOUSE-SECURITY-REPORTING",
    "HOUSE-SECURITY-TXT"
  ],
  "search_hints": {
    "sources": [
      { "source": "documents" },
      { "source": "git" }
    ],
    "exclude_path_globs": ["**/node_modules/**"]
  },
  "packs_dir": "curbpack/packs",
  "claims_dir": "curbpack/claims",
  "results_dir": ".curbpack",
  "reports_dir": "curbpack/reports",
  "namespace_base": "RISE"
}
```

Semantics: only these requirement ids. Each belongs to a selected pack.

With the created file:

| Kind | Path |
|------|------|
| Pack | `<repo>/curbpack/packs/cra-baseline/1.0.0/pack.json` |
| Claim | `<repo>/curbpack/claims/claim-house-security-md.json` |
| Run result (JSON requested) | `<repo>/.curbpack/run-result_<YYYYMMDDTHHMMSSZ>.json` |
| Review report | `<repo>/curbpack/reports/review-report_<YYYYMMDDTHHMMSSZ>.json` |
| Studio Check | `<results_dir>/run-result_<YYYYMMDDTHHMMSSZ>/` with `run-result.json`, `review_items.json`, `review-report_<YYYYMMDDTHHMMSSZ>.json`, and `remedy-report_<YYYYMMDDTHHMMSSZ>.json` |

`"results_dir": "artifacts/check"` writes the run under `<repo>/artifacts/check/…`. Same contract.

### What the run reads

For each id in `packs`, load `<packs_dir>/<pack-id>/<pack-version>/pack.json` and the other `*.json` files in that version directory. Those files are the Requirements. The shape of `pack.json` is [Packs v2](packs2.md). The version the run records is `version` on that `pack.json`.

Claims are `<claims_dir>/<claim-id>.json`. Run-result and review-report paths are the table above. Object shape of the run result: [Outputs — Run result](outputs.md#run-result). Output channels: [Workspace](workspace.md) §3. The command as shipped: [curbcheck](curbcheck-cli.md).

| Channel | Behaviour of [curbcheck](curbcheck-cli.md) |
|---------|--------------------------------------------------|
| stdout | Human-readable summary (claim/check pass\|fail\|skipped, `detail` when present). |
| `-j` / `--json` | Also write `{results_dir}/run-result_<UTC>.json`. New file per run. |
| `-o` / `--out PATH` | Also write that JSON to `PATH` (relative or absolute). Parent dirs created when permitted. |

`-o PATH` always writes the run-result JSON object. Compile copies the run-result object into the review report under `reports_dir` as `review-report_<UTC>.json`. Report fields: `run_result`, `requirements`, `claims`, `appendix`, and when recorded `decision` / `signed`.

## `curbpack-studio.json`

The user file holds the blocks below. While it is absent, Studio uses these created-file values (`127.0.0.1:8770`, Ollama `http://127.0.0.1:11434`, model `qwen3-coder:30b`, adapter prompts, workspace keys). A missing `format_version` loads as version 0. A missing `releases.check_for_updates` or `releases.include_prerelease` loads as `true`. Load does not rewrite the file. A missing `installation` block invents no tag.

The product file may contain only `model.endpoint`, `model.name`, `model.temperature`, `prompts.interpret`, `prompts.discovery_hints`, `paths.extract_work_dir`, and `researcher_mode`. Any other field is an error that names every such field and says it belongs in the user file. The product file cannot set `format_version`, `installation`, or `releases`.

`bind` comes from the user file unless `--host` or `--port` is present for that process. An omitted flag does not replace the user file. The product file cannot set `bind`. `paths.temp_dir` and `paths.keys_file` have no reader in this change. Signing keeps the workspace `keys/` directory.

Studio may offer to create the file. A Studio save writes `format_version` 1 and both release keys. A successful install writes `installation` and keeps existing user settings. The created values match today's:

```json
{
  "format_version": 1,
  "bind": {
    "host": "127.0.0.1",
    "port": 8770
  },
  "model": {
    "endpoint": "http://127.0.0.1:11434",
    "api_key": "",
    "name": "qwen3-coder:30b",
    "temperature": 0.2
  },
  "prompts": {
    "interpret": null,
    "discovery_hints": null
  },
  "paths": {
    "temp_dir": ".curbpack/tmp",
    "extract_work_dir": ".curbpack/extract",
    "keys_file": null
  },
  "researcher_mode": false,
  "releases": {
    "check_for_updates": true,
    "include_prerelease": true
  }
}
```

| Block / field | Meaning |
|---------------|---------|
| `bind` | UI listen address. |
| `model.endpoint` | Model HTTP base URL. |
| `model.api_key` | Empty, or `$NAME` from `~/.curbpack/.env`. Sent only with the user file's endpoint. |
| `model.name` | Model id sent to the endpoint. |
| `model.temperature` | Extract temperature. |
| `prompts.*` | Repo-relative path, or `null` for the installation's adapter prompt files. Key present either way. |
| `paths.temp_dir` | Scratch under the product repo. |
| `paths.extract_work_dir` | Extract work trees. |
| `paths.keys_file` | Signing keys JSON, or `null` for the pilot workspace `keys/keys.json`. |
| `researcher_mode` | Optional boolean. `true` shows the Review column on a Discover requirement and Useful/Poor on the Claims list; `false` hides them. An explicit project value overrides the user setting. Default: `false`. |
| `format_version` | User file only. Integer. Absent means version 0. Load does not rewrite the file. A Studio save and a successful install write `1`. The product file cannot set it. |
| `installation.tag` | User file only. Last tag written after a successful install. A missing `installation` block invents no tag. |
| `installation.published_at` | User file only. GitHub `published_at` of that installed release. |
| `installation.directory` | User file only. Directory the programs were installed into. |
| `installation.programs` | User file only. Programs that install selected. |
| `installation.status` | User file only. `OK` after a successful install. `updating to <tag>` from before program files are replaced until that install succeeds. |
| `releases.check_for_updates` | User file only. Absent means `true`. A created or saved user file writes the current value, or `true` when the key is absent. The product file cannot set it. |
| `releases.include_prerelease` | User file only. Absent means `true`. A created or saved user file writes the current value, or `true` when the key is absent. The product file cannot set it. |

```env
CURBPACK_MODEL_API_KEY=
```

Packs, claims, the run result, and the review report are the path fields in `curbpack.json`. Confirmation is a signature on a Requirement, a Claim, or a review report. `git_signed` and `git_signer` take their trust input in that Check's arguments (`allowed_signers` or `openpgp`), as [Packs v2](packs2.md) §4.1 describes.

## Layout

```text
~/.curbpack/
  curbpack-studio.json
  .env
<product-repo>/
  curbpack.json
  curbpack-studio.json
  curbpack/
    packs/<pack-id>/<pack-version>/pack.json
    claims/<claim-id>.json
    reports/review-report_<UTC>.json
  .curbpack/
    run-result_<UTC>.json
    tmp/
    extract/
```

Authoritative paths are the strings in `curbpack.json` and `curbpack-studio.json`. The sketch matches the created-file defaults.
