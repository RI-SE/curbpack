# EP-02 — Migration coverage and verification

**MIG-00 baseline:** recorded 2026-11-06 against git `90ba3a0d6aa72c71f2a63c4ef1f27886fda6c485` (`agile: updated to more structured refactor`, 2026-11-06 14:33 +0100) on branch `daniel/post-pilot-fixes-1`.

The attached `curbpack-review.zip` (511 files) is byte-identical to those same paths in that revision. It omits 86 tracked files (reference fixtures, official Formex XML, and `app/icons/`). It also contains 37 untracked files under `daniel/`, including `daniel/split/inventory.md`. That note is **not** this inventory: it points at paths that do not exist (`studio/claim/studio/claim/claims/ui/pages.py`) and it proposes `app/pages/*.py`, which is not the EP-02 destination. Destinations below come from `docs/arch/ARCHITECTURE.md` and `CURBPACK_ARCHITECTURE.md`.

Labels used below:

- **Fact** — observed in this revision's source, or in the `make test` run recorded here.
- **Judgment** — an owner or extraction order inferred from the target architecture. Not a license to implement.
- **Open** — a gap or ambiguity. Not decided here.

Every row is **not started**, except that MIG-01 extracted the Home renderer, MIG-02 extracted the demo requirement renderer, MIG-03 extracted the Studio renderer, MIG-04 extracted the Check renderer, MIG-05 extracted the Claims editor renderer, MIG-06 extracted the Review renderer, MIG-07 extracted the Scaffold renderer, MIG-08 extracted the Pack sources view-model, and MIG-09 extracted the requirement editor GET model and save, and MIG-10 extracted the Pack export GET model and write, and MIG-11 extracted the extract-review GET model and apply, and MIG-12 extracted the compare GET model and transfer, and MIG-13 extracted the consolidate GET model and merge, and MIG-14 extracted the Pack sections GET model, and MIG-15 extracted the copy GET model, and MIG-16 extracted the legacy Publish GET model without rebuilding it, and MIG-17 extracted the try-discovery file GET model, and MIG-18 extracted the Discover packs GET model, and MIG-19 extracted the Home GET model, and MIG-20 extracted the Studio settings GET model, and MIG-21 extracted the Check GET model, and MIG-22 extracted the Check run reader, and MIG-23 extracted the Review GET model, and MIG-24 extracted the Claims GET model, and MIG-25 extracted the Claims create POST, and MIG-26 extracted the Claims edit POST, and MIG-27 extracted the Claims sign POST, and MIG-28 extracted the Claims retire POST, and MIG-29 extracted the Scaffold POST, and MIG-30 extracted the Check POST, and MIG-31 extracted the Review compile POST, and MIG-32 extracted the Review decision POST, and MIG-33 extracted the Review sign POST, and MIG-34 extracted the Studio settings POST, and MIG-35 extracted the pack-selection POST, and MIG-36 extracted the curbpack save POST, and MIG-37 extracted the pack-document POST, and MIG-38 extracted the catalog section POST, and MIG-39 extracted the working-copy select POST, and MIG-40 extracted the extract POST, and MIG-41 extracted the seal POST, and MIG-42 extracted the legacy Publish POST, and MIG-43 extracted the discover repository POST, and MIG-44 extracted the discover run POST, and MIG-45 extracted the requirement sign POST, and MIG-46 extracted the try-discovery POST, and MIG-47 moved the requirement save redirect, and MIG-48 extracted the source-details GET, and MIG-49 extracted the prepare POST, and MIG-50 extracted the source POST, and MIG-51 extracted the empty-folder POST, and MIG-52 moved the discover run redirect, and MIG-53 moved the demo requirement load, and MIG-54 moved the review page assembly, and MIG-55 moved the compare apply redirect, and MIG-56 moved the consolidate apply redirect, and MIG-57 moved the extract job abort, and MIG-58 moved the discover job abort, and MIG-59 moved the demo requirement save, and MIG-60 moved the demo requirement publish, and MIG-61 moved the demo pack seal, and MIG-62 moved the demo requirement page into `studio/pack/`, and MIG-63 moved the Claims editor page into `studio/claim/`, and MIG-64 moved the Check page into `studio/check/`, and MIG-65 moved the Review page into `studio/review/`, and MIG-66 moved the empty-folder POST into `studio/pack/`, and MIG-67 moved the extract job abort into `studio/pack/`, and MIG-68 moved the extract POST into `studio/pack/`, and MIG-69 moved the source-details model into `studio/pack/`, and MIG-70 moved the compare model into `studio/pack/`, and MIG-71 moved the consolidate model into `studio/pack/`, and MIG-72 moved the export model into `studio/pack/`, and MIG-73 moved the copy model into `studio/pack/`, and MIG-74 moved the extract-review model into `studio/pack/`, and MIG-75 moved the Pack sections model into `studio/pack/`, and MIG-76 moved the Pack sources model into `studio/pack/`, and MIG-77 moved the requirement editor into `studio/pack/`, and MIG-78 moved the demo requirement handler into `studio/pack/`, and MIG-79 moved the try-discovery file model into `studio/claim/`, and MIG-80 moved the Claims model into `studio/claim/`, and MIG-81 moved the Discover model into `studio/claim/`, and MIG-82 moved the Check model into `studio/check/`, and MIG-83 moved the try-discovery HTML into `studio/claim/`, and MIG-84 moved the Discover page into `studio/claim/`, and MIG-85 moved the researcher HTML into `studio/claim/`, and MIG-86 moved the pack-editor HTML into `studio/pack/`, and each extract gate passed. `VERIFIED` still means a finished checkpoint for that operation, not a file move. None of those operations is VERIFIED as a completed migration. The extracts through MIG-61 are stage 1. MIG-62 through MIG-86 are stage 2 for those four pages, the pack handlers moved with them, the try-discovery file model, the Claims model, the Discover model, the Check model, the try-discovery HTML, the Discover page, the researcher HTML, and the pack-editor HTML. MIG-87 starts stage 3: the Studio Check run calls `curbcheck.api.run_and_write`, which is the existing `checks.run` function. MIG-88 sends the Studio Check exit code through `curbcheck.api.process_exit_code`, the same existing function. MIG-89 sends the Studio Check result path through `curbcheck.api.new_run_result_path` and `curbcheck.api.results_dir`, the same existing functions. MIG-90 sends the Studio Check Pack list through `curbcheck.api.packs_dir` and `curbcheck.api._pack_version_dir`, the same existing functions. MIG-91 sends the Requirement editor's Packs directory through `curbcheck.api.packs_dir`, the same existing function. MIG-92 sends the coverage mark's results directory through `curbcheck.api.results_dir`, the same existing function. MIG-93 sends the sample-workspace exit code through `curbcheck.api.process_exit_code`, the same existing function. MIG-94 sends the Claim binding's Pack directory through `curbcheck.api.packs_dir` and `curbcheck.api._pack_version_dir`, the same existing functions. MIG-95 sends Review resolution's Pack and Claim directories through `curbcheck.api.packs_dir`, `curbcheck.api._pack_version_dir`, and `curbcheck.api.claims_dir`, the same existing functions. MIG-96 sends the Pack sources directories through `curbcheck.api`, the same existing functions, including `reports_dir`. MIG-97 sends the open repository's directories through `curbcheck.api`, the same existing functions. MIG-98 sends the Review model's directories and selected Requirement ids through `curbcheck.api`, the same existing functions. MIG-99 sends the HTTP server's Pack directories through `curbcheck.api`, the same existing functions. MIG-100 sends Review's report assembly through `studio.compile.impl.compile_report` and `studio.compile.impl.write_report`, the same existing functions. MIG-101 moves the bodies of `compile_report`, `validate_report`, and `write_report` into `studio/compile/impl/`. MIG-102 moves `load_report` and `replace_saved_report` into the same Compile module. MIG-103 moves the decision and signature bodies into `studio/review/impl/`. MIG-104 moves the PDF renderer into `studio/compile/impl/pdf.py`. MIG-105 moves the PDF command into `studio/compile/cli.py`. MIG-106 moves the Review read model into `studio/review/impl/present.py`. MIG-107 moves `same_run` and `unchecked_requirement_ids` into that read model. MIG-108 moves the shared review sentences into `studio/common/presentation.py`. MIG-109 moves `durable_report_path` into `studio/review/impl/path.py`. MIG-110 moves the dated compiled-report path into `studio/compile/impl/path.py`. MIG-111 moves listing and confinement of saved reports into `studio/review/impl/saved.py`. MIG-112 moves the Review GET model into `studio/review/model.py`. MIG-113 moves the registered-source catalog into `studio/pack/impl/catalog.py`. MIG-114 moves Requirement editing into `studio/pack/impl/editing.py`. MIG-115 moves Pack working copies into `studio/pack/impl/workspace.py`. MIG-116 moves copy comparison into `studio/pack/impl/compare.py`. MIG-117 moves consolidation into `studio/pack/impl/consolidate.py`. MIG-118 moves extract jobs into `studio/pack/impl/jobs.py`. MIG-119 moves the extract package into `studio/pack/impl/extract/`. MIG-120 moves Claim binding into `studio/claim/impl/bind.py`. MIG-121 moves the Discovery domain into `studio/claim/impl/`. MIG-122 moves the coverage mark into `studio/claim/impl/coverage.py` and closes stage 3. Stages 4–7 — Pydantic, FastAPI, TypeScript, and removal of the old page — are not started. Scaffold, try-discovery, authentication, and compare/consolidate apply have decided owners under [Decided ownership](#decided-ownership). Those decisions do not start their implementation in the current extract.

## Required checkpoint record for each bounded change

Do not use a whole functional-area row as an implementation batch. For each **individual page, handler or backend operation**, add a record with:

| Field | Required information |
| --- | --- |
| Identifier | Old page/route/operation, HTTP method and visible user action |
| Baseline | Revision, source file/function, representative input and actual output, focused test and result |
| Extract | New Python file, old dispatcher/delegation preserved, same test result |
| Move | Owning component and new path, same test result |
| Separate | Backend `impl/` callable, direct test plus old HTTP/UI regression result |
| Boundary | Approved Pydantic model and compatibility test, when applicable |
| HTTP | Owning FastAPI router, direct request tests and remaining old callers |
| UI | TypeScript page, browser-to-REST test and old Python page retirement |
| Gate | Latest passing commands/results, known failures, local checkpoint commit, status OPEN or VERIFIED |

**Order:** baseline → extract Python page → test → move module → test → separate backend → test → Pydantic boundary → test → FastAPI/component router → test → TypeScript page → test → remove obsolete code → full regression. One bounded change at a time. A stage may be recorded as N/A only with an explanation.

**No mass `git mv`, import-only success, test skipping or blanket parity claims.** The old `ThreadingHTTPServer` and Python rendering remain the working integration path until their specific replacements pass. Preserve existing behavior and files; any new EP-11 feature is separate work.

## Baseline command

**Fact.** Command: `make test` (runs `scripts/ci/checks/tests.py`, `unittest` discovery of `tests/test*.py`). Result: **416 PASS, 0 FAIL**. No skip lines were printed. Elapsed about 86 seconds. Exit code 0. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or the modules under `tests/cs/`.

`tests/cs/path_boundary.py`, `tests/cs/review_signature.py`, `tests/cs/check_result_integrity.py`, `tests/cs/git_provenance.py`, and `tests/cs/workspace_selector.py` define `unittest.TestCase` classes. Their filenames do not match `test*.py`. No other module imports them. They are **not** part of the 416.

## Where behavior lives today

**Fact.** One HTTP server: `http.server.ThreadingHTTPServer` in `app/server.py` (`make_handler`, `serve`, `main`). `python -m app` calls that `main`. There is no FastAPI application and no `models/pydantic/` package. `studio/pack/` holds the demo requirement page moved in MIG-62, the empty-folder POST moved in MIG-66, the extract job abort moved in MIG-67, the extract POST moved in MIG-68, the source-details model moved in MIG-69, the compare model moved in MIG-70, the consolidate model moved in MIG-71, the export model moved in MIG-72, the copy model moved in MIG-73, the extract-review model moved in MIG-74, the Pack sections model moved in MIG-75, the Pack sources model moved in MIG-76, the requirement editor moved in MIG-77, the demo requirement handler moved in MIG-78, and the pack-editor HTML moved in MIG-86. `studio/claim/` holds the Claims editor page moved in MIG-63, the try-discovery file model moved in MIG-79, the Claims model moved in MIG-80, the Discover model moved in MIG-81, the try-discovery HTML moved in MIG-83, the Discover page moved in MIG-84, and the researcher HTML moved in MIG-85. `studio/check/` holds the Check page moved in MIG-64 and the Check model moved in MIG-82. `studio/review/` holds the Review page moved in MIG-65. There is no `studio/app.py`.

| Concern | Where it is now | What it does not do |
| --- | --- | --- |
| HTTP dispatch, redirects, open-project gate, most form orchestration | `app/server.py` `Handler._get` / `Handler._post` and the `_…_model` / `_apply_…` helpers | Not a thin adapter. Several branches validate and choose files before calling a domain function. |
| Discover-claim and feedback HTTP | `claims/ui/http.py` `handle_get` / `handle_post`, called before the other GET/POST branches | `studio/claim/researcher.py` and `studio/claim/discover_page.py` do not write files. `http.py` does (`write_claim`, `save_vote`, `save_check`, `add_finding`). `_check_from_form` maps picker fields onto Check args. |
| Shared HTML chrome | `app/pages.py` `page`, `_flash`, `_reading`, `progress_dialog`, `repo_config_panel` | No file writes. `page()` also emits the shared CSS. |
| Scaffold HTML | `app/scaffold_page.py` `scaffold_page` | No file writes. Calls `page` and `_flash` in `app/pages.py`. GET `/scaffold` stays in `app/server.py`. POST `/scaffold` later moved in MIG-29. `write_stub` stays in `scaffold/stub.py`. |
| Scaffold write | `app/scaffold_write.py` `_write_scaffold` | The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. The scaffold form posts `path` and does not post `repo` or `repo_id`. A form with no repo id skips the `open-repo.json` write. When `repo` or `repo_id` is posted and names an already registered id, that writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_POST` discards the first raise. `/scaffold` requires an open project. With no open repo, `do_POST` redirects to `/project` and the function does not run. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. With an open repo, `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/scaffold` that reaches `_post`. The closed-project redirect returns before `_post`, so it does not create a workspace catalog. `_registered_sources` returns an empty list. `handle_post` returns before any discover route for `/scaffold`. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. The function writes through `write_stub` under `Workspace.repo`, which is `root / "product"`. The function does not look up the open repo. `prepare_demo` registers `sample-product` at that same directory. A different registered repo is another path, and this write still uses `root / "product"`. A path that starts with `/`, contains a `..` segment, resolves outside that directory, or already exists raises `ModelError` before any stub file is written. The object name is `scaffold`, which does not start with `requirement `, so `do_POST` calls `_fail`. A relative path that passes those checks creates missing parent directories and writes the stub text. It does not write `curbpack.json`, `keys.json`, or a claim file. The handler redirects to `/scaffold?wrote=1`. GET `/scaffold` stays in `app/server.py` and still calls `scaffold_page()` with no arguments, so that query is not read. `write_stub` stays in `scaffold/stub.py`. This extract does not make `app/server.py` a thin dispatcher, and it does not create Scaffold's later component, agent, or Repair work. |
| Pack sources view-model | `studio/pack/documents_model.py` `_documents_model` | Does not write pack files, claim files, or `curbpack.json`. When the query names a repo id that is already registered, `_sync_open_repo` still writes `open-repo.json`. An unknown id raises `ModelError` and does not write. GET `/requirements` without `document` stays in `app/server.py` and calls this, then `documents_page`. `?document=` stays in `app/server.py`. POST `/requirements/curbpack` later moved in MIG-36. POST `/requirements/documents` later moved in MIG-37. The URLs stay in `Handler`. |
| Curbpack save POST | `studio/pack/documents_model.py` `_save_curbpack` | The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. The function then calls `set_open_repo` when `repo` is non-empty. A registered `repo` is therefore written to `open-repo.json` twice. An unknown id raises `ModelError` before either write. `do_POST` discards the first raise. `/requirements/curbpack` does not require an open project, so the function still runs and raises again. The object name is `open-repo.json`, which does not start with `requirement `, so `do_POST` calls `_fail`. No `curbpack.json` is written. A form with neither `repo` nor `repo_id` skips both writes and raises `ModelError` with object name `curbpack.json` before `set_open_repo`. A form that posts `repo_id` and not `repo` can still be written once by `do_POST`, and the function then raises before its own `set_open_repo`. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/requirements/curbpack` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. The save target is the registered repo from `_registered_repo_path`, not `Workspace.repo`, unless that row resolves to `root / "product"`. Any action other than `save` returns `/requirements?repo=` and does not call `_save_curbpack_form`. `action=save` calls it after `set_open_repo`. Search hints that are not JSON raise `ModelError` with object name `curbpack.json` before `write_json`. Empty hints use `created_curbpack()["search_hints"]` in memory. `created_curbpack` does not write a file. An existing `curbpack.json` is read. Invalid JSON there is `ValueError` from `read_json` before `write_json`, so the existing file stays and `_fail` shows the generic error page. When that file is a dict with `requirements` and the form has no exclude list, those requirements are copied into the new document. An exclude list sets `exclude_requirements` and drops `requirements`. `validate_curbpack_config` rejects a bad document with object name `curbpack.json` before `write_json`. `write_json` creates the parent directory when it is missing, writes a temporary file, and replaces `curbpack.json`. If that write raises before the replace, the temporary file is removed and an existing file stays. The function does not write `.env`. `created_curbpack` is no longer imported by `app/server.py`. `set_open_repo` stays imported because other handlers use it. GET `_documents_model` later moved in MIG-76. The old server is still the dispatcher. The function now lives under `studio/pack/`. |
| Pack document POST | `studio/pack/documents_model.py` `_save_pack_document` | The function does not call `_sync_open_repo` or `set_open_repo`. `Handler.do_POST` calls `_sync_open_repo` once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. The function does not write it again. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/requirements/documents` does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that write. An empty `repo` raises `ModelError` with object name `pack` before either pack function. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/requirements/documents` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. The pack directory is under the registered repo from `_registered_repo_path`, not `Workspace.repo`, unless that row resolves to `root / "product"`. `action=update` calls `_update_pack_info` and returns `/requirements?repo=&updated=1`. Any other action calls `_add_pack_to_repo` and returns `/requirements?repo=&added=1`. Add reads `curbpack.json` first. A missing file raises `ModelError` with object name `curbpack.json` before `mkdir`. Invalid JSON is `ValueError` from `read_json` before `mkdir`, and `_fail` shows the generic error page. `validate_curbpack_config` rejects a bad document before `mkdir`. An adapter that does not match the URL raises `ModelError` with object name `pack` before `mkdir`. An existing `pack.json` raises before `mkdir`. `validate_pack` runs before `mkdir`. The function then creates the pack directory, writes `pack.json`, and calls `_write_curbpack`. `_write_curbpack` stays in `app/server.py` because `tests/test_sys03_door.py` imports it. It rewrites `curbpack.json` in that repo, keeping the existing path and hint fields and replacing `packs`. If `pack.json` is written and `_write_curbpack` then raises before its replace, the new `pack.json` stays and the previous `curbpack.json` stays. Update writes the existing `pack.json` only. It does not write `curbpack.json`. A pack that is not named in `curbpack.json` raises before that write. `manual` clears the URL. Another adapter that does not match the URL raises before the write. `write_json` creates the parent directory when it is missing, writes a temporary file, and replaces the destination. If that write raises before the replace, the temporary file is removed and an existing file stays. Neither path writes `.env`. `make_document_id` is no longer imported by `app/server.py`. GET `_documents_model` later moved in MIG-76. The old server is still the dispatcher. The function now lives under `studio/pack/`. |
| Requirement editor | `studio/pack/requirement_editor.py` `_editor_model`, `_save_requirement_form`, `_sign_requirement` | GET does not write files. Save POST writes the working requirement through `save_working_requirement`. Sign POST later moved in MIG-45. GET and POST `/requirements/requirement/{id}` stay in `app/server.py`. The save redirect later moved in MIG-47. Try-discovery later moved in MIG-46. |
| Requirement sign POST | `studio/pack/requirement_editor.py` `_sign_requirement` | The path parse stays in `Handler._post`. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/requirements/requirement/{id}/sign` does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every sign POST that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that call and reads `keys.json` when the file exists. It does not create it. No selected requirement, and a `pack` that is not in `curbpack.json`, raise `ModelError` before `load_or_create_key`. `load_or_create_key` creates the keys directory. An existing name does not rewrite `keys.json`. A new name calls `generate_keypair` before `write_json`. If cryptography is missing and the name is new, `generate_keypair` raises `SigningUnavailable` before `keys.json` and before the requirement file. An existing name does not rewrite `keys.json`. If cryptography is missing, `signed_block` then raises `SigningUnavailable` before the requirement file. When signing is available, an empty name raises `ModelError` in `signed_block` before the requirement file. A new empty name can already have written `keys.json`. A requirement with `origin` uses `approve_working_copy`. A requirement without `origin` uses `publish_requirement`. Both return a dict and do not write a file. `save_working_requirement` then refuses a published directory, and refuses a digest that is not the digest read before this save, before it writes `<requirement-id>.json`. If that write raises before its replace, the previous requirement file stays. The function does not write `pack.json` or `curbpack.json`. It returns `/requirements/requirement/{id}?signed=1`, with the pack query before `signed=1` when `_pack_query` returns text. The requirement id in that URL is not quoted. `_open_requirement` and `_pack_query` stay in `app/server.py` because other handlers use them. `approve_working_copy` and `save_working_requirement` are no longer imported by `app/server.py`. `publish_requirement` stays imported because the demo POST `/publish` uses it. The old server is still the dispatcher. The function now lives under `studio/pack/`. |
| Try-discovery POST | `studio/pack/requirement_editor.py` `_run_try_discovery` | The path parse stays in `Handler._post`. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. This path does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every try-discovery POST that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that call and reads `keys.json` when the file exists. It does not create it. No selected requirement raises `ModelError` before `load_repos`. An unknown `repo_id` raises `ModelError` before `curbpack.json` is read and before a job file. A non-digit `assess_limit`, or a limit above 20, raises `ModelError` before `start_try_job`. A missing `curbpack.json` leaves the hunt hints empty. Invalid JSON in that file raises `ValueError` before a job file. `start_try_job` refuses an empty requirement id, an empty repo id, a limit outside 0 to 20, or a repo path that is not a directory before it creates `jobs`. It then writes a running job file and starts a daemon thread. The redirect returns after that start. The thread can later update the job and write a try result. It does not rewrite `product_repos.json`. The function does not write `curbpack.json` or the requirement file. It returns the editor URL with `try_job=` and the job id. The requirement id and the job id in that URL are not quoted. `_pack_id_for_requirement` moved with this function because nothing else called it. `_open_requirement` and `_pack_query` stay in `app/server.py`. `start_try_job` is no longer imported by `app/server.py`. `read_try_job` stays imported because the job poll uses it. The old server is still the dispatcher. The function now lives under `studio/pack/`. |
| Requirement save redirect | `studio/pack/requirement_editor.py` `_save_requirement_form` | The path parse stays in `Handler._post`. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. This path does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every save POST that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that call and reads `keys.json` when the file exists. It does not create it. No selected requirement raises `ModelError` before `apply_edits` and before the requirement file. `apply_edits` does not write a file. `save_working_requirement` refuses a published directory, and refuses a digest that is not the digest read before this save, before it writes `<requirement-id>.json`. The function does not write `pack.json` or `curbpack.json`. It returns `/requirements/requirement/{id}?saved=1`, with the pack query before `saved=1` when `_pack_query` returns text. The requirement id in that URL is not quoted. `_open_requirement` and `_pack_query` stay in `app/server.py`. The old server is still the dispatcher. The function now lives under `studio/pack/`. |
| Source-details GET | `studio/pack/inspect_model.py` `_inspect_model` | The function does not call `_sync_open_repo`. `Handler.do_GET` calls it once before `_get`. A registered `repo` or `repo_id` writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_GET` discards the raise. `/requirements/inspect` does not require an open project, so the function still runs. A query with neither `repo` nor `repo_id` skips that write. `Handler._get` passes `sources=[]` before the path branch. `_registered_sources` returns an empty list. An empty `adapter` raises `ModelError` with object name `source` before `_load_adapter`, so the empty-id default inside `_load_adapter` is not used. The handler sends that as HTTP 400. An unknown adapter raises `ModelError` in `_load_adapter` before `stage00`. The model then reads the adapter. A `section` that is ready and in scope also calls `section_provisions`. The model does not write `pack.json`, `curbpack.json`, or a requirement. `_adapter_from_query` moved with the model because nothing else called it. `_load_adapter` stays in `app/server.py`. `stage00` and `section_provisions` are no longer imported by `app/server.py`. `source_page` later moved in MIG-86 to `studio/pack/pages.py`. The old server is still the dispatcher. The function now lives under `studio/pack/`. |
| Prepare POST | `app/prepare_post.py` `_prepare_workspace` | The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once before `prepare_demo`. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/prepare` does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that first write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/prepare` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that call and reads `keys.json` when the file exists. It does not create it. `prepare_demo` raises `ModelError` before any of its writes when `packs/cra-baseline/CRA-ANNEX-VII-RISK.json` or `product/curbpack.json` already exists. On an empty workspace it writes `packs/cra-baseline/pack.json` and `packs/cra-baseline/CRA-ANNEX-VII-RISK.json`, writes `product/curbpack.json`, writes that same pack and requirement under `product/curbpack/packs/cra-baseline/<version>`, writes the sample product files, runs `git init`, `git add`, and one commit in `product`, writes `product_repos.json`, and writes `open-repo.json` for `sample-product`. It returns `/?prepared=1`. `prepare_demo` is no longer imported by `app/server.py`. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Source POST | `studio/pack/inspect_model.py` `_select_source` | The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/requirements/source` does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/requirements/source` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that call and reads `keys.json` when the file exists. It does not create it. An empty `adapter_id` makes `mark_source_adapter` raise `ModelError` before `source_adapter.json` is written and before `_load_adapter`. An unknown id writes `source_adapter.json` and then `_load_adapter` raises `ModelError`. That file remains. A known id writes `source_adapter.json`, loads the adapter, and the function returns `/requirements/inspect?adapter=` plus the id. The id is not quoted. The function does not write `pack.json`, `curbpack.json`, or a requirement. `mark_source_adapter` stays imported by `app/server.py` because another handler uses it. `_load_adapter` stays there. The old server is still the dispatcher. The function now lives under `studio/pack/`. |
| Empty-folder POST | `studio/pack/empty_folder.py` `_start_empty_folder` | The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once before the function. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/requirements/start-empty` does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that first write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/requirements/start-empty` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that call and reads `keys.json` when the file exists. It does not create it. A blank folder raises `ModelError` before `mkdir`. A new folder is created, `save_repos` writes `product_repos.json`, and `set_open_repo` writes `open-repo.json`. The function does not write `curbpack.json`. If that path exists and is not a file, `ModelError` is raised before `set_open_repo`. On a new repo, `save_repos` has already written `product_repos.json`. On an existing repo id, `save_repos` was not called. A folder whose repo id already exists does not call `save_repos` again. The matching row is opened with `set_open_repo`. The function returns `/requirements?repo=` plus the quoted id. `add_repo`, `save_repos`, `resolve_repo_path`, and `set_open_repo` stay imported by `app/server.py` because other handlers use them. The old server is still the dispatcher. The function now lives under `studio/pack/`. |
| Pack export | `studio/pack/pack_export.py` `_export_model`, `_export_selected` | Both GET and POST call `_export_document`, which locates a repository pack or a selected working copy by pack id. POST also writes `destination/<pack-id>/` through `export_pack`, or redirects on a conflict and leaves the existing directory. It does not publish a release. The URL stays in `app/server.py`. |
| Extract review | `studio/pack/extract_review.py` `_extract_review_model`, `_apply_extraction_review` | GET does not write files. When the form posts `pack`, and at least one choice is posted, POST writes that product repo's pack version directory through `apply_extraction_choices`. When no `pack` is posted, the same call writes the destination working copy. An empty choice list does not call it. The URL stays in `app/server.py`. |
| Compare | `studio/pack/pack_compare.py` `_compare_model`, `_apply_compare_form` | GET does not write files. POST writes the destination working copy through `apply_transfer`. A destination ref that is not a working copy raises `ModelError` before that call. The URL stays in `app/server.py`. The redirect later moved in MIG-55. |
| Consolidate | `studio/pack/pack_consolidate.py` `_consolidate_model`, `_apply_consolidation_form` | GET does not write files. POST calls `apply_consolidation` on the selected working copy. That function saves one unsigned requirement and removes the other unsigned drafts, or writes nothing. No selected copy, or digest id and value lists of different lengths, raises `ModelError` before the call. The URL stays in `app/server.py`. The redirect later moved in MIG-56. |
| Pack sections view-model | `studio/pack/catalog_model.py` `_catalog_model` | Does not write pack requirement files. When the query names a repo id that is already registered, `_sync_open_repo` writes `open-repo.json`. An unknown id raises `ModelError` and does not write. A sections page that has an open repo loads Pack `sections`. No open repo returns an empty model. GET `/requirements?document=` stays in `app/server.py`. |
| Catalog section POST | `studio/pack/catalog_model.py` `_add_catalog_section` | The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. The function does not write it again. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/requirements/catalog` does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/requirements/catalog` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. The function calls `_add_pack_section`. An empty section id, an unknown pack, a missing adapter, or a section that cannot be extracted raises `ModelError`. An empty section id raises `ModelError` with object name `pack` before `_locate_repo_pack`. `_locate_repo_pack` reads the registered repo, not `Workspace.repo`, unless that row resolves to `root / "product"`. An unknown repo id raises `ModelError` with object name `pack`. Invalid JSON in `curbpack.json` is `ValueError` from `read_json`, and `_fail` shows the generic error page. `validate_curbpack_config` rejects a bad document with object name `curbpack.json` before the pack lookup returns. A missing pack, a missing adapter, or a section that cannot be extracted raises `ModelError` with object name `pack`. A successful call writes Pack `sections` on `pack.json`. `find_document`, `add_section`, `save_catalog`, and `make_id` are no longer imported by `app/server.py`. `_registered_sources` returns an empty list. `make_id` stays imported by `studio/pack/catalog_model.py` because the GET model also uses it. `_locate_repo_pack` and `_adapter_for_url` stay in `app/server.py`. GET `_catalog_model` later moved in MIG-75. The old server is still the dispatcher. The function now lives under `studio/pack/`. |
| Copy view-model | `studio/pack/copy_model.py` `_copy_model` | Does not write requirement files. Without `pack`, when the selection names a pack id that a listed adapter uses, `_sync_adapter_for_pack` writes `source_adapter.json`. A `pack=` query does not call that helper. GET `/requirements/copy` stays in `app/server.py`. POST `/requirements/select` later moved in MIG-39. |
| Working-copy select POST | `studio/pack/copy_model.py` `_select_working_copy` | The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. The function does not write it again. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/requirements/select` does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/requirements/select` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. An empty `adapter_id` uses `selected_source_adapter`, which reads `source_adapter.json` when that file exists and does not create it. A missing file uses `cra`. `_load_adapter` reads that adapter. An unknown id raises `ModelError` with object name `source` before either write. An empty timestamp raises `ModelError` whose object name is the adapter id, before either write. That name does not start with `requirement `, so `do_POST` calls `_fail` and shows the exception text. `mark_source_adapter` then writes `source_adapter.json`. `mark_selected` calls `select_working_copy`, which only reads the copy. A timestamp that is not a single directory name, a missing directory, a missing `pack.json`, or a pack id that does not match raises `ModelError` with object name `working copy` before `selection.json` is written. `source_adapter.json` can already have been written. A successful call writes `selection.json` with kind `working` and does not write the copy, `curbpack.json`, or a Requirement. `write_json` creates the parent directory when it is missing, writes a temporary file, and replaces the destination. If that write raises before the replace, the temporary file is removed and an existing file stays. `next=edit` returns `/requirements/copy`. `next=publish` returns `/requirements/publish`. Any other value returns `/requirements?selected=1`. `mark_selected` is no longer imported by `app/server.py`. `mark_source_adapter`, `selected_source_adapter`, and `_load_adapter` stay because other handlers use them. GET `_copy_model` stays. The old server is still the dispatcher. The function now lives under `studio/pack/`. |
| Legacy Publish view-model | `app/publication_model.py` `_publication_model` | GET does not write files. It reads the selected working copy, its seal, publication blockers, and coverage. POST `/requirements/seal` later moved in MIG-41. POST `/requirements/publish` later moved in MIG-42 and still calls `publish_pack`. Legacy functionality pending retirement under EP-11. The extract does not rebuild it. |
| Seal POST | `app/publication_model.py` `_seal_selected` | The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. The function does not write it again. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/requirements/seal` does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/requirements/seal` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. The function does not call `trust_store`. No selected copy raises `ModelError` with object name `working copy` before `load_or_create_key`. `load_or_create_key` creates the keys directory. An existing name does not rewrite `keys.json`. A new name calls `generate_keypair` before `write_json`. If cryptography is missing and the name is new, `generate_keypair` raises `SigningUnavailable` before `keys.json` and before `pack.json`. An existing name does not rewrite `keys.json`. `seal_pack_directory` then writes `pack.json` with an empty signature. If cryptography is missing, `signed_block` raises `SigningUnavailable` before the second write, and that pending `pack.json` remains. When signing is available, the function writes `pack.json` a second time with the seal. If that second write raises before its replace, the pending `pack.json` can remain. The function does not write a new dated copy or `curbpack.json`. It returns `/requirements/publish?sealed=1`. `seal_pack_directory` is no longer imported by `app/server.py`. The demo POST imports it in `studio/pack/requirement_demo.py`. `load_or_create_key` is no longer imported by `app/server.py`. `_now` stays in `app/server.py`. GET `_publication_model` stays. POST `/requirements/publish` stays. This extract does not rebuild Publish. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Legacy Publish POST | `app/publication_model.py` `_publish_selected` | The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. The function does not write it again. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/requirements/publish` does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/requirements/publish` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that call and again inside the function before `publish_pack`. Both calls read `keys.json` when that file exists. Neither creates it. No selected copy raises `ModelError` with object name `working copy` before the function's `trust_store` and before any published directory. `publish_pack` calls `_require_publishable` before it checks the destination. A version mismatch, no requirements, a requirement whose signature does not verify, or a seal that does not verify raises `ModelError` before the temp directory. The working copy is not rewritten. An existing `published/<pack-id>/<version>` raises `ModelError` before the temp directory. Success copies each JSON file from the working copy into `root/.publish-tmp-*`, checks that copy, creates `published/<pack-id>/`, and renames the temp there. The working copy and `curbpack.json` are not written. An exception after the temp exists removes the temp and re-raises. A failed rename removes the temp and raises `ModelError`. The function returns `/requirements?published=1`. `publish_pack` is no longer imported by `app/server.py`. This extract does not rebuild Publish. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Try-discovery file view-model | `studio/claim/try_discovery_file.py` `_try_discovery_file_model` | The model does not write files. `Handler.do_GET` still calls `_sync_open_repo` before the page. When `repo` names an already registered id, that writes `open-repo.json`. An unknown `repo` does not write: `do_GET` discards that `ModelError`, and the model returns `Unknown repo {id}` for `file_page` to render. `read_try_file` raises `ModelError` for any rejected path, and the model returns that message. The URL stays in `app/server.py`. POST try-discovery later moved in MIG-46. The job poll stays there. |
| Discover packs view-model | `studio/claim/discover_model.py` `_discover_model` | The model calls `_sync_open_repo`. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json`. `Handler.do_GET` calls `_sync_open_repo` before the page as well, so a registered id is written twice and the page returns. An unknown id raises `ModelError` before that write. `do_GET` discards the first raise. `/discover` and `/discover/repo` require an open project. With no open repo, `do_GET` redirects to `/project` and the model does not run. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. With an open repo and an unknown id, the model's second call raises and `do_GET` calls `_fail`. A registered id, and a query with no repo id while a repo is already open, do not raise. A query with no repo id skips the `open-repo.json` write. An already open repo can still rewrite a retired claim. `_discover_pack_rows` reads `curbpack.json` and pack requirements. A claim that already has `checks` is only read. A stored claim is rewritten in place only when `check` is a non-empty string, `id` and `requirement_id` are strings, and `validate_claim` accepts the upgraded document: `read_claims` calls `load_claim`, and `load_claim` writes that claim. `upgrade_stored_claim` calls that shape retired. Otherwise the file stays. `ModelError` from that read is swallowed and the row builder uses no claims. `read_discover_job` and `reviewable_targets` only read. POST `/discover/repos` later moved in MIG-43. POST `/discover/run` later moved in MIG-44. |
| Discover repository POST | `studio/claim/discover_model.py` `_add_discover_repo` | The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once before `add_repo`. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. The function calls `set_open_repo` when the new row has an id, so that posted id is written again as the new id. A form with neither `repo` nor `repo_id` skips the first write. `/discover/repos` does not require an open project, so the function still runs when no repo is open. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/discover/repos` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. `add_repo` raises `ModelError` for an empty name, an empty path, an existing id, or a path that is not a directory. Those raises happen before `save_repos`, so `product_repos.json` is not written. `save_repos` then writes `product_repos.json`. `set_open_repo` then writes `open-repo.json` when the new id is non-empty. `_safe_local_next` keeps a same-origin relative path. A `next` value that does not start with `/`, starts with `//`, or contains a backslash or a newline is discarded, and the function returns `/discover?added=1`. A kept `next` that does not already contain `try_repo=` gains `try_repo=` and the quoted new id when that id is non-empty. The function does not write `curbpack.json`. `load_repos`, `add_repo`, `save_repos`, and `set_open_repo` stay imported by `app/server.py` because other handlers use them. `_safe_local_next` stays because another handler uses it. The old server is still the dispatcher. The function now lives under `studio/claim/`. |
| Discover run POST | `studio/claim/discover_model.py` `_start_discover` | The function does not call `_sync_open_repo` or `set_open_repo`. `Handler.do_POST` calls `_sync_open_repo` once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/discover/run` requires an open project. With no open repo, and no registered id in the form, `do_POST` redirects to `/project` and the function does not run. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. A registered posted id opens the project before that gate, so the function still runs. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/discover/run` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that call and reads `keys.json` when the file exists. It does not create it. A non-empty `pack_id` uses `_start_pack_discover`. An unknown repo raises `ModelError` before `curbpack.json` is read and before a job file. Invalid `curbpack.json` raises before the pack-membership check. A pack id that is not in that file raises before `repo_pack_requirements` and before a job file. A non-digit `assess_limit` raises before `start_discover_job`. A limit outside 0 to 20 raises inside `start_discover_job` before `jobs` is created. A leftover `source_id` with no `pack_id` is used only when that id is named in `curbpack.json`. An unknown source, a source with no pack id, or an empty timestamp raises before `resolve_copy_ref`. `resolve_copy_ref` only reads the named copy. A missing copy raises before `curbpack.json` is read and before a job file. `start_discover_job` creates `jobs` if needed and writes a running job file. It then calls `set_repo_status`, which rewrites `product_repos.json` with `last_status` `running`, and only then starts the daemon thread. The redirect returns after that start. The thread can later update the job and rewrite `product_repos.json` to `done`, `aborted`, or `failed`. The function returns `/discover?job=` plus the job id. The handler redirects to that URL. The job id is not quoted. `_start_pack_discover` still returns the job id. The function does not write `curbpack.json` or the working copy. `CURBPACK_COPY` and `start_discover_job` are no longer imported by `app/server.py`. The old server is still the dispatcher. The function now lives under `studio/claim/`. |
| Review HTML | `studio/review/review_page.py` `review_page` | No file writes. Calls `page`, `_flash`, `_reading`, and `repo_config_panel` in `app/pages.py`. The private review helpers moved with it. GET `/review` assembly later moved in MIG-54 to `app/review_model.py` `_review_get`. `_door_chrome` stays in `app/server.py`. POST `/review/compile` later moved in MIG-31. POST `/review` later moved in MIG-32. POST `/review/sign` later moved in MIG-33. |
| Review view-model | `app/review_model.py` `_review_view` | The model calls `_sync_open_repo`. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json`. `Handler.do_GET` calls `_sync_open_repo` before the page. After a normal return, `_review_get` calls `_door_chrome`, which calls `_sync_open_repo` again, so a registered id that renders the page is written three times. An unknown id raises `ModelError` before that write. `do_GET` discards the first raise. `/review` requires an open project. With no open repo, `do_GET` redirects to `/project` and the model does not run. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. With an open repo and an unknown id, the model's call raises. The message does not contain `curbpack.json`, so `_review_get` re-raises and `do_GET` calls `_fail`. A query with no repo id skips the `open-repo.json` write. With an open repo, `_get` does not load a workspace catalog before the page. The redirect returns before `_get`, so it does not create a workspace catalog. A `ModelError` or `ValueError` whose text contains `curbpack.json` is caught in `_review_get`. That path calls `_sync_open_repo` again and renders the error page. A selected report calls `_report_presentation`, and a selected result calls `_raw_presentation`. Each calls `load_claims`. A claim that already has `checks` is only read. A stored claim is rewritten in place only when `check` is a non-empty string, `id` and `requirement_id` are strings, and `validate_claim` accepts the upgraded document. Otherwise the file stays. A GET with neither `report` nor `result` does not call `load_claims`. `_unchecked_for_repo` reads pack directories and does not write. `_review_file_view` reads one repo-relative file and does not write. `git_commit_signature` runs `git log` and does not write. POST `/review/compile` later moved in MIG-31 to `app/review_model.py` `_compile_review`. POST `/review` later moved in MIG-32 to `app/review_model.py` `_save_review_decision`. POST `/review/sign` later moved in MIG-33. The sign branch calls `save_report_signature`. |
| Review compile | `app/review_model.py` `_compile_review` | The function calls `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json` once, and the function writes it again. An unknown id raises `ModelError` before either write. `do_POST` discards the first raise. With no open repo left, `do_POST` redirects to `/project` and the function does not run. With a repo already open, the function raises again. The object name is `open-repo.json`, which does not start with `requirement `, so `do_POST` calls `_fail`. No report is written. A form with no repo id skips both writes. When a repo is already open, the function uses that id. `/review/compile` requires an open project. A posted registered id is opened before the gate, so the function runs. With no open repo and no posted registered id, the redirect returns before `_post` and does not create a workspace catalog. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. With an open repo, `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/review/compile` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call and again inside the function. It reads `keys.json` when that file exists and does not create it. The function reads the registered repo, not `Workspace.repo`, unless that row resolves to `root / "product"`. A missing `curbpack.json` raises `FileNotFoundError` after the open-repo write and before `load_claims`. Invalid JSON raises `ValueError` from `read_json`. A schema-invalid file raises `ModelError` from `validate_curbpack_config`. `do_POST` calls `_fail` for all three. `ModelError` is shown as the exception text. `FileNotFoundError` and `ValueError` become the generic error page. An empty `result`, or a path that is outside the results directory or is not a `run-result_*.json` file, raises `ModelError` before `load_claims` and before the reports directory is created. The object name is `review`. When the claims directory exists, `load_claims` runs before `compile_report`. A claim that already has `checks` is only read. A stored claim is rewritten in place only when `check` is a non-empty string, `id` and `requirement_id` are strings, and `validate_claim` accepts the upgraded document. Otherwise the file stays. If `compile_report` then raises, those claim files can already have been rewritten, and `_new_review_report_path` has not created the reports directory. `_new_dated_json` creates that directory when it is missing and returns a path that does not exist yet. `write_report` then validates the report and writes the file. If that validation raises, the directory can remain and the new file is not written. The function does not write `curbpack.json` or a decision. POST `/review` later moved in MIG-32. POST `/review/sign` later moved in MIG-33. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Review decision | `app/review_model.py` `_save_review_decision` | The function calls `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json` once, and the function writes it again. An unknown id raises `ModelError` before either write. `do_POST` discards the first raise. With no open repo left, `do_POST` redirects to `/project` and the function does not run. With a repo already open, the function raises again. The object name is `open-repo.json`, which does not start with `requirement `, so `do_POST` calls `_fail`. No report is written. A form with no repo id skips both writes. When a repo is already open, the function uses that id. If that second call returns no id, the function raises `ModelError` with object name `review` before any report write. `/review` requires an open project. A posted registered id is opened before the gate, so the function runs. With no open repo and no posted registered id, the redirect returns before `_post` and does not create a workspace catalog. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. With an open repo, `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/review` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. This function does not call `trust_store` or `load_or_create_key`. The function reads the registered repo, not `Workspace.repo`, unless that row resolves to `root / "product"`. A missing `curbpack.json` raises `FileNotFoundError` after the open-repo write and before `save_report_decision`. Invalid JSON raises `ValueError` from `read_json`. A schema-invalid file raises `ModelError` from `validate_curbpack_config`. `do_POST` calls `_fail` for all three. `ModelError` is shown as the exception text. `FileNotFoundError` and `ValueError` become the generic error page. `_confined_review_report_path` later moved in MIG-33 to `app/review_model.py`. It returns an empty string only when the reports directory has no `review-report_*.json` file. A requested path that is outside that directory, or is not such a file, falls through to the newest matching file. An empty return raises `ModelError` with object name `review` before `save_report_decision`. That call does not create the reports directory. `save_report_decision` reads the existing file. A missing file raises `ModelError` before `write_report`. The object name is `review report`. An empty or whitespace decision raises `ModelError` before `write_report`, and the existing file stays, including a signature. A non-empty decision strips the text, drops `signed`, and `write_report` overwrites that same path. It does not create a new dated file, and it does not write `curbpack.json`, `keys.json`, or a claim file. POST `/review/sign` later moved in MIG-33 to `app/review_model.py` `_sign_review`. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Review sign | `app/review_model.py` `_sign_review` | The function calls `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json` once, and the function writes it again. An unknown id raises `ModelError` before either write. `do_POST` discards the first raise. With no open repo left, `do_POST` redirects to `/project` and the function does not run. `load_or_create_key` does not run. With a repo already open, the function raises again. The object name is `open-repo.json`, which does not start with `requirement `, so `do_POST` calls `_fail`. No report is sealed. A form with no repo id skips both writes. When a repo is already open, the function uses that id. If that second call returns no id, the function raises `ModelError` with object name `review` before `load_or_create_key`. `/review/sign` requires an open project. A posted registered id is opened before the gate, so the function runs. With no open repo and no posted registered id, the redirect returns before `_post` and does not create a workspace catalog. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. With an open repo, `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/review/sign` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. The function reads the registered repo, not `Workspace.repo`, unless that row resolves to `root / "product"`. A missing `curbpack.json` raises `FileNotFoundError` after the open-repo write and before `load_or_create_key`. Invalid JSON raises `ValueError` from `read_json`. A schema-invalid file raises `ModelError` from `validate_curbpack_config`. `do_POST` calls `_fail` for all three. `ModelError` is shown as the exception text. `FileNotFoundError` and `ValueError` become the generic error page. `_confined_review_report_path` moved here because this function and `_save_review_decision` were the only callers. It returns an empty string only when the reports directory has no `review-report_*.json` file. A requested path that is outside that directory, or is not such a file, falls through to the newest matching file. An empty return raises `ModelError` with object name `review` before `load_or_create_key`, so no new key is written. `load_or_create_key` creates the keys directory when it is missing. An existing name is returned and `keys.json` is not rewritten. A name that is not already stored calls `generate_keypair` before `write_json`. When cryptography is missing, that raises `SigningUnavailable` inside `load_or_create_key`, `keys.json` is not written, and `sign_object` is not called. When the name is new and cryptography is present, `keys.json` is written before `save_report_signature`. An existing name is returned before `write_json`. `SigningUnavailable` for that existing name is raised by `_require_signer` inside `sign_object`, after `load_or_create_key` and before `write_report`. `SigningUnavailable` is not a `ModelError`. `do_POST` calls `_fail`, and `_fail` shows that exception text. An empty name is passed through to `load_or_create_key`. `save_report_signature` reads the existing file. A missing file raises `ModelError` with object name `review report` before `write_report`. If a new key was already written, that key file stays and the report is not sealed. `load_report` calls `validate_report` before `sign_report`. A blank `decision` already in the file raises `ModelError` with object name `review report` before `sign_report`. A missing `decision` key reaches `sign_report`, which raises `ModelError` expected `words recorded before review-sign`. A missing `run_result` fails in `validate_run_result` with object name `run result` before `sign_report`. All three happen before `write_report`. An empty name reaches `_require_signer`, which raises `ModelError` with object name `signed` before `write_report`. `sign_report` only builds the sealed document in memory. `write_report` overwrites that same path. It does not create a new dated file. `SigningUnavailable` is not a `ModelError`. `do_POST` calls `_fail`, and `_fail` shows that exception text. That raise is inside `sign_object`, after `load_or_create_key`. The function does not write `curbpack.json` or a claim file. `load_or_create_key` is no longer imported by `app/server.py`. `_sign_review` imports it in `app/review_model.py`. `reports_dir` and `save_report_signature` are no longer imported by `app/server.py`. `_now` stays in `app/server.py`. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Claims editor HTML | `studio/claim/claims_page.py` `claims_page` | No file writes. Calls `page`, `_flash`, and `repo_config_panel` in `app/pages.py`. `_claim_context`, `_claim_seal_html`, and `_passages_html` are in this module. GET `/claims` still builds the saved/cleared/signed/retired message in `app/server.py`. The claim POST routes stay there. |
| Claims view-model | `studio/claim/claims_model.py` `_claims_model` | The model calls `_door_chrome`, which calls `_sync_open_repo`. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json`. `Handler.do_GET` calls `_sync_open_repo` before the page as well, so a registered id is written twice and the page returns. An unknown id raises `ModelError` before that write. `do_GET` discards the first raise. `/claims` is not behind the open-project redirect. With no open repo, the model still runs. It does not redirect to `/project`, so this GET does not call `ensure_repos_populated` and does not write `product_repos.json`. A missing `product_repos.json` makes `load_repos` return `{"repos": []}` and does not create the file. `_listed_repos` then yields an empty list. With an open repo and an unknown id, the model's call raises before `load_claims`, and `do_GET` calls `_fail`. A registered id, and a query with no repo id while a repo is already open, do not raise. A query with no repo id skips the `open-repo.json` write. A query with no repo id and no open repo uses `Workspace.repo`, which is `root / "product"`. `_get` does not load a workspace catalog before the page. `handle_get` returns before any discover page for `/claims`. `trust_store` reads `keys.json` and does not create it. When `source_id` is set, `_claims_lookup` uses that id only when it names a pack in `curbpack.json`. `resolve_copy_ref` reads the named working copy or published release and does not write `selection.json`. Without `source_id`, `_claims_lookup` loads every pack named in `curbpack.json`. It reads `curbpack.json` when that file is present and does not write it. A missing `curbpack.json` makes the lookup empty and skips `load_claims`. An invalid `curbpack.json`, including JSON that `read_json` rejects, raises before `load_claims`. Claims GET has no catch for that error, so `do_GET` calls `_fail` and the claims page is not rendered. When the claims directory exists, `load_claims` runs before the prefill check. A claim that already has `checks` is only read. A stored claim is rewritten in place only when `check` is a non-empty string, `id` and `requirement_id` are strings, and `validate_claim` accepts the upgraded document. Otherwise the file stays. An unknown `requirement_id` raises `ModelError` after that read, so a rejected prefill can already have rewritten a retired claim. `load_run` reads the latest run result and does not write. It swallows `ModelError`, `OSError`, and `ValueError` and returns `None`. `read_claim_seal` reads a seal or runs `git log` and does not write. `exist_args_for_path` is called only when the prefill path is non-empty, and its return value is discarded. It does not write. `_door_path_fields` reads `curbpack.json` and does not write it. POST `/claims` later moved in MIG-25 to `app/claims_model.py` `_create_claim`. Later moved in MIG-80 to `studio/claim/claims_model.py`. POST `/claims/{id}` later moved in MIG-26 to `app/claims_model.py` `_update_claim`. Later moved in MIG-80 to `studio/claim/claims_model.py`. POST `/claims/{id}/sign` later moved in MIG-27 to `app/claims_model.py` `_sign_claim`. Later moved in MIG-80 to `studio/claim/claims_model.py`. POST `/claims/{id}/retire` later moved in MIG-28 to `app/claims_model.py` `_retire_claim`. Later moved in MIG-80 to `studio/claim/claims_model.py`. |
| Claims create | `studio/claim/claims_model.py` `_create_claim` | The function does not call `_sync_open_repo`. `Handler.do_POST` calls it before the branch. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_POST` discards the first raise. `/claims` is not behind the open-project redirect, so a closed project still runs the function. It does not redirect to `/project` and does not write `product_repos.json`. A form with no repo id skips the `open-repo.json` write. No repo id and no open repo uses `Workspace.repo`, which is `root / "product"`. With an unknown id, `_claims_repo` raises after that discarded error. The object name is `discover`, which does not start with `requirement `, so `_requirement_editor_for_error` returns empty and `do_POST` calls `_fail`. No claim file is written. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/claims`. `_registered_sources` returns an empty list. `handle_post` returns before any discover route for `/claims`. `trust_store` is evaluated for that same call. It reads `keys.json` and does not create it. `_claims_lookup` uses `source_id` only when that id names a pack in `curbpack.json`. `resolve_copy_ref` only reads and does not write `selection.json`. This function does not write `curbpack.json`. An invalid file raises in `_claims_lookup` before `write_claim` and is not written. Without both `source_id` and `timestamp`, a missing file makes `_claims_lookup` return an empty lookup and does not raise. `require_requirement_id` then raises because the requirement id is not in that lookup. With both fields set, `repo_pack_requirements` raises `ModelError` on the missing file and does not write it. `require_requirement_id` raises before `write_claim` when the requirement id is blank or not in the lookup. Invalid JSON in `args` or `checks` raises `JSONDecodeError` before `write_claim`. That error is not a `ModelError`, so `do_POST` calls `_fail` and the response is the generic error page. An existing `{id}.json` raises before `write_claim`. An id that is not letters, digits, dot, underscore, or hyphen raises in `save_claim` before the file is written. `write_claim` calls `save_claim`, which writes that claim file. `write_json` creates the parent directory when it is missing. It does not write `keys.json` or a run result. The handler redirects to the returned URL. `_claims_redirect` does not write. POST `/claims/{id}` later moved in MIG-26 to `app/claims_model.py` `_update_claim`. Later moved in MIG-80 to `studio/claim/claims_model.py`. POST `/claims/{id}/sign` later moved in MIG-27. POST `/claims/{id}/retire` later moved in MIG-28. |
| Claims edit | `studio/claim/claims_model.py` `_update_claim` | The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_POST` discards the first raise. This URL is not behind the open-project redirect, so a closed project still runs the function. It does not redirect to `/project` and does not write `product_repos.json`. A form with no repo id skips the `open-repo.json` write. No repo id and no open repo uses `Workspace.repo`, which is `root / "product"`. With an unknown id, `_claims_repo` raises after that discarded error, before `read_claim`. The object name is `discover`, which does not start with `requirement `, so `do_POST` calls `_fail`. No claim file is written. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/claims/{id}`. `_registered_sources` returns an empty list. `handle_post` returns before any discover route for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` and does not create it. This function does not call `_registered_sources`. `_claims_directory` reads `curbpack.json` and does not write it. A missing file raises `ModelError` before `read_claim`. An invalid file raises before `read_claim`. `read_claim` calls `load_claim`. A claim that already has `checks` is only read. A stored claim is rewritten in place only when `check` is a non-empty string, `id` and `requirement_id` are strings, and `validate_claim` accepts the upgraded document. That rewrite happens before `rebind_from_fields`. If rebind then raises, the upgraded file can already have been written. Invalid JSON in `args` or `checks` becomes `ModelError` before `write_claim`. A changed payload drops `signed`. The same bytes keep the seal. `write_claim` then writes that claim file. `write_json` creates the parent directory when it is missing. A missing claim file raises `FileNotFoundError` from `read_json` before `write_claim`. `do_POST` calls `_fail`, and the response is the generic error page. The handler redirects to the returned URL. `_claims_redirect` does not write. `claim_changed` is only a query flag. POST `/claims/{id}/sign` later moved in MIG-27 to `app/claims_model.py` `_sign_claim`. Later moved in MIG-80 to `studio/claim/claims_model.py`. POST `/claims/{id}/retire` later moved in MIG-28 to `app/claims_model.py` `_retire_claim`. Later moved in MIG-80 to `studio/claim/claims_model.py`. |
| Claims sign | `studio/claim/claims_model.py` `_sign_claim` | The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_POST` discards the first raise. This URL is not behind the open-project redirect, so a closed project still runs the function. It does not redirect to `/project` and does not write `product_repos.json`. A form with no repo id skips the `open-repo.json` write. No repo id and no open repo uses `Workspace.repo`, which is `root / "product"`. With an unknown id, `_claims_repo` raises after that discarded error, before `read_claim` and before `load_or_create_key`. The object name is `discover`, which does not start with `requirement `, so `do_POST` calls `_fail`. No claim file is written and this function does not create `keys.json`. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/claims/{id}/sign`. `_registered_sources` returns an empty list. `handle_post` returns before any discover route for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. This function does not call `_registered_sources`. `_claims_directory` reads `curbpack.json` and does not write it. A missing file raises `ModelError` before `read_claim` and before `load_or_create_key`. An invalid file raises before both. `read_claim` calls `load_claim`. A claim that already has `checks` is only read. A stored claim is rewritten in place only when `check` is a non-empty string, `id` and `requirement_id` are strings, and `validate_claim` accepts the upgraded document. That rewrite happens before `load_or_create_key`. A missing claim file raises `FileNotFoundError` from `read_json` before `load_or_create_key`, so no new key is written. `load_or_create_key` creates the keys directory when it is missing. An existing name is returned and `keys.json` is not rewritten. A name that is not already stored appends a key and writes `keys.json`. That write happens before `sign_claim`. `sign_claim` only builds the sealed document in memory. `write_claim` then writes that claim file. `write_json` creates the parent directory when it is missing. If `load_or_create_key` has already written a new key and `write_claim` then raises, the key file stays and the seal is not written. The handler redirects to the returned URL. `_claims_redirect` does not write. `claim_changed` is false. POST `/claims/{id}/retire` later moved in MIG-28 to `app/claims_model.py` `_retire_claim`. Later moved in MIG-80 to `studio/claim/claims_model.py`. |
| Claims retire | `studio/claim/claims_model.py` `_retire_claim` | The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_POST` discards the first raise. This URL is not behind the open-project redirect, so a closed project still runs the function. It does not redirect to `/project` and does not write `product_repos.json`. A form with no repo id skips the `open-repo.json` write. No repo id and no open repo uses `Workspace.repo`, which is `root / "product"`. With an unknown id, `_claims_repo` raises after that discarded error, before `retire_claim`. The object name is `discover`, which does not start with `requirement `, so `do_POST` calls `_fail`. The claim file is not removed. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/claims/{id}/retire`. `_registered_sources` returns an empty list. `handle_post` returns before any discover route for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. This function does not call `_registered_sources` or `load_or_create_key`. `_claims_directory` reads `curbpack.json` and does not write it. A missing file raises `ModelError` before `retire_claim`. An invalid file raises before `retire_claim`. `retire_claim` unlinks `{id}.json` when that file exists. It does not read the claim, so a retired `{check, args}` document is deleted without being rewritten. A missing claim file raises `ModelError` and is not created. The handler redirects to the returned URL. `_claims_redirect` does not write. `claim_changed` is false. This function does not write `keys.json`, `curbpack.json`, or a run result. |
| Home HTML | `app/cover.py` `cover` | No file writes. Calls `page` and `_flash` in `app/pages.py`. `cover` ignores its model argument. GET `/` and `_home_message` stay in `app/server.py`. |
| Home view-model | `app/home_model.py` `_home_model` | The model does not call `_sync_open_repo`. `Handler.do_GET` still calls it before the page. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json`. An unknown id raises `ModelError` before that write; `do_GET` discards it. `/` requires an open project. With no open repo, `do_GET` redirects to `/project` and the model does not run. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. With an open repo, the model runs. `_get` does not load a workspace catalog before the cover. The redirect returns before `_get`, so it does not create a workspace catalog. `ensure_default_selection` writes `selection.json` only when the current selection does not resolve and a working copy or a published release exists. A working copy is chosen before a published release. A selection that already resolves is not replaced. `ModelError` from that call is swallowed. When the selection `pack_id` is a string and a listed adapter uses that pack id, `_sync_adapter_for_pack` writes `source_adapter.json`. No matching adapter does not write that file. `list_pack_options`, `read_selection`, and `resolve_selected_pack` only read. The working copy and `curbpack.json` are not written. |
| Pack selection POST | `app/home_model.py` `_select_pack` | The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. When the form names an already registered `repo` or `repo_id`, that writes `open-repo.json` once. The function does not write it again. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/select-pack` does not require an open project, so the function still runs. A form with no repo id skips that write. The asserting test posts `kind`, `pack_id`, and `ref` only. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/select-pack` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. A missing `kind`, `pack_id`, or `ref` raises `ModelError` with object name `active pack` before `_sync_adapter_for_pack`. A `pack` value that contains `|` replaces those three fields. A `pack` value with one `|` raises `ValueError` before the adapter sync. That is not a `ModelError`, so `_fail` shows the generic error page. `_sync_adapter_for_pack` stays in `app/server.py` because the Home GET model and `studio/pack/copy_model.py` also call it. The function calls it before `mark_selected` or `mark_published_selected`. It reads adapter files through `list_adapters`. When one adapter's `pack_id` matches, `mark_source_adapter` writes `source_adapter.json`. When none match, that file is not written. A later `ModelError` from `mark_selected` or `mark_published_selected` can therefore leave `source_adapter.json` already written. `select_working_copy` only reads the working copy. `select_published_pack` only reads the published release. `mark_selected` writes `selection.json` with kind `working` after that read. `mark_published_selected` writes `selection.json` with kind `published` after that read. Neither writes the working copy, the published release, or `curbpack.json`. `write_json` creates the parent directory when it is missing, writes a temporary file, and replaces the destination. If that write raises before the replace, the temporary file is removed and an existing `selection.json` stays. A kind other than `working` or `published` raises `ModelError` with object name `active pack` after the adapter sync. The object name does not start with `requirement `, so `do_POST` calls `_fail` and shows that exception text. The function returns `/?selected=1`. `mark_published_selected` is no longer imported by `app/server.py`. `mark_selected` later left `app/server.py` in MIG-39. POST `/prepare` later moved in MIG-49. POST `/requirements/source` later moved in MIG-50. POST `/requirements/start-empty` later moved in MIG-51. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Demo requirement HTML | `studio/pack/requirement_page.py` `requirement_page` | No file writes. Calls `page`, `_flash`, and `_reading` in `app/pages.py`. GET `/requirement` load later moved in MIG-53 to `app/requirement_demo.py` `_demo_requirement`. Later moved in MIG-78 to `studio/pack/requirement_demo.py`. `_require_demo_requirement` later moved in MIG-60. |
| Studio config HTML | `app/studio_page.py` `studio_page` | No file writes. Calls `page`, `_flash`, and `_current_project_label` in `app/pages.py`. `_review_path_chrome` is in this module. GET `/studio` and `_studio_message` stay in `app/server.py`. POST `/studio` later moved in MIG-34. |
| Studio settings view-model | `app/studio_model.py` `_studio_model` | The model calls `_door_chrome`, which calls `_sync_open_repo`. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json`. `Handler.do_GET` calls `_sync_open_repo` before the page as well, so a registered id is written twice and the page returns. An unknown id raises `ModelError` before that write. `do_GET` discards the first raise. `/studio` requires an open project. With no open repo, `do_GET` redirects to `/project` and the model does not run. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. With an open repo and an unknown id, the model's second call raises and `do_GET` calls `_fail`. A registered id, and a query with no repo id while a repo is already open, do not raise. A query with no repo id skips the `open-repo.json` write. With an open repo, `_get` does not load a workspace catalog before the page. The redirect returns before `_get`, so it does not create a workspace catalog. The model reads `curbpack-studio.json` when that file is present and does not write it. A missing file uses `created_studio_config` in memory. `_door_path_fields` reads `curbpack.json` and does not write it. POST `/studio` with `action=save` later moved in MIG-34 to `app/studio_model.py` `_save_studio`. Any other POST to that URL redirects without saving. |
| Studio settings POST | `app/studio_model.py` `_save_studio` | The function calls `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json` once, and the function writes it again. An unknown id raises `ModelError` before either write. `do_POST` discards the first raise. With no open repo left, `do_POST` redirects to `/project` and the function does not run. With a repo already open, the function raises again. The object name is `open-repo.json`, which does not start with `requirement `, so `do_POST` calls `_fail`. No studio file is written. A form with no repo id skips both writes. When a repo is already open, the function uses that id. If that second call returns no id, the function raises `ModelError` with object name `studio` before `studio_from_form`. `/studio` requires an open project. A posted registered id is opened before the gate, so the function runs. With no open repo and no posted registered id, the redirect returns before `_post` and does not create a workspace catalog. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. With an open repo, `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/studio` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. The function passes `_registered_repo_path` to `save_studio_config`, which writes `curbpack-studio.json` in that registered repo, not `Workspace.repo`, unless that row resolves to `root / "product"`. `action=save` calls `studio_from_form` and then `save_studio_config`. Any other action returns `/studio?repo=` and does not call either. A port that is not an integer, or a temperature that is not a number, raises `ModelError` with object name `curbpack-studio.json` before `write_json`. The same object name is used when `validate_studio_config` rejects the document. `do_POST` calls `_fail` and shows that exception text. `save_studio_config` writes `curbpack-studio.json` in the registered repo through `write_json`. `write_json` creates the parent directory when it is missing, writes a temporary file, and replaces the destination. If that write raises before the replace, the temporary file is removed and an existing `curbpack-studio.json` stays. The function does not write `.env` or `curbpack.json`. `save_studio_config` and `studio_from_form` are no longer imported by `app/server.py`. GET `/studio`, `_studio_model`, `_studio_message`, and `studio_page` stay. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Check HTML | `studio/check/check_page.py` `check_page` | No file writes. Calls `page`, `_flash`, and `repo_config_panel` in `app/pages.py`. `_curbpack_editor` is in this module. GET `/check` and `_check_message` stay in `app/server.py`. POST `/check` later moved in MIG-30. |
| Check run reader | `studio/check/check_model.py` `_check_report` | The reader does not write files. An empty `run_result_path`, or a path that is not a file, returns `None, None`. Otherwise it reads that file through `load_run_result`. A non-empty `exit` is passed to `int` and returned. An empty `exit` uses `process_exit_code`. A non-numeric `exit` raises `ValueError`, and `do_GET` calls `_fail`. A file that `load_run_result` rejects raises, and `do_GET` calls `_fail`. The GET writes recorded for `_check_editor_model` still happen before this reader. POST `/check` later moved in MIG-30. |
| Check view-model | `studio/check/check_model.py` `_check_editor_model` | The model calls `_sync_open_repo`. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json`. `Handler.do_GET` calls `_sync_open_repo` before the page as well, so a registered id is written twice and the page returns. An unknown id raises `ModelError` before that write. `do_GET` discards the first raise. `/check` requires an open project. With no open repo, `do_GET` redirects to `/project` and the model does not run. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. With an open repo and an unknown id, the model's second call raises and `do_GET` calls `_fail`. A registered id, and a query with no repo id while a repo is already open, do not raise from `_sync_open_repo`. A query with no repo id skips the `open-repo.json` write. After that call, a returned id that is not in the listed repos raises `ModelError` and the model stops. With an open repo, `_get` does not load a workspace catalog before the page. The redirect returns before `_get`, so it does not create a workspace catalog. The model reads `curbpack.json` and pack directories and does not write them. `_confined_run_result_path` reads a run-result file under the results directory and does not write. `_check_report` is in `studio/check/check_model.py` and reads that file through `load_run_result`. POST `/check` later moved in MIG-30 to `app/check_model.py` `_run_check`. Later moved in MIG-82 to `studio/check/check_model.py`. A posted repo id calls `set_open_repo`. `action=check` calls `new_run_result_path`, which creates the results directory when it is missing, then `run_and_write`, which writes the new run-result file. Any other POST to that URL redirects without that run. This POST does not write `curbpack.json`. |
| Project page | `app/project_selector.py` `project_page`, `handle_project_post` | Selection writes repo registration through `discovery` helpers. |
| Pack-editor HTML | `studio/pack/pages.py`, `studio/claim/try_discovery.py` | No file writes. |
| Discover list HTML | `studio/claim/discover_page.py` `discover_page` | No file writes. |
| Review presentation data | `review/present.py`, called from `app/review_model.py` `_raw_presentation` and `_report_presentation` | `review/view_html.py` `render_review_board` has **no importer**. The live Review HTML is `studio/review/review_page.py` `review_page`. |
| Pack / Requirement rules and files | `requirements/workspace.py`, `requirements/editing.py`, `requirements/catalog.py`, `requirements/compare.py`, `requirements/consolidate.py`, `requirements/jobs.py`, `requirements/extract/` | |
| Claim rules and files | `claims/bind.py`, `claims/ui/coverage.py` (read-only coverage) | |
| Discovery search, jobs, repos, feedback | `discovery/` | |
| Check execution and run-result files | `checks/run.py`, `checks/dispatch.py`, `checks/schema.py`, `checks/filecheck.py`, `checks/gitcheck.py`, `checks/nodecheck.py`, `checks/commands.py` | There is no `curbcheck/api.py`. Studio calls `checks.run.run_and_write`. |
| Report assembly, decision, report signature | `review/compile.py` (all three) | Target splits assembly from decision/signature. |
| PDF | `compile/pdf.py`, entered by `compile/cli.py` and `compile-pdf.py` | No HTTP route calls `compile_pdf`. |
| JSON read/write | `common/jsonio.py`, `common/store.py` | |
| Config and claim shape checks | `common/validate.py`, `checks/schema.py`, `requirements/extract/assemble.py`, `review/compile.py` `validate_report` | Not Pydantic. |
| Keys and signatures | `common/keystore.py`, `common/signing.py`, `review/gitseal.py` | |
| Path confinement for review/check files | `studio/check/check_model.py` `_confined_run_result_path`. `app/review_model.py` `_confined_review_report_path`. `app/server.py` `_requested_dated` | |
| Open-project gate | `app/server.py` `_requires_open_project` | Not authentication. No login, session, or OIDC handler exists. |

## Pages

Each row is a function that returns HTML bytes for a GET. Owner is a **judgment** from the target architecture unless marked Open. Verification describes assertions inspected in this revision, not a coverage percentage.

| Page | GET | Renderer | Called from | Target owner | Verification |
| --- | --- | --- | --- | --- | --- |
| Home / cover | `/` | `app/cover.py` `cover` | `Handler._get` calls `app.home_model._home_model`, then `cover`. `_home_message` stays in `app/server.py`. | Shell. Not a Pack operation. Extract only; not moved into `studio/`. | Extract gate passed. `test_ui_smoke.py` asserts Pack Editor, Discover, and the absence of `/claims` and `/scaffold` links. `test_cover_navigation.py` and `test_pilot_pack_selection.py` assert nav links. Without an open project, `_requires_open_project` redirects `/` to `/project`; `test_cover_navigation.py` follows that and asserts "Registered projects". Those tests assert the cover, the closed-project redirect, and that `selection.json` is absent when the workspace has no pack. The HTTP tests do not assert a created `selection.json` or `source_adapter.json` from GET `/`. `test_pilot_pack_selection.py` `test_default_is_latest_working_and_explicit_selection_is_stable` calls `ensure_default_selection` directly and asserts the later working copy. |
| Project | `/project` | `app/project_selector.py` `project_page` | `Handler._get` | Shell / workspace selection. `studio/app.py` must not grow this logic; the epic's shell row is the destination, not `studio/pack/`. | Asserted. `test_project_page.py` posts `action=select` and asserts the open repo id and "Pack Editor". `test_discover_browse.py` asserts "Add project" on GET `/project`. |
| Pack sources | `/requirements` without `document` | `studio/pack/pages.py` `documents_page` | `Handler._get` calls `studio.pack.documents_model._documents_model`, then `documents_page`. `?document=` calls `studio.pack.catalog_model._catalog_model`. | `studio/pack/`. The sources model moved in MIG-76. The old server still dispatches the URL. | Extract gate passed. `test_cover_navigation.py` `test_opening_an_existing_catalog_shows_the_pack_and_does_not_change_it` asserts `<h1>Pack Sources</h1>` and `House Rules`. `test_requirements_export.py` `test_pack_sources_row_submits_export_for_that_document` asserts `action="/requirements/export"`. `test_sys03_door.py` `test_start_empty_then_save_lists_bundled_adapters` asserts `cra-xml` is absent before save. Without an open project, `_requires_open_project` still redirects `/requirements` to `/project`. |
| Pack sections | `/requirements?document=` | `studio/pack/pages.py` `catalog_page` | `Handler._get` calls `studio.pack.catalog_model._catalog_model`, then `catalog_page`. | `studio/pack/`. The model moved in MIG-75. The old server still dispatches the URL. | Extract gate passed. `test_requirements_ui.py` `test_catalog_edit_sign_publish_and_extract` asserts `action="/requirements/extract"` on the sections page. `test_cover_navigation.py` asserts the extract dialog keeps the pack link. |
| Source inspect | `/requirements/inspect` | `studio/pack/pages.py` `source_page` | `Handler._get` calls `studio.pack.inspect_model._inspect_model`, then `source_page`. The URL stays in `app/server.py`. | `studio/pack/`. The model moved in MIG-69. The old server still dispatches the URL. | **Asserted.** `test_requirements_inspect.py` GETs `adapter=cra` with no open project and asserts the source page, and asserts a missing adapter is HTTP 400. |
| Extract review | `/requirements/extract/review` | `studio/pack/pages.py` `extract_review_page` | `Handler._get` calls `studio.pack.extract_review._extract_review_model`, then `extract_review_page`. POST calls `_apply_extraction_review` and redirects to the returned path. | `studio/pack/`. The model moved in MIG-74. The old server still dispatches the URL. | Extract gate passed. `test_requirements_compare.py` `test_page_leaves_unchecked_fields_and_updates_the_chosen_one` asserts "Use the new definition", the unchecked note checkbox, and after POST that `note` changed while `remediation_hint` did not. `test_requirements_ui.py` `test_extract_of_a_repo_pack_is_accepted_into_that_pack` posts `pack=cra` and `repo=fixture-product` and asserts a new requirement file beside `pack.json` in that repo pack directory. |
| Copy / working copies | `/requirements/copy` | `studio/pack/pages.py` `copy_page` | `Handler._get` calls `studio.pack.copy_model._copy_model`, then `copy_page`. | `studio/pack/`. The model moved in MIG-73. The old server still dispatches the URL. | Extract gate passed. `test_pilot_pack_selection.py` GETs this page after POST `/select-pack` and asserts the timestamp `2026-10-13T090000Z` and `REQ-A`. `test_requirements_ui.py` GETs `/requirements/copy?repo=fixture-product&pack=kept-nis` and asserts `NIS-ART1`, and asserts the signed row on the selected copy. `test_copy_section_keeps_only_the_named_article` GETs `section=Art.1` and `section=Art.2` and asserts only that article's requirement, plus the requirement link that keeps `section`. `test_cover_navigation.py` opens `/requirements/copy` and asserts that the working-copy page does not name a catalog document. |
| Export | `/requirements/export` | `studio/pack/pages.py` `export_page` | `Handler._get` calls `studio.pack.pack_export._export_model`, then `export_page`. POST calls `_export_selected` there. | `studio/pack/`. The model moved in MIG-72. The old server still dispatches the URL. | Extract gate passed. `test_requirements_export.py` `test_export_page_names_the_selected_copy_and_unsigned_readings` and the POST tests assert destination bytes, refusal, and overwrite. |
| Publish (legacy) | `/requirements/publish` | `requirements/ui/publication_page.py` `publication_page` | `Handler._get` calls `app.publication_model._publication_model`, then `publication_page`. POST still calls `_publish_selected` in `app/server.py`. | Legacy functionality pending retirement under EP-11. The former separate Publish lifecycle is retired there. Extract only; the current page is not rebuilt and is not moved into `studio/`. Later placed in `requirements/ui/publication_page.py` in MIG-86. | Extract gate passed. `test_requirements_ui.py` GETs the page and POSTs version `0.1.0`, including a refusal before seal. `test_requirements_publish.py` asserts `publish_pack` directly (unsigned refused, tampered seal refused, repeat refused). |
| Compare | `/requirements/compare` | `studio/pack/pages.py` `compare_page` | `Handler._get` calls `studio.pack.pack_compare._compare_model`, then `compare_page`. POST `/requirements/compare/apply` redirects to the URL returned by `_apply_compare_form`. | `studio/pack/`. The model moved in MIG-70. The old server still dispatches the URL. | Extract gate passed. `test_cover_navigation.py` asserts `<h1>` and no traceback on GET when no project is open. Diff and transfer stay asserted on `compare_copies` / `apply_transfer` in `test_requirements_compare.py`. `test_requirements_compare_apply.py` posts that URL. |
| Consolidate | `/requirements/consolidate` | `studio/pack/pages.py` `consolidate_page` | `Handler._get` calls `studio.pack.pack_consolidate._consolidate_model`, then `consolidate_page`. POST `/requirements/consolidate/apply` redirects to the URL returned by `_apply_consolidation_form`. | `studio/pack/`. The model moved in MIG-71. The old server still dispatches the URL. | Extract gate passed. `test_cover_navigation.py` asserts `<h1>` and no traceback on GET when no project is open. Merge behavior stays asserted on `suggest_consolidations` / `apply_consolidation` in `test_requirements_consolidate.py`. `test_requirements_consolidate_apply.py` posts that URL. |
| Requirement editor | `/requirements/requirement/{id}` | `studio/pack/pages.py` `editor_page` | `Handler._get` calls `studio.pack.requirement_editor._editor_model`, then `editor_page`. POST save calls `_save_requirement_form`, which returns the `saved=1` URL. Sign POST later moved in MIG-45. Try-discovery later moved in MIG-46. | `studio/pack/`. Moved in MIG-77. The old server still dispatches the URL. | Extract gate passed. `test_requirements_ui.py` drives edit, sign, and publish through this page. `test_requirement_field_errors.py` asserts a missing edition redirects to this editor and marks the field. |
| Try-discovery file | `/requirements/requirement/{id}/try-discovery/file` | `studio/claim/try_discovery.py` `file_page` | `Handler._get` calls `studio.claim.try_discovery_file._try_discovery_file_model`, then `file_page`. | `studio/claim/` Discovery. The requirement editor only calls it. See Decided ownership. The model moved in MIG-79. The HTML moved in MIG-83. The old server still dispatches the URL. | Extract gate passed. `test_try_discovery_ui.py` `test_editor_try_discovery_lists_hits_without_checks` asserts the back link, `<mark>`, and `risk assessment` on this GET. |
| Demo requirement | `/requirement` | `studio/pack/requirement_page.py` `requirement_page` | `studio/pack/requirement_demo.py` `_demo_requirement` loads `packs/cra-baseline/CRA-ANNEX-VII-RISK.json` and calls `snapshot`, then `requirement_page`. The URL stays in `Handler._get` | `studio/pack/` as preserved demo behavior, not a second editor design. The page moved in MIG-62. The handler moved in MIG-78. The old server still dispatches the URL. | Extract gate passed. Same assertions as the baseline: `test_ui_smoke.py` asserts "cybersecurity risks" and `CRA-ANNEX-VII-RISK`. Without an open project, `_requires_open_project` in `app/server.py` still redirects `/requirement` to `/project`; `test_cover_navigation.py` follows that and asserts "Registered projects". |
| Discover packs | `/discover` and `/discover/repo` | `studio/claim/discover_page.py` `discover_page` | `Handler._get` calls `studio.claim.discover_model._discover_model` (`product=True` for `/discover/repo`), then `discover_page` | `studio/claim/`. The model moved in MIG-81. The page moved in MIG-84. The old server still dispatches the URL. | Extract gate passed. `test_ui_smoke.py` asserts the Pack and Claims columns and the absence of "Add repo" on `/discover`. `test_discover_layout.py` GETs `/discover/repo` and asserts the product view hides choices. `test_project_page.py` asserts GET `/discover` with no open repo shows the project list. |
| Discover claims overview | `/discover/claims` | `studio/claim/researcher.py` `overview_page` | `claims/ui/http.py` `handle_get` | `studio/claim/` | Asserted. `test_discover_claims_ui.py` and `test_claims_binding_ui.py` assert overview links. `test_rev03_review.py` asserts `return_to` survives onto this URL. |
| Discover one requirement | `/discover/claims/{id}` | `studio/claim/researcher.py` `requirement_page` | `handle_get` | `studio/claim/` | Asserted. `test_discover_claims_ui.py` asserts "law passage" on this GET and asserts HTTP errors for an unknown requirement and a bad timestamp. |
| Discover source file | `/discover/claims/{id}/file` | `studio/claim/researcher.py` `file_page` | `handle_get` | `studio/claim/` | Asserted inside `test_discover_claims_ui.py` `test_researcher_workflow_from_discover_to_claim` (file view of a candidate). The same test asserts the requirement page; the file GET is part of that method. |
| Claims editor | `/claims` | `studio/claim/claims_page.py` `claims_page` | `Handler._get` still builds the saved/cleared/signed/retired message, calls `studio.claim.claims_model._claims_model`, then calls `claims_page` | `studio/claim/`. The page moved in MIG-63. The model moved in MIG-80. The old server still dispatches the URL. | Extract gate passed. Same assertions as the baseline: `test_claims_binding_ui.py` GETs `/claims` and asserts created claims, rejection of an unknown requirement, sign, and reopen. `test_cover_navigation.py` GETs `/claims` with no open project and still gets a heading. Cover tests assert the nav link is absent. Those tests do not assert `open-repo.json` or a rewritten retired claim from GET `/claims`. |
| Scaffold | `/scaffold` | `app/scaffold_page.py` `scaffold_page`; `app/scaffold_write.py` `_write_scaffold` | `Handler._get` calls `scaffold_page()` with no arguments. `Handler._post` calls `_write_scaffold(ws, form)` and redirects to the returned URL, `/scaffold?wrote=1`. The query is not read. The stub is written under `Workspace.repo` (`root / "product"`). The function does not look up the open repo. `prepare_demo` registers `sample-product` at that same directory. | Its own Studio component and page, created as late as possible. See Decided ownership. Current stub behavior stays. The component directory, agents, and Repair are not created in this extract. | Extract gate passed. `test_ui_smoke.py` `test_open_project_scaffold_page_shows_the_stub_form` GETs `/scaffold` with an open project and asserts `<h1>Scaffold</h1>`, `action="/scaffold"`, and "The stub is not approved evidence." `test_cover_navigation.py` asserts `<h1>` and "Registered projects" on GET `/scaffold` with no open project. The same smoke file POSTs `/scaffold` and does not assert the stub file. |
| Check | `/check` | `studio/check/check_page.py` `check_page` | `Handler._get` calls `studio.check.check_model._check_editor_model`, then `studio.check.check_model._check_report`, then `check_page`. `_check_message` stays in `app/server.py`. | `studio/check/` UI, calling future `curbcheck/api.py`. The engine stays in Curbcheck. The page moved in MIG-64. The model moved in MIG-82. The old server still dispatches the URL. | Extract gate passed. `test_ui_smoke.py` asserts `claim-risk` and `fail` after POST. `test_check_editor.py` and `test_sys03_door.py` assert named packs, directory fields, and dated run-result files. Without an open project, `_requires_open_project` redirects `/check` to `/project`; `test_cover_navigation.py` follows that and asserts "Registered projects". |
| Review | `/review` | `studio/review/review_page.py` `review_page` | `app/review_model.py` `_review_get` calls `_review_view` and `_door_chrome`, then `review_page`. The URL stays in `Handler._get`. On a missing `curbpack.json` it still renders the same function with `error`. | `studio/review/`. The page moved in MIG-65. The model is still `app/review_model.py`. The old server still dispatches the URL. | Extract gate passed. `test_ui_smoke.py` asserts "not saved" and "Compile writes the report" before compile, and asserts POST `/review` is HTTP 400 until a report file exists. `test_rev03_review.py` asserts grouping, seals, path dialogs, and decisions. `test_review_compile.py` calls `review_page` directly. Without an open project, `_requires_open_project` redirects `/review` to `/project`; `test_cover_navigation.py` follows that and asserts "Registered projects". |
| Studio settings | `/studio` | `app/studio_page.py` `studio_page`; `app/studio_model.py` `_studio_model` and `_save_studio` | `Handler._get` calls `app.studio_model._studio_model` and `_studio_message`, then `studio_page`. `Handler._post` calls `_save_studio` and redirects to the returned URL. | Shell configuration, not Check and not Review. Extract only; not moved into `studio/`. | Extract gate passed. `test_sys03_door.py` `test_studio_page_creates_and_edits_curbpack_studio_json` asserts create, cancel, and edit of `curbpack-studio.json`. Without an open project, `_requires_open_project` redirects `/studio` to `/project`; `test_cover_navigation.py` follows that and asserts "Registered projects". |
| Error / not found | any other GET | `app/pages.py` `page` | `Handler._fail` and the final `else` of `_get` | Shell | Partial. Unknown discover-claim ids raise and become HTTP errors in `test_discover_claims_ui.py`. No test was found that asserts the literal "Unknown page." body. |
| Job dialogs (fragments, not top-level pages) | polled from extract, discover, and try-discovery pages | `studio/pack/pages.py` `job_fragment`, `progress_dialog` in `app/pages.py` | pages embed `data-poll` | Same owner as the page that embeds them | The fragment URLs are covered with the job handlers below. |

Shared HTML helpers that later page extractions must keep importable from `app.pages`: `page`, `_flash`, `_reading`, `_current_project_label`, `progress_dialog`, and `repo_config_panel`. **Fact.** `app/cover.py` imports `page` and `_flash`. `studio/pack/requirement_page.py` imports `page`, `_flash`, and `_reading`. `app/studio_page.py` imports `page`, `_flash`, and `_current_project_label`. `studio/check/check_page.py` imports `page`, `_flash`, and `repo_config_panel`. `studio/claim/claims_page.py` imports `page`, `_flash`, and `repo_config_panel`. `studio/review/review_page.py` imports `page`, `_flash`, `_reading`, and `repo_config_panel`. `app/scaffold_page.py` imports `page` and `_flash`. `studio/pack/pages.py`, `requirements/ui/publication_page.py`, `studio/claim/discover_page.py`, `studio/claim/researcher.py`, and `studio/claim/try_discovery.py` import `page` and, for some of them, `progress_dialog` or `repo_config_panel`. `tests/test_review_compile.py` imports `review_page` from `studio.review.review_page`.

## HTTP handlers

Dispatcher: `app/server.py` `Handler.do_GET` / `do_POST`. Discover-claim and feedback paths return from `claims/ui/http.py` before the generic branches. Methods are the methods that branch handles. A path that is not listed falls through to "Unknown page." (GET) or `ModelError` "a known action" (POST).

Verification words: **Asserted** means a test issues that request and a later assertion checks the body, status, or a file that request writes. **Domain** means the underlying function is asserted and this URL is not. **Smoke** means the assertion is only a heading or the absence of a traceback. **None** means no such assertion was found.

| Method and path | Handler behavior (fact) | Domain functions used | Target owner (judgment) | Tests whose assertions were inspected |
| --- | --- | --- | --- | --- |
| GET `/vendor/jsondiffpatch.js`, `/vendor/jsondiffpatch.css`, `/icons/curbpack-icon.svg` | `_send_vendor` reads the mapped file | none | `studio/pack/` pages for the diff assets; the icon is shell chrome | **Partial.** `test_requirements_compare.py` asserts the JS path is in the extract-review page, GET returns 200, and the body contains `jsondiffpatch`. **None** for the CSS or the SVG. The SVG file is tracked but omitted from the ZIP. |
| GET `/requirements/jobs/{id}` | `_send_job` → JSON `read_job` | `requirements/jobs.py` `read_job` | `studio/pack/` | **Asserted.** `test_requirements_ui.py` `_wait_job` GETs this URL and `test_catalog_edit_sign_publish_and_extract` asserts `failed["status"] == "failed"`. |
| POST `/requirements/jobs/{id}/abort` | `studio/pack/extract_abort.py` `_abort_extract` strips the document and returns `/requirements?document=` plus that value and `&job=` plus the job id, or `/requirements?job=` when the stripped document is empty. Neither value is quoted. The job id stays parsed in `Handler._post`. | `requirements/jobs.py` `request_abort` | `studio/pack/`. Moved in MIG-67. The old server still dispatches the URL. | **Asserted.** `test_requirements_job_abort.py` posts the URL. A missing job is HTTP 400 and does not create the job file. A running job with `document` redirects to `/requirements?document=doc-1&job=job-1` and the file status is `aborted`. A running job without `document` redirects to `/requirements?job=job-2`. `test_requirements_jobs.py` still calls `request_abort` directly. |
| GET `/discover/jobs/{id}` | `_send_discover_job` | `discovery/jobs.py` `read_job` | `studio/claim/` | **Asserted.** `test_sys03_door.py` asserts `job["status"] == "done"` after GET. `test_discover_claims_ui.py` polls the same URL. |
| POST `/discover/jobs/{id}/abort` | `studio/claim/discover_model.py` `_abort_discover` returns `/discover?job=` plus the job id. The job id is not quoted. The job id stays parsed in `Handler._post`. | `discovery/jobs.py` `request_abort` | `studio/claim/` | **Asserted.** `test_discover_job_abort.py` posts the URL. With no open project the response is `/project` and the job stays `running`. A missing job is HTTP 400. A running job redirects to `/discover?job=job-1` and the file status is `aborted`. `test_discover_repos.py` still calls `request_abort` directly. |
| GET `/requirements/try-discovery/jobs/{id}` | `_send_try_job` | `discovery/try_run.py` `read_try_job` | `studio/claim/` Discovery. See Decided ownership. Not moved yet. | **Asserted.** `test_try_discovery_ui.py` asserts `status == "done"`. |
| GET `/discover/browse` | JSON `list_directories` | `discovery/browse.py` | `studio/claim/` | **Asserted.** `test_discover_browse.py` asserts `payload["path"]` and the child directory name. `test_lists_child_dirs_and_parent` asserts `list_directories` directly. |
| GET `/project` | `project_page` | `project_selector.project_model` | Shell | **Asserted.** See the Project page row. |
| POST `/project` | `handle_project_post`, redirect. `ModelError` re-renders the page with the error. | `app/project_selector.py` | Shell | **Asserted.** `test_project_page.py` asserts the selected repo id after `action=select`. |
| GET `/` | `app.home_model._home_model`, then `app/cover.py` `cover`. The URL and `_home_message` stay in `app/server.py`. | `requirements/workspace.py` `ensure_default_selection`, `read_selection`, `list_pack_options`, `resolve_selected_pack`; `_sync_adapter_for_pack` | Shell. Extract only; not moved into `studio/`. | **Asserted.** See the Home row. |
| POST `/prepare` | `app.prepare_post._prepare_workspace`. The URL stays in `app/server.py`. | `demo_setup.py` `prepare_demo` | Shell demo fixture. Not a Pack lifecycle operation. Extract only; not moved into `studio/`. | **Asserted.** `test_prepare_post.py` posts `/prepare`, follows the redirect, and asserts a second post is HTTP 400. `test_ui_smoke.py` still calls `prepare_demo` directly. |
| POST `/select-pack` | `app.home_model._select_pack`, which redirects to `/?selected=1`. The URL stays in `app/server.py`. | `requirements/workspace.py` `mark_selected`, `mark_published_selected`; `_sync_adapter_for_pack` stays in `app/server.py`. | `studio/pack/`. Extract only; not moved into `studio/`. | **Asserted.** `test_pilot_pack_selection.py` asserts Home does not contain `/select-pack`, then POSTs a working copy and asserts GET `/requirements/copy` contains that timestamp and `REQ-A`. A second POST of the published ref asserts `curbpack.json` bytes are unchanged. |
| GET `/requirements` | Without `document`, `Handler._get` calls `studio.pack.documents_model._documents_model`, then `documents_page`. With `document`, it calls `studio.pack.catalog_model._catalog_model`, then `catalog_page`. | catalog, workspace, door. Both view-models still call shared helpers in `app/server.py`, including `_sync_open_repo`, `_catalog_job`, and `_catalog_message`. | `studio/pack/`. The sections model moved in MIG-75. The sources model moved in MIG-76. The old server still dispatches the URL. | **Asserted.** See the Pack sources and Pack sections rows. |
| POST `/requirements/source` | `studio.pack.inspect_model._select_source`. The URL stays in `app/server.py`. | `requirements/workspace.py` `mark_source_adapter`, then `_load_adapter`. | `studio/pack/`. Moved in MIG-69. The old server still dispatches the URL. | **Asserted.** `test_requirements_source.py` posts an empty id, an unknown id, and `cra`. |
| POST `/requirements/start-empty` | `studio.pack.empty_folder._start_empty_folder`. The URL stays in `app/server.py`. | `discovery/repos.py` `add_repo` and `save_repos`, then `set_open_repo`. | `studio/pack/`. Moved in MIG-66. The old server still dispatches the URL. | **Asserted.** `test_requirements_start_empty.py` posts a blank folder and `empty-product` twice. |
| POST `/requirements/curbpack` | `studio.pack.documents_model._save_curbpack`. The URL stays in `app/server.py`. `action=save` calls `_save_curbpack_form`. | `discovery/door.py` `set_open_repo`, `created_curbpack`; `common/validate.py` `validate_curbpack_config` | Shell for the open repo; path fields are workspace config (`docs/reference/workspace.md`), not a new schema. The handler moved in MIG-76 with the sources model. The path fields stay workspace config. The old server still dispatches the URL. | **Asserted.** `test_sys03_door.py` asserts `cra-xml` appears after save and that saving one path field leaves the other file unchanged. |
| POST `/requirements/documents` | `studio.pack.documents_model._save_pack_document`. The URL stays in `app/server.py`. `action=update` calls `_update_pack_info`. Any other action calls `_add_pack_to_repo`. | `_write_curbpack` stays in `app/server.py` because `tests/test_sys03_door.py` imports it. | `studio/pack/`. Moved in MIG-76. The old server still dispatches the URL. | **Asserted.** `test_requirements_catalog.py` `test_add_via_http` and `test_sys03_door.py` post this path. `test_requirements_ui.py` asserts the saved pack URL/name. |
| POST `/requirements/catalog` | `studio.pack.catalog_model._add_catalog_section`. The URL stays in `app/server.py`. The function calls `_add_pack_section`. | `studio/pack/catalog_model.py` `_add_pack_section`. `_locate_repo_pack` and `_adapter_for_url` stay in `app/server.py`. | `studio/pack/`. Moved in MIG-75. The old server still dispatches the URL. | **Asserted.** `test_requirements_catalog.py` `test_add_via_http` POSTs section `V` on `cra-annex-v` and asserts HTTP 400 with body containing "can be extracted". `test_requirements_ui.py` POSTs `fresh-nis` section `Art.1` and asserts the Extract button. |
| POST `/requirements/select` | `studio.pack.copy_model._select_working_copy`. The URL stays in `app/server.py`. | `requirements/workspace.py` `mark_source_adapter`, `mark_selected`, `selected_source_adapter`. `_load_adapter` stays in `app/server.py`. | `studio/pack/`. Moved in MIG-73. The old server still dispatches the URL. | **Asserted.** `test_requirements_ui.py` posts `/requirements/select` with `next=edit` and then reads `/requirements/copy`. |
| POST `/requirements/extract` | `studio.pack.extract_start._start_extract`. The URL stays in `app/server.py`. | `requirements/jobs.py` `start_extract_job`. `_load_adapter` and `_locate_repo_pack` stay in `app/server.py`. | `studio/pack/`. Moved in MIG-68. The old server still dispatches the URL. | **Asserted.** `test_requirements_ui.py` starts extract through this POST and asserts job failure leaves the published copy unchanged. A dedicated assertion for the "not ready" `ModelError` on this POST was not found. |
| POST `/requirements/requirement/{id}` | `studio.pack.requirement_editor._save_requirement_form` returns the `saved=1` URL. The path parse stays in `app/server.py`. | `requirements/editing.py` `apply_edits`, `save_working_requirement` | `studio/pack/`. Moved in MIG-77. The old server still dispatches the URL. | **Asserted.** `test_requirements_ui.py` and `test_requirement_field_errors.py`. Direct edit/reload is also `test_m1_requirement.py` and `test_requirements_publish.py` (`apply_edits`, stale save does not write). |
| POST `/requirements/requirement/{id}/sign` | `studio.pack.requirement_editor._sign_requirement`. The path parse stays in `app/server.py`. | `requirements/editing.py` `approve_working_copy` or `publish_requirement`, then `save_working_requirement`. `load_or_create_key` stays available to other handlers. | `studio/pack/`. Moved in MIG-77. The old server still dispatches the URL. | **Asserted** as part of `test_requirements_ui.py` (sign then publish). Direct seal invalidation is `test_m1_requirement.py` and `test_requirements_publish.py`. |
| POST `/requirements/requirement/{id}/try-discovery` | `studio.pack.requirement_editor._run_try_discovery`. The path parse stays in `app/server.py`. | `discovery/try_run.py` `start_try_job`. | `studio/claim/` Discovery. The editor only calls it. See Decided ownership. The function moved in MIG-77 with `studio/pack/requirement_editor.py`. It still only calls `discovery/try_run.py`. The old server still dispatches the URL. | **Asserted.** `test_try_discovery_ui.py` asserts the progress dialog and a done job. |
| POST `/requirements/seal` | `app.publication_model._seal_selected`. The URL stays in `app/server.py`. | `requirements/editing.py` `seal_pack_directory`. `load_or_create_key` and `_now` stay available to other handlers. | Legacy functionality pending retirement under EP-11. Extract only; not rebuilt and not moved into `studio/`. | **Asserted.** `test_requirements_ui.py` posts the seal, then publish. `test_m1_requirement.py` asserts a directory seal breaks when a file changes. |
| POST `/requirements/consolidate/apply` | `studio.pack.pack_consolidate._apply_consolidation_form` returns `/requirements/consolidate?merged=1`. The URL stays in `app/server.py`. | `requirements/consolidate.py` `apply_consolidation` | `studio/pack/`. Moved in MIG-71. The old server still dispatches the URL. | **Asserted.** `test_requirements_consolidate_apply.py` posts the URL. With no selected copy the response is HTTP 400 and the sibling file stays. With a selected copy the response redirects to `/requirements/consolidate?merged=1` and the sibling file is removed. `test_requirements_consolidate.py` still asserts the domain merge. |
| POST `/requirements/extract/review` | `studio.pack.extract_review._apply_extraction_review`, then redirect to the returned path. The URL stays in `app/server.py`. | `requirements/compare.py` `apply_extraction_choices` | `studio/pack/`. Moved in MIG-74. The old server still dispatches the URL. | **Asserted.** See the extract-review page row. |
| POST `/requirements/compare/apply` | `studio.pack.pack_compare._apply_compare_form` returns `/requirements/compare?left={source}&right={destination}`. The URL stays in `app/server.py`. | `requirements/compare.py` `apply_transfer` | `studio/pack/`. Moved in MIG-70. The old server still dispatches the URL. | **Asserted.** `test_requirements_compare_apply.py` posts the URL. A published destination is HTTP 400 and the destination hint stays. A working destination redirects to the unquoted left and right timestamps and saves the posted hint. `test_requirements_compare.py` still asserts the domain transfer. |
| GET `/requirements/export` | `studio.pack.pack_export._export_model`, then `export_page`. The URL stays in `app/server.py`. | `requirements/workspace.py` `selected_copy` | `studio/pack/`. Moved in MIG-72. The old server still dispatches the URL. | **Asserted.** See the Export page row. |
| POST `/requirements/export` | `studio.pack.pack_export._export_selected` writes the directory or redirects on conflict. The URL stays in `app/server.py`. | `requirements/workspace.py` `export_pack` | `studio/pack/`. Moved in MIG-72. The old server still dispatches the URL. | **Asserted.** `test_requirements_export.py` asserts loadable output, no diagnostics in the export, overwrite, and failed overwrite restoring the previous directory. |
| GET/POST `/requirements/publish` | GET calls `app.publication_model._publication_model`, then `publication_page`. POST calls `app.publication_model._publish_selected`. Both URLs stay in `app/server.py`. | `requirements/workspace.py` `publish_pack` on POST. GET reads `read_pack_seal` and `list_publication_blockers`. | Legacy functionality pending retirement under EP-11. Extract only; not rebuilt and not moved into `studio/`. | **Asserted.** See Publish page. |
| GET `/discover`, GET `/discover/repo` | `studio.claim.discover_model._discover_model`, then `discover_page`. The URL stays in `app/server.py`. | `_sync_open_repo`, `discovery/jobs.py` `read_job` and `reviewable_targets`, `discovery/door.py` pack reads, `claims/bind.py` `read_claims` and `common/store.py` `load_claim` | `studio/claim/`. Moved in MIG-81. The old server still dispatches the URL. | **Asserted.** See Discover packs. |
| POST `/discover/repos` | `studio.claim.discover_model._add_discover_repo`. The URL stays in `app/server.py`. | `discovery/repos.py` `add_repo` and `save_repos`, then `set_open_repo`. | `studio/claim/`. Moved in MIG-81. The old server still dispatches the URL. | **Asserted.** `test_discover_claims_ui.py` posts it before the researcher flow. `test_discover_repos.py` asserts duplicate and non-directory rejection on `add_repo` directly. |
| POST `/discover/run` | `studio.claim.discover_model._start_discover`. The URL stays in `app/server.py`. | `discovery/jobs.py` `start_discover_job`. A named `pack_id` uses `_start_pack_discover`. | `studio/claim/`. Moved in MIG-81. The old server still dispatches the URL. | **Asserted.** `test_sys03_door.py` asserts the poll URL and `status == "done"`. `test_discover_claims_ui.py` asserts `action="/discover/run"` and runs a job. |
| GET `/discover/claims`, `/discover/claims/{id}`, `/discover/claims/{id}/file` | `handle_get` | `discovery/present.py`, `discovery/search.py` `read_source_text`, `claims/bind.py` `read_claims` | `studio/claim/` | **Asserted.** See the three discover-claim page rows. |
| POST `/discover/feedback/vote` | `save_vote` | `discovery/feedback.py` | `studio/claim/` | **Asserted** in `test_discover_claims_ui.py` and `test_rev03_review.py` (return-to and take/keep). Direct round-trip: `test_discover_feedback.py` asserts a bad probe does not write. |
| POST `/discover/feedback/checks` | maps the form to a Check, then `save_check` and/or `rebind` | `claims/ui/http.py` `_check_from_form`, `discovery/feedback.py`, `claims/bind.py` | `studio/claim/` | **Asserted.** `test_discover_claims_ui.py` `test_researcher_workflow_from_discover_to_claim` posts this path and later asserts exactly one claim JSON under the product claims directory. `test_claims_binding_ui.py` asserts the path binds the requirement the user picked when two ids exist. |
| POST `/discover/feedback/add` | `add_finding` | `discovery/feedback.py` | `studio/claim/` | **Asserted** in `test_discover_claims_ui.py` and `test_review_replace_flow.py`. `test_discover_feedback.py` asserts a finding needs a file and a rationale. |
| POST `/discover/feedback/motivation` | keep dismisses; take copies the sentence onto the Claim | `dismiss_why`, `rebind`, `write_claim` | `studio/claim/` | **Asserted.** `test_discover_claims_ui.py` `test_clicking_keeps_the_claim_or_copies_the_sentence`. |
| POST `/discover/claims/create` | `create_configured_claims` when the finding has checks and a description; otherwise re-renders the page with a notice | `claims/bind.py` | `studio/claim/` | **None** for this URL. No test contains `/discover/claims/create`. `test_create_configured_claims.py` asserts the function: one claim for two checks, a repeat is unchanged, a signed claim is not overwritten, an invalid check blocks the write. |
| GET `/requirement` | `studio/pack/requirement_page.py` `requirement_page` | `studio/pack/requirement_demo.py` `_demo_requirement` calls `load_requirement` and `snapshot` | `studio/pack/` demo. The page moved in MIG-62. The handler moved in MIG-78. The old server still dispatches the URL. | **Asserted.** `test_ui_smoke.py` asserts the requirement text. See MIG-02 and MIG-53. |
| POST `/requirement` | `studio/pack/requirement_demo.py` `_save_demo_requirement` returns `/requirement?saved=1`. The URL stays in `Handler._post`. | `requirements/editing.py` | `studio/pack/` demo. Moved in MIG-78. The old server still dispatches the URL. | **Asserted.** `test_requirement_demo_post.py` posts the URL. With no open project the response is `/project` and the demo file is not created. After `prepare_demo`, the response is `/requirement?saved=1` and the posted note is saved. This is the demo save, not the pack-editor POST. |
| POST `/publish` | `studio/pack/requirement_demo.py` `_publish_demo_requirement` returns `/requirement?published=1`. The URL stays in `Handler._post`. | `requirements/editing.py`, keystore | `studio/pack/` demo. Not a new Publish product. Moved in MIG-78. The old server still dispatches the URL. | **Asserted.** `test_requirement_demo_publish.py` posts the URL. A missing sample is HTTP 400 after `keys.json` is written for a new name, and the requirement file is absent. After `prepare_demo`, the response is `/requirement?published=1` and the requirement is signed. This is the demo publish, not the Pack publish. |
| POST `/seal-pack` | `studio/pack/requirement_demo.py` `_seal_demo_pack` returns `/requirement?sealed=1`. The URL stays in `Handler._post`. | `requirements/editing.py` | `studio/pack/` demo. Moved in MIG-78. The old server still dispatches the URL. | **Asserted.** `test_requirement_demo_seal.py` posts the URL. A missing pack is HTTP 400 after `keys.json` is written for a new name, and `pack.json` is absent. After `prepare_demo`, the response is `/requirement?sealed=1` and `pack.json` contains `signed`. This is the demo seal, not Pack publish. |
| GET `/claims` | `studio.claim.claims_model._claims_model`, then `claims_page`. The URL and the saved/cleared/signed/retired message stay in `app/server.py`. | `common/store.py` `load_claims`, `claims/bind.py` `law_passages` and `read_claim_seal`, `claims/ui/coverage.py` `load_run` | `studio/claim/`. The page moved in MIG-63. The model moved in MIG-80. The old server still dispatches the URL. | **Asserted.** See MIG-24 and the Claims editor row. |
| POST `/claims` | `Handler._post` calls `studio.claim.claims_model._create_claim` and redirects to the returned URL. | `claims/bind.py` `require_requirement_id`, `build_claim`, and `write_claim` | `studio/claim/`. Moved in MIG-80. The old server still dispatches the URL. | **Asserted.** `test_claims_binding_ui.py` asserts two claims and rejects an unknown requirement id. `test_ui_smoke.py` posts a claim and later asserts the check failure names it. `test_m3_claims.py` asserts rebind leaves the requirement and an unknown check is rejected, without HTTP. |
| POST `/claims/{id}` | `Handler._post` calls `studio.claim.claims_model._update_claim` and redirects to the returned URL. | `claims/bind.py` `read_claim`, `rebind_from_fields`, and `write_claim` | `studio/claim/`. Moved in MIG-80. The old server still dispatches the URL. | **Asserted.** `test_claims_binding_ui.py` `test_sign_edit_reopen_and_direct_create` asserts the cleared seal. |
| POST `/claims/{id}/retire` | `Handler._post` calls `studio.claim.claims_model._retire_claim` and redirects to the returned URL. | `claims/bind.py` `retire_claim` | `studio/claim/`. Moved in MIG-80. The old server still dispatches the URL. | **Asserted.** `test_review_replace_flow.py` posts `/claims/claim-old/retire` and asserts the file is gone. `test_m3_claims.py` also asserts `retire_claim` directly. `test_review_coverage.py` asserts `retire_warning`, not the delete. |
| POST `/claims/{id}/sign` | `Handler._post` calls `studio.claim.claims_model._sign_claim` and redirects to the returned URL. | `claims/bind.py` `read_claim`, `sign_claim`, and `write_claim`; `common/keystore.py` `load_or_create_key` | `studio/claim/`. Moved in MIG-80. The old server still dispatches the URL. | **Asserted** in `test_claims_binding_ui.py` (signed page). `test_claim_workflow.py` asserts a signature survives a check run, without this URL. |
| GET/POST `/scaffold` | GET calls `app/scaffold_page.py` `scaffold_page()`; POST calls `app.scaffold_write._write_scaffold` and redirects to the returned URL | `scaffold/stub.py` `write_stub`, called from `app/scaffold_write.py`. The URL and redirect stay in `app/server.py`. | Own Studio component, as late as possible. See Decided ownership. Current routes stay. Agents and Repair are not this extract. | **Asserted** for the GET body. `test_ui_smoke.py` `test_open_project_scaffold_page_shows_the_stub_form` asserts the heading, form action, and the not-approved-evidence sentence. POST in that file still does not assert the stub file. `test_e2e_annex_vii.py` calls `write_stub` / `is_stub` directly. `test_cover_navigation.py` asserts the closed-project redirect. |
| GET `/check` | `studio.check.check_model._check_editor_model`, then `studio.check.check_model._check_report`, then `check_page`. The URL stays in `app/server.py`. | `checks/run.py` `_pack_version_dir`, `packs_dir`, `process_exit_code`; `common/store.py` `load_run_result` | `studio/check/`. The page moved in MIG-64. The model moved in MIG-82. The old server still dispatches the URL. | **Asserted.** See the Check page row. |
| POST `/check` | `studio.check.check_model._run_check`, then redirect to the returned URL. The URL stays in `app/server.py`. | `checks/run.py` `new_run_result_path`, `results_dir`, `run_and_write` | `studio/check/` adapter. Engine: future `curbcheck/`. Moved in MIG-82. The old server still dispatches the URL. | **Asserted.** `test_ui_smoke.py` asserts `fail`. `test_sys03_door.py` `test_check_runs_the_open_repository_and_keeps_dated_results` asserts a second run keeps the first file. `test_chk08_studio.py` posts `/check`. `test_chk07_curbcheck.py` asserts the CLI writes the same kind of dated file and that stdout-only writes nothing. |
| GET `/review` | `app.review_model._review_get`, which calls `_review_view`, `_door_chrome`, and `review_page`. The URL stays in `app/server.py`. | `review/present.py`, `review/compile.py` loaders, `review/gitseal.py`, `common/store.py` `load_claims` | `studio/review/`. The page moved in MIG-65. The model is still `app/review_model.py`. The old server still dispatches the URL. | **Asserted.** See the Review row. |
| POST `/review/compile` | `app.review_model._compile_review`, then redirect to the returned URL. The URL stays in `app/server.py`. | `review/compile.py` `compile_report` and `write_report` | `studio/compile/` for assembly. The route may stay a Review action that calls Compile. Not moved in this extract. | **Asserted.** `test_ui_smoke.py` asserts exactly one new `review-report_*.json` and that the decision text is still absent. `test_rev03_review.py` asserts compile without a selected result writes nothing, and a missing or changed claim does not write. `test_review_compile.py` asserts the embedded run omits stored legal sentences. |
| POST `/review` | `app.review_model._save_review_decision`, then redirect to the returned URL. The URL stays in `app/server.py`. | `review/compile.py` `save_report_decision` | `studio/review/` | **Asserted.** `test_ui_smoke.py` asserts HTTP 400 before a file exists and asserts the decision text after compile. `test_review_report_kept.py` asserts a later check run does not delete a signed report. |
| POST `/review/sign` | `app.review_model._sign_review`, then redirect to the returned URL. The URL stays in `app/server.py`. | `review/compile.py` `save_report_signature`, `common/keystore.py` `load_or_create_key` | `studio/review/` | **Asserted.** `test_review_replace_flow.py` and `test_rev03_review.py` `test_decision_and_seal_stay_separate_from_check_status`. `test_compile_pdf.py` asserts the PDF does not call a recorded signature verified. |
| GET/POST `/studio` | GET calls `app.studio_model._studio_model`, then `studio_page`. POST calls `app.studio_model._save_studio` and redirects to the returned URL. The URL stays in `app/server.py`. | `discovery/studio.py` `created_studio_config`, `editor_values`, `studio_file` on GET. `save_studio_config` and `studio_from_form` on POST. | Shell. Extract only; not moved into `studio/`. | **Asserted.** See the Studio settings row. |

Open-project gate, **fact:** `_requires_open_project` is true for `/`, `/requirements`, `/studio`, `/discover`, `/discover/repo`, `/check`, `/review`, `/requirement`, `/scaffold`, `/discover/run`, `/discover/jobs/…`, `/discover/claims…`, `/discover/feedback…`, and `/review/…`, `/studio/…`. It is false for `/requirements/…` subpaths other than exact `/requirements`, for `/project`, `/claims`, `/prepare`, `/select-pack`, and the demo `/publish` and `/seal-pack`. Failure redirects to `/project`. `test_project_page.py` asserts GET `/discover` with no open repo shows the project list. `test_cover_navigation.py` asserts `/check`, `/review`, `/studio`, `/requirement`, and `/scaffold` show "Registered projects" in that situation, and asserts `/claims`, `/requirements/compare`, and `/requirements/consolidate` still return a heading rather than a traceback.

The previous unverified route table in this file listed `/abort*` and `/try-discovery/file*` as if they were top-level paths. **Fact:** abort is only a suffix of the two job collections above. The try-discovery file page is `/requirements/requirement/{id}/try-discovery/file`.

## CLI and other entry points

| Command | Call path | Target | Tests inspected |
| --- | --- | --- | --- |
| `make start` / `python -m app` | `app/__main__.py` → `app.server.main` → `--workspace` (default workspace), `--host` `127.0.0.1`, `--port` `8770` → `serve` | `studio/app.py` eventually starts the process and registers routers. Flags stay until a separate change. | `test_stop_app.py` asserts stop against a listener. No test asserts `main()`'s argparse itself. |
| `make stop` | `scripts/stop_app.py` | scripts, not a product component | **Asserted.** `test_stop_app.py` asserts lsof/ss/netstat naming and that a free port stays quiet. |
| `python -m checks` | `checks/__main__.py` `_cli`: `--defaults`, `--repo`, `--packs`, `--requirements`, `-j/--json`, `-o/--out`, `--skip` | `curbcheck/cli.py` → `curbcheck/api.py` | **Asserted.** `test_chk07_curbcheck.py` asserts defaults JSON, dated results, both `-j` and `-o`, exit 2 when a pack id is a path, and no file written for invalid `curbpack.json`. |
| `curbcheck-exist`, `curbcheck-contents`, `curbcheck-git`, `curbcheck-node` | `checks/bin/*` or argv0 dispatch in `checks/__main__.py` → `checks/toolmain.py` → `checks/commands.py` | `curbcheck/checks/` | **Asserted.** `test_curbcheck_package.py` asserts exist/contents through the tool entry, git fresh/author, and dep_ban. `test_check_dispatch.py` asserts a separate executable receives check id, repo, and args, and a missing tool fails closed while the next check still runs. `test_git_checks.py` and `test_m4_checks.py` assert the check results. |
| `compile-pdf.py` / `python -m` is not wired; the script calls `compile.cli.main` | `--report`, `--out` → `compile.pdf.compile_pdf` | `studio/compile/` | **Asserted.** `test_compile_pdf.py` asserts a readable PDF, an unchanged source report, no write when the parent is missing, and rejection of a changed claim. |
| `scripts/release/publish.py`, `verify.py`, `smoke.py` | CI release of built artifacts | scripts. Not Pack Publish. | **Asserted** in `test_release_publish.py` (tag, checksum notes, refusal of a run that has not passed). This is not the in-app `/requirements/publish` flow. |
| `scripts/check_story_plan.py` | plan-file structure check | not a product runtime | **Asserted** by `test_story_plan_contract.py`. Out of EP-02 product migration. |

No Pack, Claim, or Review CLI exists. EP-09 would add thin CLIs later. That is not this stage.

## Module → responsibility → target → tests

This is the current implementation map. It is not a move list. One later change takes one page or one handler.

| Current module | Responsibility observed | Target component | Tests that assert this module's behavior |
| --- | --- | --- | --- |
| `app/server.py` | Dispatch, gate, view-models, several validations and writes | Temporary adapter, then delete per route | Most HTTP tests import `make_handler`. `test_requirement_field_errors.py` imports `_requirement_editor_for_error`. `test_sys03_door.py` imports `_write_curbpack`. `_write_curbpack` stays here as a compatibility entry because that test imports it and `studio/pack/documents_model.py` calls it. It is not permanent domain logic in the server. It moves when those callers and the test move. |
| `app/pages.py` | Shared chrome (`page`, `_flash`, `_reading`, `_current_project_label`, `progress_dialog`, `repo_config_panel`) | Stays importable until each consumer has moved. | Importers are the extracted pages and the requirements and claims UI modules. |
| `app/cover.py` | Home HTML only | Shell, after a later move. Not `studio/` yet. | `test_cover_navigation.py`, `test_ui_smoke.py`, `test_pilot_pack_selection.py` assert GET `/`. |
| `app/home_model.py` | Home GET model and pack-selection POST for `/` and `/select-pack` | Shell, after a later move. Not `studio/` yet. | `test_cover_navigation.py`, `test_ui_smoke.py`, `test_pilot_pack_selection.py`. They assert the cover, the closed-project redirect, and that `selection.json` is absent when the workspace has no pack. The HTTP tests do not assert a created `selection.json` or `source_adapter.json` from GET `/`. `test_pilot_pack_selection.py` `test_default_is_latest_working_and_explicit_selection_is_stable` calls `ensure_default_selection` directly and asserts the later working copy. |
| `studio/pack/requirement_page.py` | Demo `/requirement` HTML only | `studio/pack/`. The old server still dispatches the URL. | `test_ui_smoke.py` asserts GET `/requirement`. `test_cover_navigation.py` GETs `/requirement` when no project is open. |
| `studio/pack/requirement_demo.py` | Demo `/requirement` load, save, publish, and pack seal | `studio/pack/`. The old server still dispatches the URLs. | `test_ui_smoke.py` asserts GET `/requirement`. `test_requirement_demo_post.py` posts `/requirement`. `test_requirement_demo_publish.py` posts `/publish`. `test_requirement_demo_seal.py` posts `/seal-pack`. |
| `app/studio_page.py` | Studio `/studio` HTML only | Shell, after a later move. Not `studio/` yet. | `test_sys03_door.py` `test_studio_page_creates_and_edits_curbpack_studio_json` asserts create, cancel, and edit. `test_cover_navigation.py` GETs `/studio` when no project is open. |
| `app/studio_model.py` | Studio settings GET model and POST for `/studio` | Shell, after a later move. Not `studio/` yet. | `test_sys03_door.py` `test_studio_page_creates_and_edits_curbpack_studio_json`. `test_cover_navigation.py` asserts the closed-project redirect. |
| `studio/check/check_page.py` | Check `/check` HTML only | `studio/check/`. The old server still dispatches the URL. | `test_check_editor.py` asserts named packs and directory fields. `test_sys03_door.py` `test_check_runs_the_open_repository_and_keeps_dated_results` asserts dated run-result files. `test_ui_smoke.py` POSTs `/check`. `test_cover_navigation.py` GETs `/check` when no project is open. |
| `studio/check/check_model.py` | Check GET model, run reader, and POST `/check` | `studio/check/`. The old server still dispatches the URLs. | `test_check_editor.py`, `test_sys03_door.py` `CheckIoTest`, `test_ui_smoke.py`, `test_chk08_studio.py`, `test_cover_navigation.py`. |
| `studio/claim/claims_page.py` | Claims editor `/claims` HTML only | `studio/claim/`. The old server still dispatches the URL. | `test_claims_binding_ui.py` GETs `/claims`. `test_cover_navigation.py` GETs `/claims` when no project is open. `test_ui_smoke.py` and `test_review_replace_flow.py` post claim actions. |
| `studio/claim/claims_model.py` | Claims GET model and the create, edit, sign, and retire POSTs for `/claims` | `studio/claim/`. The old server still dispatches the URLs. | `test_claims_binding_ui.py`, `test_cover_navigation.py`, `test_ui_smoke.py`, `test_review_replace_flow.py`. |
| `studio/review/review_page.py` | Review `/review` HTML only | `studio/review/`. The old server still dispatches the URL. | `test_rev03_review.py`, `test_review_compile.py` (imports `review_page`), `test_ui_smoke.py`, `test_cover_navigation.py`. |
| `app/review_model.py` | Review GET model, page assembly, compile POST, decision POST, and sign POST for `/review` | GET model moved in MIG-112 to `studio/review/model.py`. Decision and signature bodies are in `studio/review/impl/`. Compile assembly is in `studio/compile/impl/`. The POST adapters and the HTML response stay here. | `test_rev03_review.py`, `test_review_compile.py`, `test_ui_smoke.py`, `test_review_report_kept.py`, `test_review_replace_flow.py`, `test_cover_navigation.py`. |
| `app/scaffold_page.py` | Scaffold `/scaffold` HTML only | Own Studio component and page, as late as possible. See Decided ownership. Not created yet. | `test_ui_smoke.py` `test_open_project_scaffold_page_shows_the_stub_form` asserts the heading, `action="/scaffold"`, and "The stub is not approved evidence." `test_cover_navigation.py` GETs `/scaffold` when no project is open. |
| `app/scaffold_write.py` | Scaffold POST `/scaffold` write branch | Same late Studio component. Not created yet. Agents and Repair are not this module. | `test_ui_smoke.py` POSTs `/scaffold` and does not assert the stub file. `test_e2e_annex_vii.py` calls `write_stub` directly. `test_cover_navigation.py` asserts the closed-project redirect. |
| `studio/pack/documents_model.py` | Pack sources view-model, curbpack POST, and pack-document POST | `studio/pack/`. The old server still dispatches the URLs. | `test_cover_navigation.py` `test_opening_an_existing_catalog_shows_the_pack_and_does_not_change_it`, `test_requirements_export.py` `test_pack_sources_row_submits_export_for_that_document`, `test_sys03_door.py` `test_start_empty_then_save_lists_bundled_adapters`. |
| `studio/pack/requirement_editor.py` | Requirement editor GET model, save POST, sign POST, and try-discovery POST | `studio/pack/`. The old server still dispatches the URLs. Try-discovery stays a call into `discovery/try_run.py`. | `test_requirements_ui.py` drives edit, sign, and publish. `test_requirement_field_errors.py` asserts a missing edition redirects to the editor and marks the field. |
| `studio/pack/pack_export.py` | Pack export GET model and write | `studio/pack/`. The old server still dispatches the URLs. | `test_requirements_export.py` asserts the export page, destination bytes, refusal, and overwrite. |
| `studio/pack/empty_folder.py` | Empty-folder POST | `studio/pack/`. The old server still dispatches the URL. | `test_requirements_start_empty.py` posts a blank folder and `empty-product` twice. |
| `studio/pack/extract_review.py` | Extract-review GET model and apply | `studio/pack/`. The old server still dispatches the URLs. | `test_requirements_compare.py` `test_page_leaves_unchecked_fields_and_updates_the_chosen_one` and `test_requirements_ui.py` `test_extract_of_a_repo_pack_is_accepted_into_that_pack`. |
| `studio/pack/inspect_model.py` | Source-details GET model and source POST | `studio/pack/`. The old server still dispatches the URLs. | `test_requirements_inspect.py` GETs `/requirements/inspect?adapter=cra` and a missing adapter. |
| `studio/pack/extract_start.py` | Extract POST for `/requirements/extract` | `studio/pack/`. The old server still dispatches the URL. | `test_requirements_ui.py` starts extract through this POST. |
| `studio/pack/extract_abort.py` | Extract job abort for `/requirements/jobs/{id}/abort` | `studio/pack/`. The old server still dispatches the URL. | `test_requirements_job_abort.py` posts that URL. |
| `studio/pack/pack_compare.py` | Compare GET model and transfer | `studio/pack/`. The old server still dispatches the URLs. | `test_cover_navigation.py` GETs `/requirements/compare` and asserts a heading. `test_requirements_compare.py` asserts `compare_copies` and `apply_transfer`. `test_requirements_compare_apply.py` posts the apply URL. |
| `studio/pack/pack_consolidate.py` | Consolidate GET model and merge | `studio/pack/`. The old server still dispatches the URLs. | `test_cover_navigation.py` GETs `/requirements/consolidate` and asserts a heading. `test_requirements_consolidate.py` asserts `suggest_consolidations` and `apply_consolidation`. `test_requirements_consolidate_apply.py` posts the apply URL. |
| `studio/pack/catalog_model.py` | Pack sections GET model and catalog POST for `/requirements?document=` and POST `/requirements/catalog` | `studio/pack/`. The old server still dispatches the URLs. | `test_requirements_ui.py` `test_catalog_edit_sign_publish_and_extract` and `test_cover_navigation.py` `test_running_extract_dialog_keeps_the_pack`. |
| `studio/pack/copy_model.py` | Copy GET model and working-copy select POST | `studio/pack/`. The old server still dispatches the URLs. | `test_pilot_pack_selection.py` GETs `/requirements/copy` after POST `/select-pack`. `test_requirements_ui.py` GETs the repo-pack copy, the selected copy, and `section=Art.1` / `section=Art.2`. `test_cover_navigation.py` opens `/requirements/copy` and asserts that the working-copy page does not name a catalog document. |
| `app/prepare_post.py` | Prepare POST | Shell demo fixture. Not a Pack lifecycle operation. Not `studio/` yet. | `test_prepare_post.py` posts `/prepare` and asserts a second post is refused. |
| `app/publication_model.py` | Legacy Publish GET model, seal POST, and publish POST | Pending retirement under EP-11. Not rebuilt. Not `studio/` yet. | `test_requirements_ui.py` GETs `/requirements/publish` and POSTs version `0.1.0`. `test_requirements_publish.py` asserts `publish_pack`. |
| `studio/claim/try_discovery_file.py` | Try-discovery file GET model | `studio/claim/` Discovery. The old server still dispatches the URL. | `test_try_discovery_ui.py` `test_editor_try_discovery_lists_hits_without_checks`. |
| `studio/claim/discover_model.py` | Discover packs GET model, repository POST, discover run, and job abort | `studio/claim/`. The old server still dispatches the URLs. | `test_discover_layout.py`, `test_ui_smoke.py` on `/discover`, `test_project_page.py` for the closed-project redirect. |
| `app/project_selector.py` | Project list, add, select | Shell | `test_project_page.py` (`ensure_repos_populated` writes once; select opens the cover). |
| `requirements/catalog.py` | Document/section catalog | Moved in MIG-113 to `studio/pack/impl/catalog.py`. `requirements/catalog.py` re-exports the same objects. | `test_requirements_catalog.py` |
| `requirements/workspace.py` | Working copies, selection, publish, export | Moved in MIG-115 to `studio/pack/impl/workspace.py`. `requirements/workspace.py` re-exports the same objects. | `test_requirements_publish.py`, `test_requirements_export.py`, `test_requirements_extract.py`, `test_pilot_pack_selection.py` |
| `requirements/editing.py` | Edits, requirement publish, directory seal | Moved in MIG-114 to `studio/pack/impl/editing.py`. `requirements/editing.py` re-exports the same objects. | `test_m1_requirement.py`, `test_requirements_publish.py`, `test_e2e_annex_vii.py` |
| `requirements/compare.py` | Copy diff, field transfer, extraction review | Moved in MIG-116 to `studio/pack/impl/compare.py`. `requirements/compare.py` re-exports the same objects. | `test_requirements_compare.py` |
| `requirements/consolidate.py` | Locator suggestions and explicit merge | Moved in MIG-117 to `studio/pack/impl/consolidate.py`. `requirements/consolidate.py` re-exports the same objects. | `test_requirements_consolidate.py` |
| `requirements/jobs.py` | Extract job process, abort, log cap | Moved in MIG-118 to `studio/pack/impl/jobs.py`. `requirements/jobs.py` re-exports the same objects. | `test_requirements_jobs.py` |
| `requirements/extract/` | Adapters, Formex, producers, revise loop, assembly | Moved in MIG-119 to `studio/pack/impl/extract/`. `requirements/extract/` re-exports the same objects. Adapter and XML files stay beside the old package. | `test_requirements_extract.py`, `test_requirements_produce.py`, `test_revise_loop.py`, `test_xml_adapters.py`, `test_formex_*.py`, `test_cra_vii_compare.py` |
| `requirements/ui/` | Legacy Publish HTML in `publication_page.py`. Pack-editor HTML later moved in MIG-86 to `studio/pack/pages.py`. Try-discovery HTML later moved in MIG-83 to `studio/claim/try_discovery.py`. | `studio/pack/` pages. Try-discovery HTML is `studio/claim/` Discovery. See Decided ownership. | `test_requirements_ui.py`, `test_try_discovery_ui.py`, `test_requirements_compare.py` (extract-review page) |
| `claims/bind.py` | Build, rebind, retire, sign, configured create | Moved in MIG-120 to `studio/claim/impl/bind.py`. `claims/bind.py` re-exports the same objects. | `test_m3_claims.py`, `test_claim_workflow.py`, `test_create_configured_claims.py`, `test_claims_binding_ui.py` |
| `claims/ui/http.py` | Researcher HTTP and Check-picker mapping | `studio/claim/router.py` then `impl/` for the mapping | `test_discover_claims_ui.py`, `test_claims_binding_ui.py`, `test_rev03_review.py` |
| `studio/claim/researcher.py`, `studio/claim/discover_page.py` | HTML | `studio/claim/` pages | same HTTP tests |
| `claims/ui/coverage.py` | Which paths a passed claim covers | Moved in MIG-122 to `studio/claim/impl/coverage.py`. `claims/ui/coverage.py` re-exports the same objects. Owner `studio/claim/`. | `test_review_coverage.py` |
| `discovery/` | Repos, browse, jobs, feedback, search, assess, try-run, studio config file, door paths | Moved in MIG-121 to `studio/claim/impl/`: `search.py`, `jobs.py`, `feedback.py`, `repos.py`, `assess.py`, `try_run.py`, and `present.py`. `discovery/door.py`, `discovery/studio.py`, `discovery/browse.py`, and `discovery/browse_ui.py` stay. | `test_discover_*.py`, `test_m2_discovery.py`, `test_discovery_assess.py`, `test_sys03_door.py` |
| `checks/` | Registry, subprocess checks, run results, CLI | `curbcheck/` | `test_check_dispatch.py`, `test_chk07_curbcheck.py`, `test_m4_checks.py`, `test_git_checks.py`, `test_curbcheck_package.py`, `test_curbcheck_action.py` |
| `review/compile.py` | Assemble report, validate, decision, signature, dated path | Split: `studio/compile/impl/` for `compile_report` / `validate_report` / `write_report`; `studio/review/impl/` for `record_decision` / `sign_report` and their save wrappers | `test_review_compile.py`, `test_rev03_review.py`, `test_compile_pdf.py`, `test_e2e_annex_vii.py` |
| `review/present.py` | Review read model | `studio/review/impl/` | Asserted through Review HTTP tests and `test_rev03_review.py` `test_seal_label_mapping` |
| `review/gitseal.py` | Git commit signature and claim signature reading | `studio/review/impl/` for review display; signature primitives can stay shared | `test_rev03_review.py`, `test_e2e_annex_vii.py`, `tests/cs/git_provenance.py` (not in `make test`) |
| `review/view_html.py` | Second Review renderer | No owner until something calls it. It is unused. | **None** |
| `compile/pdf.py`, `compile/cli.py` | PDF from a saved report | `studio/compile/` | `test_compile_pdf.py` |
| `scaffold/stub.py` | Write a stub file | Same late Studio component as the scaffold page. See Decided ownership. | `test_e2e_annex_vii.py` |
| `common/jsonio.py`, `common/store.py`, `common/validate.py`, `common/signing.py`, `common/keystore.py`, `common/canonical.py`, `common/paths.py`, `common/errors.py` | Shared IO, validation, signing, digests | `models/` only for the future Pydantic shapes of Packs v2. IO and signing stay callable from component `impl/`. Do not invent a service layer. | `test_jsonio.py`, `test_m1_requirement.py`, `test_requirements_publish.py`, `test_delivery.py` (paths) |
| `demo_setup.py`, `workflow.py` | Sample workspace and demo requirement reading | Keep with the demo routes they serve. Not new features. | `test_ui_smoke.py` uses `prepare_demo` |
| `scripts/build/`, `Makefile`, `.github/workflows/` | Package and CI | Stay scripts. Entrypoints change only when the process entry moves. | `test_delivery.py`, `test_installers.py`, `test_curbcheck_package.py` (unit-level; this baseline did not build native binaries) |

## Architecture deviations (verified)

These are differences between this tree and the target. They are expected before migration. They are not defects to fix in MIG-00.

1. **Fact.** Dispatch is still `app/server.py`. The demo requirement page moved in MIG-62 to `studio/pack/requirement_page.py`. The Claims editor page moved in MIG-63 to `studio/claim/claims_page.py`. The Check page moved in MIG-64 to `studio/check/check_page.py`. The Review page moved in MIG-65 to `studio/review/review_page.py`. The empty-folder POST moved in MIG-66 to `studio/pack/empty_folder.py`. The extract job abort moved in MIG-67 to `studio/pack/extract_abort.py`. The extract POST moved in MIG-68 to `studio/pack/extract_start.py`. The source-details model moved in MIG-69 to `studio/pack/inspect_model.py`. The compare model moved in MIG-70 to `studio/pack/pack_compare.py`. The consolidate model moved in MIG-71 to `studio/pack/pack_consolidate.py`. The export model moved in MIG-72 to `studio/pack/pack_export.py`. The copy model moved in MIG-73 to `studio/pack/copy_model.py`. The extract-review model moved in MIG-74 to `studio/pack/extract_review.py`. The Pack sections model moved in MIG-75 to `studio/pack/catalog_model.py`. The Pack sources model moved in MIG-76 to `studio/pack/documents_model.py`. The requirement editor moved in MIG-77 to `studio/pack/requirement_editor.py`. The demo requirement handler moved in MIG-78 to `studio/pack/requirement_demo.py`. The try-discovery file model moved in MIG-79 to `studio/claim/try_discovery_file.py`. The Claims model moved in MIG-80 to `studio/claim/claims_model.py`. The Discover model moved in MIG-81 to `studio/claim/discover_model.py`. The Check model moved in MIG-82 to `studio/check/check_model.py`. The try-discovery HTML moved in MIG-83 to `studio/claim/try_discovery.py`. The Discover page moved in MIG-84 to `studio/claim/discover_page.py`. The researcher HTML moved in MIG-85 to `studio/claim/researcher.py`. The pack-editor HTML moved in MIG-86 to `studio/pack/pages.py`. The legacy Publish page stayed in `requirements/ui/publication_page.py`. Extracted renderers (`app/cover.py`, `app/studio_page.py`, `app/scaffold_page.py`), the prepare POST (`app/prepare_post.py`), and the legacy Publish view-model (`app/publication_model.py`, including `_seal_selected` and `_publish_selected`), and the Home view-model (`app/home_model.py`, including `_select_pack`), and the Studio settings view-model (`app/studio_model.py`, including `_save_studio`), and the Review view-model (`app/review_model.py`, including `_compile_review`, `_save_review_decision`, and `_sign_review`), and the Scaffold write (`app/scaffold_write.py`) live beside `app/pages.py` until a later move. The Publish model is pending retirement under EP-11 and is not a new service. Shared chrome is still in `app/pages.py`. The target shell only starts the app and registers component routers.
2. **Fact.** Check execution is `checks/`, invoked by Studio as `run_and_write`. The target public API is `curbcheck/api.py`, with `studio/check/` as a thin adapter.
3. **Fact.** `review/compile.py` both assembles the report and records the human decision and signature. The target gives assembly and PDF to `studio/compile/` and the decision/signature to `studio/review/`.
4. **Fact.** `compile/pdf.py` is headless CLI only. Review's HTTP compile writes JSON, not PDF.
5. **Fact.** `claims/ui/http.py` encodes Check-picker rules (`exist`, `contents`, `fresh`, `owned`, `dep_ban`, and the legacy choice names) and writes Claims. That is domain behavior in the HTTP module.
6. **Fact.** `review/view_html.py` duplicates Review card markup and is unreferenced. Live markup is `app/pages.py`.
7. **Fact.** There is no authentication or authorization component. The only gate is "an open project", and it does not cover every POST.
8. **Fact.** Persistent validation is hand-written (`common/validate.py` and the extract/review validators). Packs v2 is not implemented as Pydantic, and JSON Schema is not generated from Pydantic.
9. **Fact.** Legacy Publish, demo `/requirement`, `/publish`, `/seal-pack`, `/prepare`, `/claims`, and `/scaffold` are still routed. Cover tests assert that `/claims` and `/scaffold` are not linked from Home. The handlers still exist.
10. **Fact.** `discovery/door.py` and `discovery/studio.py` hold workspace selection and Studio settings, inside a package whose other modules are Claim discovery.

## Missing test coverage

"Missing" means no assertion for that behavior was found. It does not mean the behavior is wrong.

**HTTP paths with no assertion:**

- GET `/vendor/jsondiffpatch.css`
- GET `/icons/curbpack-icon.svg`
- POST `/discover/claims/create` (`create_configured_claims` is tested directly)
- The literal "Unknown page." response

GET `/requirements/inspect` later moved in MIG-48. POST `/prepare` later moved in MIG-49. POST `/requirements/source` later moved in MIG-50. POST `/requirements/start-empty` later moved in MIG-51. The four paths still listed above are coverage gaps. They are not remaining handler extracts. GET `/vendor/jsondiffpatch.css` and GET `/icons/curbpack-icon.svg` are static files on the dispatcher. The literal unknown page is the final `_get` branch. POST `/discover/claims/create` is already outside `app/server.py`.

Step 1 remainder, reconciled against this register and `Handler._post` / `Handler._get`: seven POST branches had no handler test and three branches already had one. All ten later moved. Compare apply moved in MIG-55, consolidate apply in MIG-56, the extract job abort in MIG-57, the discover job abort in MIG-58, the demo save in MIG-59, the demo publish in MIG-60, and the demo pack seal in MIG-61. The discover run redirect moved in MIG-52, the demo requirement load in MIG-53, and the review page assembly in MIG-54.

**Pages with only a smoke assertion:** GET `/requirements/compare` and GET `/requirements/consolidate` (heading and no traceback, or redirect to the project list).

**Suites not in the baseline run:** `tests/cs/*` (path boundary, review signature, check-result integrity, git provenance, workspace selector). Native `make package*` was not run. `test_curbcheck_package.py` and `test_installers.py` did run as part of the 416; they mock or stop before a real host install. They are not a substitute for a packaged binary smoke test.

**Not claimed:** line coverage, branch coverage, or that every assertion in a long test (for example `test_rev03_review.py`) was re-executed against a reading of all 1,400 lines. The runner executed them. The matrix cites the assertions that identify each route.

## Proposed order to extract Python pages

**Items 1–7 are extracted.** Stage 1 page extraction for this list is complete. Each step moved one rendering function out of `app/pages.py`, left the URL and the handler in `app/server.py`, and kept `page`, `_flash`, `_reading`, `_current_project_label`, `progress_dialog`, and `repo_config_panel` importable from `app.pages`. `scaffold_page` also imports `page` and `_flash`. Do not combine the later handler slices. Do not start the next one after a failure.

Pages already in `requirements/ui/` and `claims/ui/` are not in this list. Splitting them again would not remove them from `app/pages.py`. Their server view-models follow this list, still one handler at a time.

1. `cover` — **extracted** in MIG-01 to `app/cover.py`. GET `/` and the redirect to `/project` when no project is open stay in `app/server.py`.
2. `requirement_page` — **extracted** in MIG-02 to `app/requirement_page.py`. Later moved in MIG-62 to `studio/pack/requirement_page.py`. GET `/requirement` load later moved in MIG-53 to `app/requirement_demo.py` `_demo_requirement`. Later moved in MIG-78 to `studio/pack/requirement_demo.py`. `_require_demo_requirement` later moved in MIG-60. `test_ui_smoke.py` asserts the requirement text.
3. `studio_page` — **extracted** in MIG-03 to `app/studio_page.py`. `_review_path_chrome` moved with it. GET `/studio` later moved its model in MIG-20. POST `/studio` later moved in MIG-34. `_studio_message` stays in `app/server.py`. Gate: `test_sys03_door.py` `test_studio_page_creates_and_edits_curbpack_studio_json`.
4. `check_page` — **extracted** in MIG-04 to `app/check_page.py`. Later moved in MIG-64 to `studio/check/check_page.py`. `_curbpack_editor` moved with it. `repo_config_panel` stayed in `app/pages.py`. GET `/check` later moved its model in MIG-21 and its reader in MIG-22. POST `/check` later moved in MIG-30. `_check_message` stays in `app/server.py`. Gate: `test_check_editor.py` and `test_sys03_door.py` check tests.
5. `claims_page` — **extracted** in MIG-05 to `app/claims_page.py`. Later moved in MIG-63 to `studio/claim/claims_page.py`. `_claim_context`, `_claim_seal_html`, and `_passages_html` moved with it. `repo_config_panel` stayed in `app/pages.py`. The saved/cleared/signed/retired message stays in `app/server.py`. `_claims_model` later moved in MIG-24. The claim POST functions later moved in MIG-25 through MIG-28. The URLs stay in `Handler`. Gate: `test_claims_binding_ui.py`.
6. `review_page` — **extracted** in MIG-06 to `app/review_page.py`. Later moved in MIG-65 to `studio/review/review_page.py`, with the private helpers that were only used by it. `page`, `_flash`, `_reading`, and `repo_config_panel` stayed in `app/pages.py`. GET `/review` assembly later moved in MIG-54. `_review_view` later moved in MIG-23. `_door_chrome` stays in `app/server.py`. `tests/test_review_compile.py` imports `review_page` from `studio.review.review_page`. Gate: `test_rev03_review.py` and `test_review_compile.py` `test_page_shows_an_older_run_and_requirements_that_were_not_checked`.
7. `scaffold_page` — **extracted** in MIG-07 to `app/scaffold_page.py`. No private helper moved with it. GET `/scaffold` calls `scaffold_page()` with no arguments. POST still calls `write_stub` and redirects to `/scaffold?wrote=1`; that query is not read. `scaffold/stub.py` is unmoved. POST later moved in MIG-29. The owner is now its own Studio component, created as late as possible. See Decided ownership. Gate: `test_ui_smoke.py` `test_open_project_scaffold_page_shows_the_stub_form` asserts the heading, form action, and "The stub is not approved evidence." The POST still does not assert the stub file.

`project_page` is already outside `app/pages.py`. Do not mix it into this extraction. A later single change can thin `handle_project_post` without moving the other doors.

After those seven, the next single slices are handler/view-model extractions, still not a batch.

8. Pack sources GET — **extracted** in MIG-08 to `app/documents_model.py` `_documents_model`. Later moved in MIG-76 to `studio/pack/documents_model.py`. `_edit_adapter_choices` moved with it because nothing else called it. The URL stays in `Handler._get`. `?document=` later moved in MIG-14. POST `/requirements/curbpack` later moved in MIG-36. POST `/requirements/documents` later moved in MIG-37. The other POST routes stay there. `_sync_open_repo`, `_registered_repo_path`, `_adapter_for_url`, `_catalog_job`, and `_catalog_message` stay in `app/server.py` because other handlers use them. The model imports those five when it runs. `documents_page` later moved in MIG-86 to `studio/pack/pages.py`. The model now lives under `studio/pack/`.
9. Requirement editor GET/POST — **extracted** in MIG-09 to `app/requirement_editor.py`. Later moved in MIG-77 to `studio/pack/requirement_editor.py`. `_editor_model`, `_editor_message`, `_save_requirement_form`, and `_edits_from_form` moved. The URL stays in `app/server.py`. The `saved=1` redirect later moved in MIG-47. Sign later moved in MIG-45. Try-discovery later moved in MIG-46. `_open_requirement` stays for try-discovery and sign. `_pack_query` stays for those redirects, `_repo_pack_copy_model`, and `_requirement_editor_for_error`. `_lines` stays for the demo `edits_for_requirement`. The editor imports those three when it runs. `editor_page` later moved in MIG-86 to `studio/pack/pages.py`. The editor now lives under `studio/pack/`.
10. Export GET/POST — **extracted** in MIG-10 to `app/pack_export.py`. Later moved in MIG-72 to `studio/pack/pack_export.py`. `_export_model`, `_export_document`, and `_export_selected` moved. The URL stays in `app/server.py`. `_formex_sources` stays there because the discover sources and the catalog model use it. The export imports it when it runs. `export_page` later moved in MIG-86 to `studio/pack/pages.py`. The model now lives under `studio/pack/`.
11. Extract-review GET/POST — **extracted** in MIG-11 to `app/extract_review.py`. Later moved in MIG-74 to `studio/pack/extract_review.py`. `_extract_review_model` and `_apply_extraction_review` moved. The extract-review URL stays in `app/server.py`. POST `/requirements/extract` later moved in MIG-40. `_active_adapter` and `_locate_repo_pack` stay there because other handlers use them. The review imports those two when it runs. `extract_review_page` later moved in MIG-86 to `studio/pack/pages.py`. The model now lives under `studio/pack/`.
12. Compare GET/POST — **extracted** in MIG-12 to `app/pack_compare.py`. Later moved in MIG-70 to `studio/pack/pack_compare.py`. `_compare_model`, `_compare_options`, `_compare_ref_kind`, `_resolve_compare_ref`, and `_apply_compare_form` moved. The URL stays in `app/server.py`. The redirect later moved in MIG-55. `_active_adapter` stays there because other handlers use it. The compare model imports it when it runs. `compare_copies` and `apply_transfer` stay in `requirements/compare.py`. `compare_page` later moved in MIG-86 to `studio/pack/pages.py`. The model now lives under `studio/pack/`. `test_requirements_compare_apply.py` posts that URL.
13. Consolidate GET/POST — **extracted** in MIG-13 to `app/pack_consolidate.py`. Later moved in MIG-71 to `studio/pack/pack_consolidate.py`. `_consolidate_model` and `_apply_consolidation_form` moved. The URL stays in `app/server.py`. The `merged=1` redirect later moved in MIG-56. `_active_adapter` stays there because other handlers use it. The consolidate model imports it when it runs. `suggest_consolidations` and `apply_consolidation` stay in `requirements/consolidate.py`. `consolidate_page` later moved in MIG-86 to `studio/pack/pages.py`. The model now lives under `studio/pack/`. `test_requirements_consolidate_apply.py` posts that URL.
14. Pack sections GET — **extracted** in MIG-14 to `app/catalog_model.py`. Later moved in MIG-75 to `studio/pack/catalog_model.py`. `_catalog_model` moved, with `_repo_pack_sections_model`, `_requirement_section`, `_sections_with_requirements`, `_sections_named_by_locators`, and `_pack_has_requirements`, because nothing else called them. The URL stays in `Handler._get`. `_catalog_job` stays in `app/server.py` because `studio/pack/documents_model.py` imports it. `_sync_open_repo`, `_locate_repo_pack`, `_adapter_for_url`, `_load_adapter`, `_adapter_section_ids`, `_listed_repos`, `_registered_sources`, `_formex_sources`, `_shown_pack_dir`, `_catalog_message`, `_door_path_fields`, `_requirement_locators`, and `_locator_section` stay there because other handlers use them. The sections model imports the ones it calls when it runs. `catalog_page` later moved in MIG-86 to `studio/pack/pages.py`. The model now lives under `studio/pack/`. POST `/requirements/catalog` later moved in MIG-38. GET `/requirements/inspect` later moved in MIG-48.
15. Copy GET — **extracted** in MIG-15 to `app/copy_model.py`. Later moved in MIG-73 to `studio/pack/copy_model.py`. `_copy_model`, `_repo_pack_copy_model`, `_copy_document`, `_document_for_adapter`, and `_requirement_in_section` moved. The URL stays in `Handler._get`. POST `/requirements/select` later moved in MIG-39. `_sync_adapter_for_pack`, `_active_adapter`, `_shown_pack_dir`, `_requirement_rows`, `_coverage_detail`, `_locate_repo_pack`, `_adapter_for_url`, `_adapter_section_ids`, `_requirement_locators`, `_locator_section`, and `_pack_query` stay in `app/server.py` because other handlers use them. The copy model imports the ones it calls when it runs. `copy_page` later moved in MIG-86 to `studio/pack/pages.py`. The model now lives under `studio/pack/`.
16. Legacy Publish GET — **extracted** in MIG-16 to `app/publication_model.py` `_publication_model`. The URL stays in `Handler._get`. POST `/requirements/seal` later moved in MIG-41. POST `_publish_selected` later moved in MIG-42 and still calls `publish_pack`. `_active_adapter` stays there because other handlers use it. `_requirement_rows` and `_coverage_detail` stay there because `studio/pack/copy_model.py` also calls them. The model imports those three when it runs. `publication_page` later moved in MIG-86 to `requirements/ui/publication_page.py`. It is still not in `studio/`. Legacy functionality pending retirement under EP-11. Not rebuilt. Not moved into `studio/`. GET `/requirements/inspect` later moved in MIG-48.
17. Try-discovery file GET — **extracted** in MIG-17 to `app/try_discovery_file.py` `_try_discovery_file_model`. Later moved in MIG-79 to `studio/claim/try_discovery_file.py`. The URL stays in `Handler._get`. POST `/requirements/requirement/{id}/try-discovery` later moved in MIG-46. The job poll stays in `app/server.py`. `file_page` later moved in MIG-83 to `studio/claim/try_discovery.py`. Not folded into `studio/pack/`. The model now lives under `studio/claim/`.
18. Discover packs GET — **extracted** in MIG-18 to `app/discover_model.py` `_discover_model`. Later moved in MIG-81 to `studio/claim/discover_model.py`. `_discover_pack_rows` moved with it because nothing else called it. The URL stays in `Handler._get`. `_listed_repos`, `_sync_open_repo`, and `_door_path_fields` stay in `app/server.py` because other handlers use them. The model imports those three when it runs. `_discover_sections`, `_curbpack_pack_ids`, `_copy_choices`, and `_copy_claim_counts` stay in `app/server.py` because this model does not call them. `discover_page` later moved in MIG-84 to `studio/claim/discover_page.py`. POST `/discover/repos` later moved in MIG-43. POST `/discover/run` later moved in MIG-44. The model now lives under `studio/claim/`. GET `/requirements/inspect` later moved in MIG-48.
19. Home GET — **extracted** in MIG-19 to `app/home_model.py` `_home_model`. The URL stays in `Handler._get`. `_home_message` stays in `app/server.py`. `_apply_pack_selection` later moved in MIG-35. `_sync_adapter_for_pack` stays there because `_select_pack` and `studio/pack/copy_model.py` use it. The model imports it when it runs. `ensure_default_selection` stays imported by `app/server.py` because `_selected_pack_requirements` calls it. `cover` stays in `app/cover.py` and ignores the model argument. Not moved into `studio/`. GET `/requirements/inspect` later moved in MIG-48.
20. Studio settings GET — **extracted** in MIG-20 to `app/studio_model.py` `_studio_model`. The URL stays in `Handler._get`. `_studio_message` stays in `app/server.py`. POST `/studio` later moved in MIG-34. `save_studio_config` and `studio_from_form` later left `app/server.py` in MIG-34. `_door_chrome` and `_registered_repo_path` stay there because other handlers use them. The model imports those two when it runs. `studio_page` stays in `app/studio_page.py`. Not moved into `studio/`. GET `/requirements/inspect` later moved in MIG-48.
21. Check GET model — **extracted** in MIG-21 to `app/check_model.py` `_check_editor_model`. Later moved in MIG-82 to `studio/check/check_model.py`. `_confined_run_result_path` moved with it because nothing else called it. The URL stays in `Handler._get`. `_check_message` stays in `app/server.py`. `_check_report` later moved in MIG-22. POST `/check` later moved in MIG-30. `_listed_repos`, `_sync_open_repo`, `_door_path_fields`, and `_registered_repo_path` stay there because other handlers use them. The model imports those four when it runs. `check_page` later moved in MIG-64 to `studio/check/check_page.py`. GET `/requirements/inspect` later moved in MIG-48.
22. Check run reader — **extracted** in MIG-22 to `app/check_model.py` `_check_report`. Later moved in MIG-82 to `studio/check/check_model.py`. The URL stays in `Handler._get`. It reads one run-result and does not write. `load_run_result` later left `app/server.py` in MIG-31. `process_exit_code` is no longer imported by `app/server.py`. `_check_message` stays in `app/server.py`. POST `/check` later moved in MIG-30. `check_page` later moved in MIG-64 to `studio/check/check_page.py`. GET `/requirements/inspect` later moved in MIG-48.
23. Review GET — **extracted** in MIG-23 to `app/review_model.py` `_review_view`. `_review_file_view`, `_dated_entries`, `_same_as_latest_run`, `_expanded_query`, `_raw_presentation`, `_report_presentation`, and `_unchecked_for_repo` moved with it because nothing else called them. The URL stays in `Handler._get`. `_requested_dated` and `_report_sources_for_repo` stay in `app/server.py` because the GET model and `_compile_review` use them. `_sync_open_repo` and `_registered_repo_path` stay there because other handlers use them. The model imports those four when it runs. `_door_chrome` stays in `app/server.py`. POST `/review/compile` later moved in MIG-31. POST `/review` later moved in MIG-32. POST `/review/sign` later moved in MIG-33. `review_page` later moved in MIG-65 to `studio/review/review_page.py`. The page assembly later moved in MIG-54. The GET model is still `app/review_model.py`. GET `/requirements/inspect` later moved in MIG-48.
24. Claims GET — **extracted** in MIG-24 to `app/claims_model.py` `_claims_model`. Later moved in MIG-80 to `studio/claim/claims_model.py`. The URL stays in `Handler._get`. The saved/cleared/signed/retired message stays in `app/server.py`. `_claims_lookup`, `_claims_repo`, `_claims_directory`, `_query_value`, and `_door_chrome` stay there because the claim POST routes use them. The model imports `_claims_lookup`, `_claims_repo`, `_door_chrome`, and `_query_value` when it runs. `exist_args_for_path`, `law_passages`, `read_claim_seal`, and `claim_file_relative` are no longer imported by `app/server.py`. POST `/claims` later moved in MIG-25. POST `/claims/{id}` later moved in MIG-26. POST `/claims/{id}/sign` later moved in MIG-27. POST `/claims/{id}/retire` later moved in MIG-28. `claims_page` later moved in MIG-63 to `studio/claim/claims_page.py`. GET `/requirements/inspect` later moved in MIG-48.
25. Claims create POST — **extracted** in MIG-25 to `app/claims_model.py` `_create_claim`. Later moved in MIG-80 to `studio/claim/claims_model.py`. The URL stays in `Handler._post`. The handler redirects to the returned URL. `_claims_lookup`, `_claims_directory`, and `_claims_redirect` stay in `app/server.py` because the other claim routes use them. The function imports those three when it runs. `build_claim` and `require_requirement_id` are no longer imported by `app/server.py`. `write_claim` later left `app/server.py` in MIG-27. POST `/claims/{id}` later moved in MIG-26. POST `/claims/{id}/sign` later moved in MIG-27. POST `/claims/{id}/retire` later moved in MIG-28. `claims_page` later moved in MIG-63 to `studio/claim/claims_page.py`. GET `/requirements/inspect` later moved in MIG-48.
26. Claims edit POST — **extracted** in MIG-26 to `app/claims_model.py` `_update_claim`. Later moved in MIG-80 to `studio/claim/claims_model.py`. The URL stays in `Handler._post`. The handler parses the claim id and redirects to the returned URL. `_claims_directory` and `_claims_redirect` stay in `app/server.py` because the sign and retire routes use them. The function imports those two when it runs. `rebind_from_fields` and `version_digest` are no longer imported by `app/server.py`. `read_claim` and `write_claim` later left `app/server.py` in MIG-27. POST `/claims/{id}/sign` later moved in MIG-27. POST `/claims/{id}/retire` later moved in MIG-28. `claims_page` later moved in MIG-63 to `studio/claim/claims_page.py`. GET `/requirements/inspect` later moved in MIG-48.
27. Claims sign POST — **extracted** in MIG-27 to `app/claims_model.py` `_sign_claim`. Later moved in MIG-80 to `studio/claim/claims_model.py`. The URL stays in `Handler._post`. The handler parses the claim id and redirects to the returned URL. `_claims_directory`, `_claims_redirect`, and `_now` stay in `app/server.py` because other routes use them. The function imports those three when it runs. `read_claim`, `sign_claim`, and `write_claim` are no longer imported by `app/server.py`. `load_or_create_key` later left `app/server.py`. `_sign_claim` imports it in `studio/claim/claims_model.py`. `read_claims` stays imported because `_copy_claim_counts` in `app/server.py` still calls it. Nothing calls `_discover_sections`. POST `/claims/{id}/retire` later moved in MIG-28. `claims_page` later moved in MIG-63 to `studio/claim/claims_page.py`. GET `/requirements/inspect` later moved in MIG-48.
28. Claims retire POST — **extracted** in MIG-28 to `app/claims_model.py` `_retire_claim`. Later moved in MIG-80 to `studio/claim/claims_model.py`. The URL stays in `Handler._post`. The handler parses the claim id and redirects to the returned URL. `_claims_directory` and `_claims_redirect` stay in `app/server.py` because other claim routes use them. The function imports those two when it runs. `retire_claim` is no longer imported by `app/server.py`. `read_claims` stays imported because `_copy_claim_counts` still calls it. Nothing calls `_discover_sections`. `claims_page` later moved in MIG-63 to `studio/claim/claims_page.py`. GET `/requirements/inspect` later moved in MIG-48.
29. Scaffold POST — **extracted** in MIG-29 to `app/scaffold_write.py` `_write_scaffold`. The URL stays in `Handler._post`. The handler redirects to the returned URL, `/scaffold?wrote=1`. `write_stub` stays in `scaffold/stub.py` and is no longer imported by `app/server.py`. The stub is written under `Workspace.repo` (`root / "product"`). The function does not look up the open repo. `prepare_demo` registers `sample-product` at that same directory. GET `/scaffold` and `scaffold_page` stay. This extract does not make `app/server.py` a thin dispatcher. The later Scaffold component, agents, and Repair are not started. Not moved into `studio/`. GET `/requirements/inspect` later moved in MIG-48.
30. Check POST — **extracted** in MIG-30 to `app/check_model.py` `_run_check`. Later moved in MIG-82 to `studio/check/check_model.py`. The URL stays in `Handler._post`. The handler redirects to the returned URL. A registered `repo` or `repo_id` writes `open-repo.json` in `do_POST` and again in the function. `action=check` reads the registered repo, not `Workspace.repo`, creates the results directory through `new_run_result_path`, and writes the run-result through `run_and_write`. `new_run_result_path` and `run_and_write` are no longer imported by `app/server.py`. `results_dir` later left `app/server.py` in MIG-31. `_check_message` stays in `app/server.py`. `_check_editor_model` and `_check_report` moved with this module. The old server is still the dispatcher. The function now lives under `studio/check/`. GET `/requirements/inspect` later moved in MIG-48.
31. Review compile POST — **extracted** in MIG-31 to `app/review_model.py` `_compile_review`. `_new_dated_json` and `_new_review_report_path` moved with it because nothing else called them. The URL stays in `Handler._post`. The handler redirects to the returned URL. `_requested_dated` and `_report_sources_for_repo` stay in `app/server.py` because the GET model also uses them. The function calls `_sync_open_repo`, so a registered id is written again after `do_POST`. `compile_report`, `write_report`, `load_run_result`, and `results_dir` are no longer imported by `app/server.py`. `reports_dir` later left `app/server.py` in MIG-33. The unused `import time` left with `_new_dated_json`. POST `/review` later moved in MIG-32. POST `/review/sign` later moved in MIG-33. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. GET `/requirements/inspect` later moved in MIG-48.
32. Review decision POST — **extracted** in MIG-32 to `app/review_model.py` `_save_review_decision`. The URL stays in `Handler._post`. The handler redirects to the returned URL. `_confined_review_report_path` later moved in MIG-33 to `app/review_model.py`. `save_report_decision` is no longer imported by `app/server.py`. `save_report_signature` and `reports_dir` later left `app/server.py` in MIG-33. A non-empty decision overwrites that report and drops `signed`. POST `/review/sign` later moved in MIG-33. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. GET `/requirements/inspect` later moved in MIG-48.
33. Review sign POST — **extracted** in MIG-33 to `app/review_model.py` `_sign_review`. `_confined_review_report_path` moved with it because `_save_review_decision` was the only other caller, and that caller is in the same module. The URL stays in `Handler._post`. The handler redirects to the returned URL. `save_report_signature` and `reports_dir` are no longer imported by `app/server.py`. `load_or_create_key` later left `app/server.py`. `_sign_review` imports it in `app/review_model.py`. `_now` stays in `app/server.py`. The function calls `load_or_create_key` before `save_report_signature`. A new name can write `keys.json` before the report is sealed. POST `/studio` later moved in MIG-34. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. GET `/requirements/inspect` later moved in MIG-48.
34. Studio settings POST — **extracted** in MIG-34 to `app/studio_model.py` `_save_studio`. The URL stays in `Handler._post`. The handler redirects to the returned URL. `action=save` writes `curbpack-studio.json` in the registered repo through `save_studio_config`. Any other action redirects without that write. `save_studio_config` and `studio_from_form` are no longer imported by `app/server.py`. `_studio_message` and GET `/studio` stay. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. GET `/requirements/inspect` later moved in MIG-48.
35. Pack selection POST — **extracted** in MIG-35 to `app/home_model.py` `_select_pack`. The URL stays in `Handler._post`. The handler redirects to the returned URL. `_sync_adapter_for_pack` stays in `app/server.py` because the Home GET model and `studio/pack/copy_model.py` use it. `mark_published_selected` is no longer imported by `app/server.py`. `mark_selected` later left `app/server.py` in MIG-39. Working and published selection write `selection.json` and do not write the copy, the release, or `curbpack.json`. POST `/prepare` later moved in MIG-49. POST `/requirements/source` later moved in MIG-50. POST `/requirements/start-empty` later moved in MIG-51. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. GET `/requirements/inspect` later moved in MIG-48.
36. Curbpack save POST — **extracted** in MIG-36 to `app/documents_model.py` `_save_curbpack`. Later moved in MIG-76 to `studio/pack/documents_model.py`. `_save_curbpack_form` moved with it because nothing else called it. The URL stays in `Handler._post`. The handler redirects to the returned URL. `action=save` writes `curbpack.json` in the registered repo. Any other action opens the repo and does not write that file. `created_curbpack` is no longer imported by `app/server.py`. `set_open_repo` stays imported because other handlers use it. POST `/prepare` later moved in MIG-49. POST `/requirements/source` later moved in MIG-50. POST `/requirements/start-empty` later moved in MIG-51. This extract does not make `app/server.py` a thin dispatcher. The function now lives under `studio/pack/`. GET `/requirements/inspect` later moved in MIG-48.
37. Pack document POST — **extracted** in MIG-37 to `app/documents_model.py` `_save_pack_document`. Later moved in MIG-76 to `studio/pack/documents_model.py`. `_add_pack_to_repo` and `_update_pack_info` moved with it because nothing else called them. `_write_curbpack` stays in `app/server.py` because `tests/test_sys03_door.py` imports it. The URL stays in `Handler._post`. The handler redirects to the returned URL. `action=update` writes the existing `pack.json`. Any other action writes a new `pack.json` and then `curbpack.json`. `make_document_id` is no longer imported by `app/server.py`. POST `/prepare` later moved in MIG-49. POST `/requirements/source` later moved in MIG-50. POST `/requirements/start-empty` later moved in MIG-51. This extract does not make `app/server.py` a thin dispatcher. The function now lives under `studio/pack/`. GET `/requirements/inspect` later moved in MIG-48.
38. Catalog section POST — **extracted** in MIG-38 to `app/catalog_model.py` `_add_catalog_section`. Later moved in MIG-75 to `studio/pack/catalog_model.py`. `_add_pack_section` moved with it because nothing else called it. The URL stays in `Handler._post`. The handler redirects to the returned URL. Add Section writes Pack `sections` on `pack.json`. The function does not write a Requirement. `find_document`, `add_section`, `save_catalog`, and `make_id` are no longer imported by `app/server.py`. `_registered_sources` returns an empty list. `_write_curbpack` stays in `app/server.py` as a compatibility entry because `tests/test_sys03_door.py` imports it and `studio/pack/documents_model.py` calls it. It is not permanent domain logic in the server. POST `/prepare` later moved in MIG-49. POST `/requirements/source` later moved in MIG-50. POST `/requirements/start-empty` later moved in MIG-51. GET `/requirements/inspect` later moved in MIG-48. This extract does not make `app/server.py` a thin dispatcher. The function now lives under `studio/pack/`.
39. Working-copy select POST — **extracted** in MIG-39 to `app/copy_model.py` `_select_working_copy`. Later moved in MIG-73 to `studio/pack/copy_model.py`. The URL stays in `Handler._post`. The handler redirects to the returned URL. `mark_source_adapter` writes `source_adapter.json` before `mark_selected` writes `selection.json`. The copy itself is not written. `mark_selected` is no longer imported by `app/server.py`. `_load_adapter`, `mark_source_adapter`, and `selected_source_adapter` stay because other handlers use them. POST `/prepare` later moved in MIG-49. POST `/requirements/source` later moved in MIG-50. POST `/requirements/start-empty` later moved in MIG-51. GET `/requirements/inspect` later moved in MIG-48. This extract does not make `app/server.py` a thin dispatcher. The function now lives under `studio/pack/`.
40. Extract POST — **extracted** in MIG-40 to `app/extract_start.py` `_start_extract`. Later moved in MIG-68 to `studio/pack/extract_start.py`. `_pack_for_adapter` moved with it because nothing else called it. The URL stays in `Handler._post`. The handler redirects to the returned URL. `mark_source_adapter` writes `source_adapter.json` before the section check. `start_extract_job` writes the job file and starts a daemon thread. `draft_pack` and `start_extract_job` are no longer imported by `app/server.py`. This extract does not make `app/server.py` a thin dispatcher. The function now lives under `studio/pack/`.
41. Seal POST — **extracted** in MIG-41 to `app/publication_model.py` `_seal_selected`. The URL stays in `Handler._post`. The handler redirects to the returned URL. The function writes the selected copy's `pack.json` through `seal_pack_directory` and can write `keys.json` for a new name. It does not rebuild Publish. POST `/requirements/publish` stays in `app/server.py`. The `app/server.py` import of `seal_pack_directory` later left in MIG-61. The function stayed in `requirements/editing.py`. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`.
42. Legacy Publish POST — **extracted** in MIG-42 to `app/publication_model.py` `_publish_selected`. The URL stays in `Handler._post`. The handler redirects to the returned URL. The function can write `published/<pack-id>/<version>` through `publish_pack`. It does not rewrite the working copy and does not rebuild Publish. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`.
43. Discover repository POST — **extracted** in MIG-43 to `app/discover_model.py` `_add_discover_repo`. Later moved in MIG-81 to `studio/claim/discover_model.py`. The URL stays in `Handler._post`. The handler redirects to the returned URL. The function writes `product_repos.json` and, when the new id is non-empty, `open-repo.json`. POST `/discover/run` later moved in MIG-44. The old server is still the dispatcher. The function now lives under `studio/claim/`.
44. Discover run POST — **extracted** in MIG-44 to `app/discover_model.py` `_start_discover` and `_start_pack_discover`. Later moved in MIG-81 to `studio/claim/discover_model.py`. The URL stays in `Handler._post`. The handler redirects to `/discover?job=` plus the returned job id. The redirect later moved in MIG-52. The function writes a running job file, rewrites `product_repos.json` with `last_status` `running`, and then starts a daemon thread. The old server is still the dispatcher. The function now lives under `studio/claim/`.
45. Requirement sign POST — **extracted** in MIG-45 to `app/requirement_editor.py` `_sign_requirement`. Later moved in MIG-77 to `studio/pack/requirement_editor.py`. The path parse stays in `Handler._post`. The handler redirects to the returned URL. The function can write `keys.json` for a new name and writes the requirement file through `save_working_requirement`. Try-discovery later moved in MIG-46. This extract does not make `app/server.py` a thin dispatcher. The function now lives under `studio/pack/`.
46. Try-discovery POST — **extracted** in MIG-46 to `app/requirement_editor.py` `_run_try_discovery`. Later moved in MIG-77 to `studio/pack/requirement_editor.py`. `_pack_id_for_requirement` moved with it. The path parse stays in `Handler._post`. The handler redirects to the returned URL. The function writes a running job file and starts a daemon thread. The job poll stays in `app/server.py`. This extract does not make `app/server.py` a thin dispatcher. The function now lives under `studio/pack/`.
47. Requirement save redirect — **moved** in MIG-47 into `app/requirement_editor.py` `_save_requirement_form`. Later moved in MIG-77 to `studio/pack/requirement_editor.py`. The path parse stays in `Handler._post`. The handler redirects to the returned URL. The function still writes the requirement file through `save_working_requirement`. This extract does not make `app/server.py` a thin dispatcher. The function now lives under `studio/pack/`.
48. Source-details GET — **extracted** in MIG-48 to `app/inspect_model.py` `_inspect_model`. Later moved in MIG-69 to `studio/pack/inspect_model.py`. `_adapter_from_query` moved with it. The URL stays in `Handler._get`. `source_page` later moved in MIG-86 to `studio/pack/pages.py`. `test_requirements_inspect.py` is the handler test. This extract does not make `app/server.py` a thin dispatcher. The function now lives under `studio/pack/`.
49. Prepare POST — **extracted** in MIG-49 to `app/prepare_post.py` `_prepare_workspace`. The URL stays in `Handler._post`. The handler redirects to the returned URL. `prepare_demo` stays in `demo_setup.py`. `test_prepare_post.py` is the handler test. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`.
50. Source POST — **extracted** in MIG-50 to `app/inspect_model.py` `_select_source`. Later moved in MIG-69 to `studio/pack/inspect_model.py`. The URL stays in `Handler._post`. The handler redirects to the returned URL. An empty id does not write `source_adapter.json`. An unknown id writes it and then raises. `test_requirements_source.py` is the handler test. This extract does not make `app/server.py` a thin dispatcher. The function now lives under `studio/pack/`.
51. Empty-folder POST — **extracted** in MIG-51 to `app/empty_folder.py` `_start_empty_folder`. Later moved in MIG-66 to `studio/pack/empty_folder.py`. The URL stays in `Handler._post`. The handler redirects to the returned URL. A blank folder does not create a directory. A new folder is registered and opened. `test_requirements_start_empty.py` is the handler test. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`.
52. Discover run redirect — **moved** in MIG-52 into `app/discover_model.py` `_start_discover`. Later moved in MIG-81 to `studio/claim/discover_model.py`. Both the pack path and the source path return `/discover?job=` plus the job id. `_start_pack_discover` still returns the job id. The URL stays in `Handler._post`. The handler redirects to the returned URL. The old server is still the dispatcher. The function now lives under `studio/claim/`.
53. Demo requirement load — **moved** in MIG-53 to `app/requirement_demo.py` `_demo_requirement`. Later moved in MIG-78 to `studio/pack/requirement_demo.py`. The URL stays in `Handler._get`. The renderer later moved in MIG-62 to `studio/pack/requirement_page.py`. `_require_demo_requirement` later moved in MIG-60. The old server is still the dispatcher. The function now lives under `studio/pack/`.
54. Review page assembly — **moved** in MIG-54 to `app/review_model.py` `_review_get`. The URL stays in `Handler._get`. `_review_message` moved with it because nothing else called it. `_door_chrome`, `_listed_repos`, and `_sync_open_repo` stay in `app/server.py` because other handlers use them. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`.
55. Compare apply redirect — **moved** in MIG-55 into `app/pack_compare.py` `_apply_compare_form`. Later moved in MIG-70 to `studio/pack/pack_compare.py`. The function returns `/requirements/compare?left=` plus the raw source and `&right=` plus the raw destination. Neither value is quoted. The URL stays in `Handler._post`. This extract does not make `app/server.py` a thin dispatcher. The function now lives under `studio/pack/`.
56. Consolidate apply redirect — **moved** in MIG-56 into `app/pack_consolidate.py` `_apply_consolidation_form`. Later moved in MIG-71 to `studio/pack/pack_consolidate.py`. The function returns `/requirements/consolidate?merged=1`. The URL stays in `Handler._post`. This extract does not make `app/server.py` a thin dispatcher. The function now lives under `studio/pack/`.
57. Extract job abort — **moved** in MIG-57 to `app/extract_abort.py` `_abort_extract`. Later moved in MIG-67 to `studio/pack/extract_abort.py`. The job id stays parsed in `Handler._post`. The function strips the document and returns `/requirements?document=` plus that value and `&job=` plus the job id, or `/requirements?job=` when the stripped document is empty. Neither value is quoted. This extract does not make `app/server.py` a thin dispatcher. The function now lives under `studio/pack/`.
58. Discover job abort — **moved** in MIG-58 to `app/discover_model.py` `_abort_discover`. Later moved in MIG-81 to `studio/claim/discover_model.py`. The job id stays parsed in `Handler._post`. The function returns `/discover?job=` plus the job id. The job id is not quoted. This path requires an open project. The old server is still the dispatcher. The function now lives under `studio/claim/`.
59. Demo requirement save — **moved** in MIG-59 to `app/requirement_demo.py` `_save_demo_requirement` and `edits_for_requirement`. Later moved in MIG-78 to `studio/pack/requirement_demo.py`. The URL stays in `Handler._post`. `_lines` stays in `app/server.py` because `studio/pack/requirement_editor.py` imports it. `_require_demo_requirement` later moved in MIG-60. POST `/seal-pack` does not call it. The old server is still the dispatcher. The function now lives under `studio/pack/`.
60. Demo requirement publish — **moved** in MIG-60 to `app/requirement_demo.py` `_publish_demo_requirement`. Later moved in MIG-78 to `studio/pack/requirement_demo.py`. `_require_demo_requirement` moved with it because nothing else, including tests, called it. The URL stays in `Handler._post`. This does not rebuild Publish. The old server is still the dispatcher. The function now lives under `studio/pack/`.
61. Demo pack seal — **moved** in MIG-61 to `app/requirement_demo.py` `_seal_demo_pack`. Later moved in MIG-78 to `studio/pack/requirement_demo.py`. The URL stays in `Handler._post`. `load_or_create_key` runs before the `pack.json` check. This does not rebuild Publish. The old server is still the dispatcher. The function now lives under `studio/pack/`.
62. Demo requirement page — **moved** in MIG-62 from `app/requirement_page.py` to `studio/pack/requirement_page.py`. Same function. `studio/pack/requirement_demo.py` imports it. The URL stays in `Handler._get`. Shared chrome stays in `app/pages.py`. This move does not add `studio/app.py`, a router, or FastAPI. This move adds no file under `studio/pack/impl/`.
63. Claims editor page — **moved** in MIG-63 from `app/claims_page.py` to `studio/claim/claims_page.py`. Same function. `app/server.py` imports it. The URL stays in `Handler._get`. Shared chrome stays in `app/pages.py`. This move does not add a router or FastAPI. This move adds no file under `studio/claim/impl/`.
64. Check page — **moved** in MIG-64 from `app/check_page.py` to `studio/check/check_page.py`. Same function. `app/server.py` imports it. The URL stays in `Handler._get`. Shared chrome stays in `app/pages.py`. This move does not add a router or FastAPI. This move does not call `curbcheck/api.py`. This move adds no file under `studio/check/impl/`.
65. Review page — **moved** in MIG-65 from `app/review_page.py` to `studio/review/review_page.py`. Same function. `app/review_model.py` and `tests/test_review_compile.py` import it. The URL stays in `Handler._get`. Shared chrome stays in `app/pages.py`. This move does not add a router or FastAPI. This move adds no file under `studio/review/impl/`.
66. Empty-folder POST — **moved** in MIG-66 from `app/empty_folder.py` to `studio/pack/empty_folder.py`. Same function. `app/server.py` imports it. The URL stays in `Handler._post`. This move does not add a router or FastAPI.
67. Extract job abort — **moved** in MIG-67 from `app/extract_abort.py` to `studio/pack/extract_abort.py`. Same function. `app/server.py` imports it. The job id stays parsed in `Handler._post`. This move does not add a router or FastAPI.
68. Extract POST — **moved** in MIG-68 from `app/extract_start.py` to `studio/pack/extract_start.py`. Same functions. `app/server.py` imports `_start_extract`. The URL stays in `Handler._post`. `_load_adapter` and `_locate_repo_pack` stay in `app/server.py`. This move does not add a router or FastAPI.
69. Source-details model — **moved** in MIG-69 from `app/inspect_model.py` to `studio/pack/inspect_model.py`. Same functions. `app/server.py` imports `_inspect_model` and `_select_source`. The URLs stay in `Handler`. `_load_adapter` stays in `app/server.py`. This move does not add a router or FastAPI.
70. Compare model — **moved** in MIG-70 from `app/pack_compare.py` to `studio/pack/pack_compare.py`. Same functions. `app/server.py` imports `_compare_model` and `_apply_compare_form`. The URLs stay in `Handler`. `_active_adapter` stays in `app/server.py`. This move does not add a router or FastAPI.
71. Consolidate model — **moved** in MIG-71 from `app/pack_consolidate.py` to `studio/pack/pack_consolidate.py`. Same functions. `app/server.py` imports `_consolidate_model` and `_apply_consolidation_form`. The URLs stay in `Handler`. `_active_adapter` stays in `app/server.py`. This move does not add a router or FastAPI.
72. Export model — **moved** in MIG-72 from `app/pack_export.py` to `studio/pack/pack_export.py`. Same functions. `app/server.py` imports `_export_model` and `_export_selected`. The URLs stay in `Handler`. `_formex_sources` stays in `app/server.py`. POST still writes the HTTP body itself. This move does not add a router or FastAPI.
73. Copy model — **moved** in MIG-73 from `app/copy_model.py` to `studio/pack/copy_model.py`. Same functions. `app/server.py` imports `_copy_model` and `_select_working_copy`. The URLs stay in `Handler`. Shared helpers stay in `app/server.py`. This move does not add a router or FastAPI.
74. Extract-review model — **moved** in MIG-74 from `app/extract_review.py` to `studio/pack/extract_review.py`. Same functions. `app/server.py` imports `_extract_review_model` and `_apply_extraction_review`. The URLs stay in `Handler`. `_active_adapter` and `_locate_repo_pack` stay in `app/server.py`. This move does not add a router or FastAPI.
75. Pack sections model — **moved** in MIG-75 from `app/catalog_model.py` to `studio/pack/catalog_model.py`. Same functions. `app/server.py` imports `_catalog_model` and `_add_catalog_section`. The URLs stay in `Handler`. Shared helpers stay in `app/server.py`. This move does not add a router or FastAPI.
76. Pack sources model — **moved** in MIG-76 from `app/documents_model.py` to `studio/pack/documents_model.py`. Same functions. `app/server.py` imports `_documents_model`, `_save_curbpack`, and `_save_pack_document`. The URLs stay in `Handler`. `_write_curbpack` stays in `app/server.py` because `tests/test_sys03_door.py` imports it and this module calls it. This move does not add a router or FastAPI.
77. Requirement editor — **moved** in MIG-77 from `app/requirement_editor.py` to `studio/pack/requirement_editor.py`. Same functions. `app/server.py` imports `_editor_model`, `_save_requirement_form`, `_sign_requirement`, and `_run_try_discovery`. The URLs stay in `Handler`. Try-discovery stays a call into `discovery/try_run.py`. This move does not add a router or FastAPI.
78. Demo requirement handler — **moved** in MIG-78 from `app/requirement_demo.py` to `studio/pack/requirement_demo.py`. Same functions. `app/server.py` imports `_demo_requirement`, `_save_demo_requirement`, `_publish_demo_requirement`, and `_seal_demo_pack`. The URLs stay in `Handler`. This does not rebuild Publish. This move does not add a router or FastAPI.
79. Try-discovery file model — **moved** in MIG-79 from `app/try_discovery_file.py` to `studio/claim/try_discovery_file.py`. Same function. `app/server.py` imports `_try_discovery_file_model`. The URL stays in `Handler._get`. This is not a move of `discovery/try_run.py`. This move does not add a router or FastAPI.
80. Claims model — **moved** in MIG-80 from `app/claims_model.py` to `studio/claim/claims_model.py`. Same functions. `app/server.py` imports `_claims_model`, `_create_claim`, `_update_claim`, `_sign_claim`, and `_retire_claim`. The URLs stay in `Handler`. The functions still import shared helpers from `app.server` when they run. This move does not add a router or FastAPI.
81. Discover model — **moved** in MIG-81 from `app/discover_model.py` to `studio/claim/discover_model.py`. Same functions. `app/server.py` imports `_discover_model`, `_add_discover_repo`, `_start_discover`, and `_abort_discover`. The URLs stay in `Handler`. The functions still import shared helpers from `app.server` when they run. This move does not add a router or FastAPI.
82. Check model — **moved** in MIG-82 from `app/check_model.py` to `studio/check/check_model.py`. Same functions. `app/server.py` imports `_check_editor_model`, `_check_report`, and `_run_check`. The URLs stay in `Handler`. `_check_message` stays in `app/server.py`. The model still imports shared helpers from `app.server` when it runs. The Check engine stays in `checks/`. This move does not add a router or FastAPI.
83. Try-discovery HTML — **moved** in MIG-83 from `requirements/ui/try_discovery.py` to `studio/claim/try_discovery.py`. Same functions. `app/server.py` imports `file_page`. `studio/pack/pages.py` imports `dialog_html` when the editor renders. The URL stays in `Handler`. This move does not add a router or FastAPI.
84. Discover page — **moved** in MIG-84 from `claims/ui/pages.py` to `studio/claim/discover_page.py`. Same functions. `app/server.py` imports `discover_page`. The URLs stay in `Handler`. This move does not add a router or FastAPI.
85. Researcher HTML — **moved** in MIG-85 from `claims/ui/researcher.py` to `studio/claim/researcher.py`. Same functions. `claims/ui/http.py` imports the module. `tests/test_discover_claims_ui.py` imports `overview_page` and `requirement_page` from it. The URLs stay in `claims/ui/http.py`, which the old server still calls. This move does not add a router or FastAPI.
86. Pack-editor HTML — **moved** in MIG-86 from `requirements/ui/pages.py` to `studio/pack/pages.py`. Same functions, except `publication_page`, `_seal_form`, and `_publish_form`, which stayed outside `studio/` in `requirements/ui/publication_page.py`. `publication_page` imports `_flash`, `_reading_block`, and `_coverage_label` from `studio.pack.pages`. `app/server.py` imports the pack pages from `studio.pack.pages` and `publication_page` from `requirements.ui.publication_page`. The URLs stay in `Handler`. This move does not rebuild Publish and does not add a router or FastAPI.

## Decided ownership

Decided 2026-11-08, except items 5, 6, and 7, which were decided 2026-12-11. These decisions are also named from [EP-02](EPIC.md). They do not authorize a new story, a package directory, or a behavior change in the current extract. None of them blocks the one-handler migration.

1. **Scaffold.** Its own component, created as late as possible. Refined 2026-12-11: it becomes a standalone component, or possibly a plugin to Studio. EP-02 preserves the current stub: `app/scaffold_page.py`, `app/scaffold_write.py`, `scaffold/stub.py`, and the `/scaffold` routes. This decision does not create the component, the plugin, or a command. Agents and Repair are not this slice.
2. **Try-discovery.** Owned by `studio/claim/` Discovery. The requirement editor only makes an API call. The current button, file view, and job stay where they are until their own slice. Do not fold the search into `studio/pack/`.
3. **Authentication.** `studio/authentication/` and `studio/authorization/`, as in the target architecture. This tree still has no login beyond the open-project redirect. Adding those packages is not part of a behavior-preserving extract of an existing page.
4. **Compare and consolidate apply.** Owned by `studio/pack/`. One shared Requirements backend. The business logic does not live in the router or the UI. The missing HTTP posts were a recorded test gap, not an ownership gap. The compare post later moved in MIG-55. The consolidate post later moved in MIG-56.
5. **Project selection and Studio settings.** A small shell module registered by `studio/app.py`. Not inside `studio/app.py`, and not a Pack, Claim, Check, Compile, or Review component. `open-repo.json` and `product_repos.json` stay children of the Studio workspace. A checkout and a frozen app both use `~/curbpack-studio/workspace`. `--workspace` still selects another directory. This decision does not create the module.
6. **Directory browse.** `discovery/browse.py` and `discovery/browse_ui.py` stay until the shell module in item 5 exists, and then move with it. They do not move under `studio/claim/`. The folder picker registers a product repository. Try-discovery keeps calling it. This decision does not move the files.
7. **Check engine.** This epic moves the bodies in `checks/` into `curbcheck/`, one module at a time. `checks/` re-exports them until the last caller is updated. Review recheck and the CLI call `curbcheck/api.py` first, while the body is still `checks.run`. EP-16 does not take this move. CHK-06 stays done. This decision does not move the files.

## Open questions

1. **Unused `review/view_html.py`.** Proposal: do not migrate it. Confirm it is dead before any later deletion. Deletion is not part of MIG-00.
2. **Demo routes** `/requirement`, `/publish`, `/seal-pack`, `/prepare`. They are reachable and partly untested over HTTP. Proposal: preserve them as historical behavior under `studio/pack/` when their pages are extracted, and do not treat them as the Pack editor. Not a decision to remove them.
3. **`tests/cs/` not collected by `make test`.** Whether they should be added to the suite is a test-policy decision, not a migration step.

## Area rollup

The epic asked for one row per area. Those rows are indexes. Work proceeds by the handler table, one row at a time. Status means the baseline is recorded. It does not mean the area has been migrated or that every handler in it has an HTTP assertion.

| Functional area | Existing implementation | Target owner | Assertion-backed tests (inspected) | Handlers still without an HTTP assertion | Status |
| --- | --- | --- | --- | --- | --- |
| Shell / project / Studio settings | `app/server.py`, `app/project_selector.py`, `app/cover.py` `cover`, `app/home_model.py`, `app/studio_page.py` `studio_page`, `app/studio_model.py`, `app/prepare_post.py` | Shell | `test_project_page.py`, `test_cover_navigation.py`, `test_pilot_pack_selection.py`, `test_sys03_door.py` studio and curbpack save, `test_prepare_post.py` | SVG icon | Cover renderer, Home GET model, and pack-selection POST are extracted. Studio renderer, Studio settings GET model, and Studio settings POST are extracted. Project selection and the handler are not started. |
| Pack catalogue and sources | `requirements/catalog.py`, `studio/pack/pages.py`, `studio/pack/documents_model.py`, `studio/pack/catalog_model.py`, `studio/pack/inspect_model.py`, `studio/pack/empty_folder.py`, remaining server view-models | `studio/pack/` | `test_requirements_catalog.py`, `test_requirements_ui.py`, `test_requirements_inspect.py`, `test_requirements_source.py`, `test_requirements_start_empty.py` | none for those source URLs | The Pack sources view-model, the curbpack save POST, and the pack-document POST later moved in MIG-76. The Pack sections view-model and the catalog section POST later moved in MIG-75. The source-details GET and the source POST later moved in MIG-69. The empty-folder POST later moved in MIG-66. Export later moved in MIG-72 to `studio/pack/pack_export.py`. |
| Extract and jobs | `requirements/extract/`, `requirements/jobs.py` | `studio/pack/` | `test_requirements_extract.py`, `test_requirements_jobs.py`, `test_requirements_job_abort.py`, `test_requirements_ui.py`, `test_revise_loop.py`, `test_e2e_annex_vii.py` | POST job abort URL later moved in MIG-57 | Baseline recorded; migration not started |
| Formex | `requirements/extract/formex/` | `studio/pack/impl/` | `test_formex_inventory.py`, `test_formex_provisions_cra.py`, `test_formex_package.py`, `test_formex_no_number_leak.py`, `test_xml_adapters.py`, `test_cra_vii_compare.py` | no separate HTTP surface | Baseline recorded; migration not started |
| Requirement edit and sign | `requirements/editing.py`, `studio/pack/requirement_editor.py`, editor page, `studio/pack/requirement_page.py` `requirement_page` | `studio/pack/` | `test_m1_requirement.py`, `test_requirement_field_errors.py`, `test_requirements_ui.py`, `test_requirements_publish.py` | POST `/requirement` later moved in MIG-59. POST `/publish` later moved in MIG-60. POST `/seal-pack` later moved in MIG-61. The demo handler later moved in MIG-78 to `studio/pack/requirement_demo.py`. | Demo `/requirement` renderer later moved in MIG-62 to `studio/pack/requirement_page.py`. The requirement editor GET model, save POST, sign POST, and try-discovery POST later moved in MIG-77. Try-discovery stays a call into `discovery/try_run.py`. The demo save later moved in MIG-59. POST `/publish` later moved in MIG-60. POST `/seal-pack` later moved in MIG-61. |
| Working copies, legacy Publish, export | `requirements/workspace.py`, `studio/pack/pack_export.py`, `studio/pack/copy_model.py`, `app/publication_model.py` | `studio/pack/` for the surviving copy and export flow. Publish is legacy functionality pending retirement under EP-11. | `test_requirements_publish.py`, `test_requirements_export.py`, `test_pilot_pack_selection.py` | none beyond the demo publish URLs above | Export GET model and POST later moved in MIG-72. Copy GET model and working-copy select POST later moved in MIG-73. Legacy Publish GET model, seal POST, and publish POST are extracted and not rebuilt. |
| Compare and consolidate | `requirements/compare.py`, `requirements/consolidate.py`, `studio/pack/extract_review.py`, `studio/pack/pack_compare.py`, `studio/pack/pack_consolidate.py` | `studio/pack/`. Shared Requirements backend. See Decided ownership. | domain tests named above; extract-review HTTP asserted | compare and consolidate page smoke; the compare apply URL later moved in MIG-55 and the consolidate apply URL later moved in MIG-56. The gap does not block. | Extract-review GET model and POSTs later moved in MIG-74. The compare model later moved in MIG-70. The consolidate model later moved in MIG-71. |
| Claims | `claims/bind.py`, `studio/claim/claims_page.py` `claims_page`, `studio/claim/claims_model.py` | `studio/claim/` | `test_m3_claims.py`, `test_claim_workflow.py`, `test_claims_binding_ui.py`, `test_create_configured_claims.py`, `test_review_replace_flow.py` | none for the claims editor routes | Claims editor renderer later moved in MIG-63. The Claims GET model, create POST, edit POST, sign POST, and retire POST later moved in MIG-80. The handler is not started. |
| Discovery | `discovery/`, `claims/ui/`, `studio/claim/discover_model.py` | `studio/claim/` | `test_discover_claims_ui.py`, `test_discover_layout.py`, `test_discover_browse.py`, `test_discover_repos.py`, `test_discover_job_abort.py`, `test_discover_feedback.py`, `test_m2_discovery.py`, `test_discovery_assess.py` | POST `/discover/claims/create`. POST discover job abort URL later moved in MIG-58. | The Discover model later moved in MIG-81. Claims pages, job poll, browse, and HTML are not started. |
| Try-discovery | `studio/claim/try_discovery.py`, `discovery/try_run.py`, `studio/claim/try_discovery_file.py` | `studio/claim/` Discovery. The editor only calls it. See Decided ownership. | `test_try_discovery_ui.py` | none for the asserted routes | The file GET model later moved in MIG-79. The POST later moved in MIG-77 with the requirement editor. The HTML later moved in MIG-83. The button and job poll are not started. |
| Curbcheck | `checks/` | `curbcheck/` | `test_check_dispatch.py`, `test_chk07_curbcheck.py`, `test_m4_checks.py`, `test_git_checks.py`, `test_curbcheck_catalogue.py`, `test_curbcheck_package.py` | packaged binary not run in this baseline | Baseline recorded; migration not started |
| Studio Check | `studio/check/check_page.py` `check_page`, `studio/check/check_model.py`, POST `/check` | `studio/check/` → `curbcheck/api.py` | `test_check_editor.py`, `test_chk08_studio.py`, `test_sys03_door.py`, `test_ui_smoke.py` | none for the main POST | Check renderer later moved in MIG-64. The Check GET model, Check run reader, and Check POST later moved in MIG-82. The handler is not started. `app/server.py` is still the dispatcher. |
| Review | `studio/review/review_page.py` `review_page`, `app/review_model.py`, `review/present.py`, decision/sign in `review/compile.py` | `studio/review/` | `test_rev03_review.py`, `test_review_compile.py`, `test_review_replace_flow.py`, `test_review_report_kept.py`, `test_review_discover_again.py`, `test_review_coverage_ui.py` | unused `view_html.py` | Review renderer later moved in MIG-65. The Review GET model, Review compile POST, Review decision POST, and Review sign POST are extracted. The page assembly later moved in MIG-54. |
| Compile | `review/compile.py` assembly, `compile/pdf.py`, `app/review_model.py` `_compile_review` | `studio/compile/` | `test_review_compile.py`, `test_compile_pdf.py`, `test_chk08_studio.py`, `test_ui_smoke.py`, `test_rev03_review.py` | no HTTP PDF route, by inspection | Compile POST extracted in MIG-31. The move into `studio/compile/` is not started. |
| Shared IO and signing | `common/` | shared, plus future `models/pydantic/` when a contract story says so | `test_jsonio.py`, signature cases inside publish and review tests | `tests/cs/` not in `make test` | Baseline recorded; migration not started |
| Install and CLI wiring | `Makefile`, `scripts/`, `app/__main__.py`, `checks/__main__.py` | entrypoints updated in place later | `test_delivery.py`, `test_installers.py`, `test_stop_app.py` | native package smoke not run | Baseline recorded; migration not started |

## MIG-01 — extract `cover`

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Home / cover. GET `/`. Shows the four navigation links, or the project list when no project is open. |
| Baseline | Parent revision `99afc44569b94caa069ce6dd019825bf06dc77fa`. Renderer was `app/pages.py` `cover`. The function ignores its model argument. `Handler._get` still calls `_home_model` (selection side effects) and `_home_message`, then renders. No open project: `_requires_open_project` redirects to `/project`. |
| Extract | `app/cover.py` `cover`. Same function text. `app/server.py` delegates with `cover(_home_model(ws), message=_home_message(query))`. URL, handler, `_home_model`, and `_home_message` stayed in `app/server.py`. `page` and `_flash` stayed in `app/pages.py`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was moved. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET `/`. |
| UI | Not started. Still Python HTML. |
| Gate | Focused, before and after the move: `.venv/bin/python -m unittest tests.test_cover_navigation tests.test_ui_smoke tests.test_pilot_pack_selection`. Before: 10 tests, OK, 3.775s. After: 10 tests, OK, 3.673s. Exit code 0 both times. Then `make test`: **416 PASS, 0 FAIL**, exit code 0, about 87 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | Local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Independent read of `git diff HEAD`. No Critical or Important findings. Three wording notes were applied in this file before the commit: GET `/` stays **Asserted**; `VERIFIED` is not redefined as an extract; `app/cover.py` is listed as an importer of `page` and `_flash`. |

`app.pages.cover` is gone. The only call site was `app/server.py`.

## MIG-02 — extract `requirement_page`

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Demo requirement. GET `/requirement`. Shows the saved demo requirement text, or the project list when no project is open. |
| Baseline | Parent revision `88521e14fcac019ffd9485cf18af14de820a58b2`. Renderer was `app/pages.py` `requirement_page`. `Handler._get` still calls `load_requirement` (`packs/cra-baseline/CRA-ANNEX-VII-RISK.json`) and `snapshot`, then renders. No open project: `_requires_open_project` redirects to `/project`. |
| Extract | `app/requirement_page.py` `requirement_page`. Same function text. The only caller omits `message` and `error`; the original signature stays and still passes them to `_flash`. `_lines` moved with it; `app/pages.py` used that helper only for this function. `app/server.py` delegates with `requirement_page(requirement, reading)`. URL, handler, `load_requirement`, `snapshot`, and `_require_demo_requirement` stayed in `app/server.py`. `app/server.py` `_lines` was not changed. `page`, `_flash`, and `_reading` stayed in `app/pages.py`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was moved. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET `/requirement`. |
| UI | Not started. Still Python HTML. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_ui_smoke tests.test_cover_navigation`. 5 tests, OK, 2.803s. Exit code 0. Those two modules are the only tests that GET the demo `/requirement` URL; no test POSTs it. Then `make test`: **Summary: 416 PASS, 0 FAIL**, exit code 0, about 85 seconds (`real 84.92`). No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Independent read of `git diff HEAD`. No Critical or Important findings. Three wording notes were applied before the commit: the caller omits `message` and `error` but the signature stays; `app/pages.py` no longer calls itself the demo HTML; `test_ui_smoke.py` stays off the edit-and-sign test list. |

`app.pages.requirement_page` is gone. The only call site was `app/server.py`.

## MIG-03 — extract `studio_page`

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Studio settings. GET `/studio`. Shows the studio config form, or the project list when no project is open. |
| Baseline | Parent revision `3f044c1f2b15a1bb0d5b29747bb87efb51c10cc2`. Renderer was `app/pages.py` `studio_page`. `Handler._get` still calls `_studio_model` and `_studio_message`, then renders. POST `/studio` still calls `save_studio_config`. No open project: `_requires_open_project` redirects to `/project`. |
| Extract | `app/studio_page.py` `studio_page`. Same function text. `app/server.py` delegates with `studio_page(_studio_model(ws, query), message=_studio_message(query))`. URL, handler, `_studio_model`, and `_studio_message` stayed in `app/server.py`. POST still calls `save_studio_config` there. `_review_path_chrome` moved with `studio_page`; a search found no other caller. `_current_project_label` stayed in `app/pages.py` because `repo_config_panel` calls it. Claims, Check, and Review in `app/pages.py` use that panel, and so do `requirements/ui/pages.py` and `claims/ui/pages.py`. `studio_page` imports `page`, `_flash`, and `_current_project_label`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was moved. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET and POST `/studio`. |
| UI | Not started. Still Python HTML. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_sys03_door.StudioConfigTest.test_studio_page_creates_and_edits_curbpack_studio_json tests.test_cover_navigation`. 5 tests, OK, 2.250s (`real 2.40`). Exit code 0. Then `make test`: **Summary: 416 PASS, 0 FAIL**, exit code 0, about 85 seconds (`real 85.08`). No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Independent read of `git diff HEAD`. No Critical or Important findings. Two wording notes were applied before the commit: `_current_project_label` is on the keep-importable list, and the deviation list no longer says all product HTML is still in `app/pages.py`. |

`app.pages.studio_page` is gone. The only call site was `app/server.py`.

## MIG-04 — extract `check_page`

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Check. GET `/check`. Shows the open repository's packs and the selected run, or the project list when no project is open. |
| Baseline | Parent revision `28aabea6d69446e64ccf2c2bafab0da0e2bf45b4`. Renderer was `app/pages.py` `check_page`. `Handler._get` still calls `_check_editor_model` and `_check_report`, then renders. POST `/check` still validates `curbpack.json` and calls `run_and_write`. No open project: `_requires_open_project` redirects to `/project`. |
| Extract | `app/check_page.py` `check_page`. Same function text. The only caller omits `error`; the original signature stays and still passes it to `_flash`. `_curbpack_editor` moved with it; a search found no other caller. `app/server.py` delegates with `check_page(result, exit_code, message=_check_message(query), editor=editor)`. URL, handler, `_check_editor_model`, `_check_report`, and `_check_message` stayed in `app/server.py`. POST stays there. `repo_config_panel` stayed in `app/pages.py` because Claims, Review, `requirements/ui/pages.py`, and `claims/ui/pages.py` call it. `check_caption` stays imported in `app/pages.py` because `_review_checks` uses it; `check_page` imports it from `checks.labels`. `check_page` imports `page`, `_flash`, and `repo_config_panel`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was moved. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET and POST `/check`. |
| UI | Not started. Still Python HTML. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_check_editor tests.test_sys03_door.DoorUiTest.test_product_views_are_empty_until_a_repository_is_open tests.test_sys03_door.CheckIoTest.test_check_runs_the_open_repository_and_keeps_dated_results tests.test_sys03_door.ReviewIoTest.test_review_compiles_the_open_repository_run_into_dated_reports tests.test_cover_navigation tests.test_ui_smoke`. 9 tests, OK, 7.230s (`real 7.36`). Exit code 0. Then `make test`: **Summary: 416 PASS, 0 FAIL**, exit code 0, about 85 seconds (`real 85.01`). No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Independent read of `git diff HEAD`. No Critical, Important, or Minor findings. |

`app.pages.check_page` is gone. The only call site was `app/server.py`.

## MIG-05 — extract `claims_page`

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Claims editor. GET `/claims`. Shows existing claims, or a heading when no project is open. |
| Baseline | Parent revision `012d1b8512c44949686d7e1d637b2812ffc6a464`. Renderer was `app/pages.py` `claims_page`. `Handler._get` still chooses the saved, cleared, signed, or retired message, calls `_claims_model`, then renders. POST `/claims`, `/claims/{id}`, `/claims/{id}/sign`, and `/claims/{id}/retire` stay in `app/server.py`. `/claims` is not behind the open-project redirect. |
| Extract | `app/claims_page.py` `claims_page`. Same function text. The only caller omits `error`; the original signature stays and still passes it to `_flash`. `_claim_context`, `_claim_seal_html`, and `_passages_html` moved with it; a search found no other caller. `app/server.py` delegates with `claims_page(_claims_model(ws, query), message=message)`. URL, handler, and `_claims_model` stayed in `app/server.py`. `repo_config_panel` stayed in `app/pages.py` because Review, `requirements/ui/pages.py`, and `claims/ui/pages.py` call it. `claims_page` imports `page`, `_flash`, and `repo_config_panel`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was moved. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET and POST `/claims`. |
| UI | Not started. Still Python HTML. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_claims_binding_ui tests.test_cover_navigation tests.test_ui_smoke tests.test_review_replace_flow`. 12 tests, OK, 5.752s. Exit code 0. Then `make test`: **Summary: 416 PASS, 0 FAIL**, exit code 0, about 85 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Independent read of `git diff HEAD`. No Critical or Important findings. Before the commit: the page import was placed in alphabetical order, and POST `/claims/{id}/retire` is recorded as asserted by `test_review_replace_flow.py`. |

`app.pages.claims_page` is gone. The only call site was `app/server.py`. This is not `studio/claim/researcher.py` `requirement_page`.

## MIG-06 — extract `review_page`

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Review. GET `/review`. Shows the review board, or the project list when no project is open. A missing `curbpack.json` still renders the page with the error. |
| Baseline | Parent revision `b38f830e88fd93d51bc23c4126d4c5b4a42bf092`. Renderer was `app/pages.py` `review_page`. `Handler._get` still calls `_review_view` and `_door_chrome`, then renders. POST `/review` stays in `app/server.py`. |
| Extract | `app/review_page.py` `review_page`. Same function text, and the same text for the nineteen helpers that were only used there (`_review_groups` through `_dialog_id`). Both call sites in `app/server.py` delegate with the same arguments. `tests/test_review_compile.py` imports `review_page` from `app.review_page` because it called the function directly. `page`, `_flash`, `_reading`, and `repo_config_panel` stayed in `app/pages.py`. `check_caption`, `quote`, `re`, the constants `NO_CRA_FIELD` and `NOT_A_LEGAL_CONCLUSION`, and the function `worktree_sentence` moved with this module because nothing left in `app/pages.py` used them. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was moved. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET and POST `/review`. |
| UI | Not started. Still Python HTML. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_rev03_review tests.test_review_compile tests.test_cover_navigation tests.test_ui_smoke tests.test_review_replace_flow tests.test_review_coverage_ui tests.test_review_discover_again`. 55 tests, OK, 27.992s. Exit code 0. Then `make test`: **Summary: 416 PASS, 0 FAIL**, exit code 0, about 82 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Independent read of `git diff HEAD`. No Critical or Important findings. Before the commit, `worktree_sentence` is named as a function, and `NO_CRA_FIELD` and `NOT_A_LEGAL_CONCLUSION` as the two constants. |

`app.pages.review_page` is gone. The call sites were `app/server.py` and `tests/test_review_compile.py`.

## MIG-07 — extract `scaffold_page`

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. The owner stays **Open**.

| Field | Record |
| --- | --- |
| Identifier | Scaffold. GET `/scaffold`. With no open project the open-project gate redirects to the project list. POST writes a stub and redirects to `/scaffold?wrote=1`. |
| Baseline | Parent revision `5f509e04392deba4a0875124a19635be6966eb37`. Renderer was `app/pages.py` `scaffold_page`. `Handler._get` calls it with no arguments, so `message` and `error` stay at their defaults and `?wrote=1` is not read. POST `/scaffold` calls `write_stub` in `scaffold/stub.py`. |
| Extract | `app/scaffold_page.py` `scaffold_page`. Same function text. No private helper moved. `app/server.py` delegates with `scaffold_page()`. The URL and the handler stayed in `app/server.py`. POST calls `write_stub` in `scaffold/stub.py`. `page` and `_flash` stayed in `app/pages.py`. `scaffold/stub.py` is unmoved. No `studio/scaffold/` directory. |
| Move | Not started. Owner is still **Open**. |
| Separate | Not started. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET and POST `/scaffold`. |
| UI | Not started. Still Python HTML. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_cover_navigation tests.test_ui_smoke tests.test_e2e_annex_vii`. 7 tests, OK, 4.158s. Exit code 0. `test_open_project_scaffold_page_shows_the_stub_form` asserts `<h1>Scaffold</h1>`, `action="/scaffold"`, and "The stub is not approved evidence." The other tests still redirect GET `/scaffold` when no project is open, POST `/scaffold` without asserting the stub file, and call `write_stub` directly. Then `make test`: **Summary: 417 PASS, 0 FAIL**, exit code 0, about 86 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Two independent reads of `git diff HEAD`. The first found no Critical findings and one Important finding: the moved HTML was not asserted while the record called the gate passed. Before the commit, `tests/test_ui_smoke.py` gained `test_open_project_scaffold_page_shows_the_stub_form`, and the record cites that assertion. The first review's Minor note is applied: the POST handler calls `write_stub`; the function stays in `scaffold/stub.py`. The second read found no Critical or Important findings. Its smoke-list note is applied: compare and consolidate stay in the smoke-only list, and the scaffold body stays on the Asserted rows. The test does not lock "refuses to overwrite", `name="path"`, or the default path. The record does not claim those strings. |

`app.pages.scaffold_page` is gone. The only call site was `app/server.py`.

## MIG-08 — extract the Pack sources view-model

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Pack sources. GET `/requirements` without `document`. With no open project the open-project gate redirects to the project list. `?document=` is the Pack sections page and is not this step. |
| Baseline | Parent revision `3bd3b0f28a72945b91d7488c6e4e7487f1429a17`. View-model was `app/server.py` `_documents_model`. `Handler._get` calls `documents_page` with that model. POST routes under `/requirements` stay in `app/server.py`. |
| Extract | `app/documents_model.py` `_documents_model`. Same return value and the same calls. `_edit_adapter_choices` moved with it. The model imports `_sync_open_repo`, `_registered_repo_path`, `_adapter_for_url`, `_catalog_job`, and `_catalog_message` from `app.server` when it runs, because those functions still serve other handlers. When the query names a repo id that is already registered, `_sync_open_repo` still writes `open-repo.json`. An unknown id raises `ModelError` and does not write. This function does not write pack files, claim files, or `curbpack.json`. `app/server.py` delegates with `_documents_model(ws, query)`. The URL, the `?document=` branch, and the POST handlers stayed in `app/server.py`. `documents_page` stayed in `requirements/ui/pages.py`. No `studio/` directory. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET `/requirements`. |
| UI | Not started. `documents_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_cover_navigation tests.test_sys03_door tests.test_requirements_export tests.test_requirements_ui`. 50 tests, OK, 16.784s. Exit code 0. Then `make test`: **Summary: 417 PASS, 0 FAIL**, exit code 0, about 85 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Two independent reads of `git diff HEAD`. The first found no Critical findings and one Important finding: the record said the view-model writes no files, while a query that names a repo still writes `open-repo.json` through `_sync_open_repo`. That disclosure is now in the behavior row and the Extract cell. The same review's Minor notes are applied: the definition moved and `app/server.py` imports it, and the Pack catalogue rollup says this view-model is extracted. The second read found no Critical or Important findings. Its note is applied: the write happens when the named id is already registered. An unknown id raises `ModelError` and does not write. |

The definition of `_documents_model` moved to `app/documents_model.py`. `app/server.py` imports it, and `Handler._get` calls it.

## MIG-09 — extract the requirement editor GET model and save

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Requirement editor. GET `/requirements/requirement/{id}` and POST that saves the form. Sign is `/requirements/requirement/{id}/sign` and is not this step. Try-discovery is not this step. |
| Baseline | Parent revision `955ed68477c7d93b3af0dba603f0e8a8b377c406`. GET model was `app/server.py` `_editor_model`. POST called `_save_requirement_form` and redirected with `saved=1`. |
| Extract | `app/requirement_editor.py` `_editor_model`, `_editor_message`, `_save_requirement_form`, and `_edits_from_form`. Same return values and the same calls, apart from importing `_open_requirement`, `_pack_query`, and `_lines` from `app.server` when those functions run. `_open_requirement` stays for try-discovery and sign. `_pack_query` stays for the sign, try-discovery, and save redirects, `_repo_pack_copy_model`, and `_requirement_editor_for_error`. `_lines` stays for the demo `edits_for_requirement`. GET does not write files. POST writes the working requirement through `save_working_requirement` and does not sign. `app/server.py` still owns the URL, the `saved=1` redirect, sign, and try-discovery. `editor_page` stayed in `requirements/ui/pages.py`. `assign_reference_numbers` is no longer imported by `app/server.py`. The unused `import copy` left with `_edits_from_form`. No `studio/` directory. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves the editor GET and POST. |
| UI | Not started. `editor_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_ui tests.test_requirement_field_errors tests.test_try_discovery_ui tests.test_m1_requirement`. 16 tests, OK, 5.089s. Exit code 0. Then `make test`: **Summary: 417 PASS, 0 FAIL**, exit code 0, about 86 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Independent read of `git diff HEAD`. No Critical or Important findings. Before the commit, the unused `import copy` was removed, and the Extract cell names the remaining caller of each helper that stayed in `app/server.py`. |

The definitions moved to `app/requirement_editor.py`. `app/server.py` imports `_editor_model` and `_save_requirement_form`. `Handler._get` and `Handler._post` call them.

## MIG-10 — extract the Pack export GET model and write

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Pack export. GET `/requirements/export` and POST that writes a directory. This does not publish a release. |
| Baseline | Parent revision `056705af581762f9e4155b3b34a8fcf45b2959bd`. GET model was `app/server.py` `_export_model`. POST called `_export_selected`. |
| Extract | `app/pack_export.py` `_export_model`, `_export_document`, and `_export_selected`. Same return values and the same calls, apart from importing `_formex_sources` from `app.server` when `_export_document` runs. `_formex_sources` stays because discover sources and the catalog model use it. Both GET and POST call `_export_document`, so both locate a repository pack or a selected working copy by pack id. POST also writes `destination/<pack-id>/` through `export_pack`. A destination conflict redirects and leaves the existing directory. `app/server.py` still owns the URL. `export_page` stayed in `requirements/ui/pages.py`. `export_pack` is no longer imported by `app/server.py`. No `studio/` directory. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET and POST `/requirements/export`. |
| UI | Not started. `export_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_export tests.test_cover_navigation tests.test_requirements_ui`. 33 tests, OK, 9.911s. Exit code 0. Then `make test`: **Summary: 417 PASS, 0 FAIL**, exit code 0, about 87 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Independent read of `git diff HEAD`. No Critical or Important findings. Before the commit, the catalogue rollup no longer says export is not started, and export locates a repository pack or a selected working copy by pack id. |

The definitions moved to `app/pack_export.py`. `app/server.py` imports `_export_model` and `_export_selected`. `Handler._get` and `Handler._post` call them.

## MIG-11 — extract the extract-review GET model and apply

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Extract review. GET `/requirements/extract/review` and POST that applies the chosen fields. |
| Baseline | Parent revision `08e843cbebc83681e3456e12ac5390d767c3f9e1`. GET model was `app/server.py` `_extract_review_model`. POST called `_apply_extraction_review` and redirected to the returned path. |
| Extract | `app/extract_review.py` `_extract_review_model` and `_apply_extraction_review`. Same return values and the same calls, apart from importing `_active_adapter` and `_locate_repo_pack` from `app.server` when they run. Those two stay because other handlers use them. GET does not write files. When the form posts `pack`, and at least one choice is posted, POST writes that product repo's pack version directory through `apply_extraction_choices`. When no `pack` is posted, the same call writes the destination working copy. An empty choice list does not call it. `app/server.py` still owns the URL and the redirect. `extract_review_page` stayed in `requirements/ui/pages.py`. `extraction_review` and `apply_extraction_choices` are no longer imported by `app/server.py`. No `studio/` directory. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET and POST `/requirements/extract/review`. |
| UI | Not started. `extract_review_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_compare tests.test_requirements_ui`. 15 tests, OK, 3.483s. Exit code 0. Then `make test`: **Summary: 417 PASS, 0 FAIL**, exit code 0, about 86 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Two independent reads of `git diff HEAD`. The first found no Critical findings and one Important finding: the MIG-10 stop still said extract-review was not started. That stop was removed. The second read found no Critical findings and one Important finding: the record said every POST write is the working copy, while a posted `pack` writes the product repo's pack directory. That disclosure is now in the behavior row, the page row, the module row, and the Extract cell. No third read. No Minor findings. |

The definitions moved to `app/extract_review.py`. `app/server.py` imports `_extract_review_model` and `_apply_extraction_review`. `Handler._get` and `Handler._post` call them.

## MIG-12 — extract the compare GET model and transfer

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Compare. GET `/requirements/compare` and POST `/requirements/compare/apply` that transfers one field. |
| Baseline | Parent revision `2b2d6f787dfaacc175b4fee1c2d73dc3d834cabb`. GET model was `app/server.py` `_compare_model`. POST called `_apply_compare_form`, then redirected to `/requirements/compare?left={source}&right={destination}`. |
| Extract | `app/pack_compare.py` `_compare_model`, `_compare_options`, `_compare_ref_kind`, `_resolve_compare_ref`, and `_apply_compare_form`. Same return values and the same calls, apart from importing `_active_adapter` from `app.server` when the model and the apply run. That helper stays because other handlers use it. GET does not write files. POST writes the destination working copy through `apply_transfer`. A destination ref that is not a working copy raises `ModelError` before that call. `app/server.py` still owns both URLs and the redirect. `compare_page` stayed in `requirements/ui/pages.py`. `compare_copies` and `apply_transfer` are no longer imported by `app/server.py`. No `studio/` directory. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET `/requirements/compare` and POST `/requirements/compare/apply`. |
| UI | Not started. `compare_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_compare tests.test_cover_navigation`. 15 tests, OK, 2.361s. Exit code 0. Then `make test`: **Summary: 417 PASS, 0 FAIL**, exit code 0, about 85 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. No test posts `/requirements/compare/apply`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Independent read of `git diff HEAD`. No Critical or Important findings. One Minor finding: the Compare page row wrote the redirect as `/requirements/compare?left=&right=`. That cell now uses `left={source}&right={destination}`, matching the handler. |

The definitions moved to `app/pack_compare.py`. `app/server.py` imports `_compare_model` and `_apply_compare_form`. `Handler._get` and `Handler._post` call them.

## MIG-13 — extract the consolidate GET model and merge

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Consolidate. GET `/requirements/consolidate` and POST `/requirements/consolidate/apply` that merges the chosen drafts. |
| Baseline | Parent revision `6a6fe298f362387b04942dee652dcf8838fe306e`. GET model was `app/server.py` `_consolidate_model`. POST called `_apply_consolidation_form`, then redirected to `/requirements/consolidate?merged=1`. |
| Extract | `app/pack_consolidate.py` `_consolidate_model` and `_apply_consolidation_form`. Same return values and the same calls, apart from importing `_active_adapter` from `app.server` when they run. That helper stays because other handlers use it. GET does not write files. POST calls `apply_consolidation` on the selected working copy. That function saves one unsigned requirement and removes the other unsigned drafts, or writes nothing. No selected copy, or digest id and value lists of different lengths, raises `ModelError` before the call. `app/server.py` still owns both URLs and the redirect. `consolidate_page` stayed in `requirements/ui/pages.py`. `suggest_consolidations` and `apply_consolidation` are no longer imported by `app/server.py`. No `studio/` directory. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET `/requirements/consolidate` and POST `/requirements/consolidate/apply`. |
| UI | Not started. `consolidate_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_consolidate tests.test_cover_navigation`. 7 tests, OK, 1.700s. Exit code 0. Then `make test`: **Summary: 417 PASS, 0 FAIL**, exit code 0, about 85 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. No test posts `/requirements/consolidate/apply`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Independent read of `git diff HEAD`. No Critical, Important, or Minor findings. |

The definitions moved to `app/pack_consolidate.py`. `app/server.py` imports `_consolidate_model` and `_apply_consolidation_form`. `Handler._get` and `Handler._post` call them.

## MIG-14 — extract the Pack sections GET model

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Pack sections. GET `/requirements?document=` shows the sections of one pack. |
| Baseline | Parent revision `216be8ebe36adf293f0198465b2f7eb7252705bf`. GET model was `app/server.py` `_catalog_model`. The URL stayed in `Handler._get`. |
| Extract | `app/catalog_model.py` `_catalog_model`, `_repo_pack_sections_model`, `_requirement_section`, `_sections_with_requirements`, `_sections_named_by_locators`, and `_pack_has_requirements`. Same return values and the same calls, apart from importing the shared helpers from `app.server` when they run. `_catalog_job` stays in `app/server.py` because `app/documents_model.py` imports it. Does not write pack requirement files. When the query names a repo id that is already registered, `_sync_open_repo` writes `open-repo.json`. An unknown id raises `ModelError` and does not write. A sections page that has an open repo loads Pack `sections`. No open repo returns an empty model. `app/server.py` still owns the URL. `catalog_page` stayed in `requirements/ui/pages.py`. No `studio/` directory. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET `/requirements?document=`. |
| UI | Not started. `catalog_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_ui tests.test_cover_navigation tests.test_requirements_catalog`. 10 tests, OK, 5.122s. Exit code 0. The first run failed because `_catalog_job` had moved while `app/documents_model.py` still imports it from `app.server`. It was put back before this passing run. Then `make test`: **Summary: 417 PASS, 0 FAIL**, exit code 0, about 87 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Independent read of `git diff HEAD`. No Critical, Important, or Minor findings. |

The definitions moved to `app/catalog_model.py`. `app/server.py` imports `_catalog_model`. `Handler._get` calls it when the query has `document`.

## MIG-15 — extract the copy GET model

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Working copies. GET `/requirements/copy` shows the selected copy, or one repo pack when `pack` is set. |
| Baseline | Parent revision `559317bba9be9113940248429791ab08f254cfe5`. GET model was `app/server.py` `_copy_model`. The URL stayed in `Handler._get`. |
| Extract | `app/copy_model.py` `_copy_model`, `_repo_pack_copy_model`, `_copy_document`, `_document_for_adapter`, and `_requirement_in_section`. Same return values and the same calls, apart from importing the shared helpers from `app.server` when they run. `_requirement_in_section` moved because nothing else calls it. Does not write requirement files. Without `pack`, when the selection names a pack id that a listed adapter uses, `_sync_adapter_for_pack` writes `source_adapter.json`. A `pack=` query does not call that helper. `app/server.py` still owns the URL. `copy_page` stayed in `requirements/ui/pages.py`. `load_catalog` is no longer imported by `app/server.py`. No `studio/` directory. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET `/requirements/copy`. |
| UI | Not started. `copy_page` is still the Python page. |
| Gate | Focused, before moving `_requirement_in_section`: `.venv/bin/python -m unittest tests.test_pilot_pack_selection tests.test_requirements_ui`. 9 tests, OK, 4.065s. After that helper moved: the same two modules plus `tests.test_cover_navigation`. 13 tests, OK, 5.623s. Exit code 0. Then `make test`: **Summary: 417 PASS, 0 FAIL**, exit code 0, about 82 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Two independent reads of `git diff HEAD`. The first found no Critical findings and one Important finding: `_requirement_in_section` is used only by the copy model and was still in `app/server.py`. It moved into `app/copy_model.py`, and the caller sentence was corrected. The same read's Minor note is applied: the page and module rows cite the repo-pack copy GET, the selected-copy signed row, and the working-copy page that does not name a catalog document. The second read found no Critical, Important, or Minor findings. At that read, no test requested `/requirements/copy` with `section`. The filter had moved unchanged and was unasserted. The paragraph below names the later test that asserts it. |

The definitions moved to `app/copy_model.py`. `app/server.py` imports `_copy_model`. `Handler._get` calls it for `/requirements/copy`.

The section filter recorded above is now asserted by `tests/test_requirements_ui.py` `test_copy_section_keeps_only_the_named_article`. That test does not move the model. Independent read of this diff: no Critical or Important findings. One Minor finding: the MIG-15 review cell still said the filter stays unasserted. That sentence is now past tense. Focused: `.venv/bin/python -m unittest tests.test_requirements_ui.RepoPackSectionsTest.test_copy_section_keeps_only_the_named_article`. 1 test, OK, 0.613s. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 87 seconds. Earlier extract gates stay at 417 because this test was added after them.

## MIG-16 — extract the legacy Publish GET model

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This is not a rebuild of Publish.

| Field | Record |
| --- | --- |
| Identifier | Legacy Publish. GET `/requirements/publish` shows the selected working copy, its seal, and publication blockers. |
| Baseline | Parent revision `94db3df0ee9b570506af9188df84b1a1d6b14c02`. GET model was `app/server.py` `_publication_model`. POST stayed `_publish_selected` and redirected to `/requirements?published=1`. |
| Extract | `app/publication_model.py` `_publication_model`. Same return value and the same calls, apart from importing `_active_adapter`, `_requirement_rows`, and `_coverage_detail` from `app.server` when it runs. `_active_adapter` stays because other handlers use it. `_requirement_rows` and `_coverage_detail` stay because `app/copy_model.py` also calls them. GET does not write files. POST `_publish_selected` stayed in `app/server.py` and still calls `publish_pack`. `app/server.py` still owns both URLs and the redirect. `publication_page` stayed in `requirements/ui/pages.py`. `read_pack_seal` and `list_publication_blockers` are no longer imported by `app/server.py`. No `studio/` directory. Legacy functionality pending retirement under EP-11. The former separate Publish lifecycle is retired there. This slice does not rebuild or extend it. |
| Move | Not started. File is not under `studio/`. Retirement is EP-11 work, not this extract. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET and POST `/requirements/publish`. |
| UI | Not started. `publication_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_ui tests.test_requirements_publish`. 16 tests, OK, 3.730s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 86 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Independent read of `git diff HEAD`. No Critical or Important findings. One Minor finding: the record said all three shared helpers stay because other handlers use them. `_requirement_rows` and `_coverage_detail` stay because `app/copy_model.py` also calls them. That sentence is corrected. |

The definition moved to `app/publication_model.py`. `app/server.py` imports `_publication_model`. `Handler._get` calls it. `Handler._post` still calls `_publish_selected`.

## MIG-17 — extract the try-discovery file GET model

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Try-discovery file. GET `/requirements/requirement/{id}/try-discovery/file` shows one file from a discovery test run. |
| Baseline | Parent revision `e992f929399a645599e2e3615306a274d55bfaa1`. GET model was `app/server.py` `_try_discovery_file_model`. The URL stayed in `Handler._get`. |
| Extract | `app/try_discovery_file.py` `_try_discovery_file_model`. Same return value and the same calls. It imports `load_repos`, `find_repo`, `resolve_repo_path`, `load_try_result`, `candidate_for_path`, and `read_try_file` directly. The model does not write files. `Handler.do_GET` still calls `_sync_open_repo` before the page. When `repo` names an already registered id, that writes `open-repo.json`. An unknown `repo` does not write: `do_GET` discards that `ModelError`, and the model returns `Unknown repo {id}` for `file_page` to render. `read_try_file` raises `ModelError` for any rejected path, and the model returns that message. `app/server.py` still owns the URL. POST try-discovery and `read_try_job` stay there. `file_page` stayed in `requirements/ui/try_discovery.py`. `candidate_for_path`, `load_try_result`, and `read_try_file` are no longer imported by `app/server.py`. No `studio/` directory. Not folded into `studio/pack/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves this GET. |
| UI | Not started. `file_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_try_discovery_ui`. 2 tests, OK, 1.457s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 87 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Two independent reads of `git diff HEAD`. The first found no Critical findings and one Important finding: the record said this GET writes nothing, while `Handler.do_GET` still writes `open-repo.json` through `_sync_open_repo` when `repo` names a registered id. That disclosure is now in the behavior row and the Extract cell. The same review's Minor note is applied: the `requirements/ui/` module row points try-discovery HTML at `studio/claim/` Discovery. The second read found no Critical or Important findings. Its note is applied: an unknown `repo` does not write, `do_GET` discards that `ModelError`, and the model returns `Unknown repo {id}`; `read_try_file` raises `ModelError` for any rejected path and the model returns that message. |

The definition moved to `app/try_discovery_file.py`. `app/server.py` imports `_try_discovery_file_model`. `Handler._get` calls it.

## MIG-18 — extract the Discover packs GET model

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Discover packs. GET `/discover` and GET `/discover/repo` show the pack list for the open project. `/discover/repo` passes `product=True`, which only sets `mode` to `product`. |
| Baseline | Parent revision `5113d9e4e95a21a068442e1c24590326636f4d29`. GET model was `app/server.py` `_discover_model`. The URL stayed in `Handler._get`. |
| Extract | `app/discover_model.py` `_discover_model` and `_discover_pack_rows`. Same return value and the same calls, apart from importing `_listed_repos`, `_sync_open_repo`, and `_door_path_fields` from `app.server` when the model runs. Those three stay because other handlers use them. `_discover_pack_rows` moved because nothing else called it. `_discover_sections`, `_curbpack_pack_ids`, `_copy_choices`, and `_copy_claim_counts` stay in `app/server.py` because this model does not call them. The model calls `_sync_open_repo`. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json`. `Handler.do_GET` calls `_sync_open_repo` before the page as well, so a registered id is written twice and the page returns. An unknown id raises `ModelError` before that write. `do_GET` discards the first raise. `/discover` and `/discover/repo` require an open project. With no open repo, `do_GET` redirects to `/project` and the model does not run. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. With an open repo and an unknown id, the model's second call raises and `do_GET` calls `_fail`. A registered id, and a query with no repo id while a repo is already open, do not raise. A query with no repo id skips the `open-repo.json` write. An already open repo can still rewrite a retired claim. `_discover_pack_rows` reads `curbpack.json` and pack requirements. A claim that already has `checks` is only read. A stored claim is rewritten in place only when `check` is a non-empty string, `id` and `requirement_id` are strings, and `validate_claim` accepts the upgraded document: `read_claims` calls `load_claim`, and `load_claim` writes that claim. `upgrade_stored_claim` calls that shape retired. Otherwise the file stays. `ModelError` from that read is swallowed and the row builder uses no claims. `read_discover_job` and `reviewable_targets` only read. `app/server.py` still owns both URLs. POST `/discover/repos` and POST `/discover/run` stay there. `discover_page` stayed in `claims/ui/pages.py`. `reviewable_targets` is no longer imported by `app/server.py`. `read_discover_job` stays because `_send_discover_job` uses it. No `studio/` directory. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves both GETs. |
| UI | Not started. `discover_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_discover_layout tests.test_ui_smoke tests.test_project_page`. 5 tests, OK, 2.820s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 87 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Two independent reads of `git diff HEAD`. The first found no Critical findings and one Important finding: the record said `_discover_pack_rows` does not write, while `read_claims` calls `load_claim`, and `load_claim` writes a stored claim that has top-level `check` and no `checks`. That disclosure is now in the behavior row and the Extract cell. The same review's Minor note is applied: the architecture inventory names `app/discover_model.py`. The second read found no Critical findings and two Important findings. The open-project sentence said the model's second call fails whenever a repo is open. It fails only for an unknown id while a repo is already open. A query with no repo id was said to write nothing. That query skips `open-repo.json`, the closed-project redirect can write `product_repos.json`, and an open repo can still rewrite a retired claim. Those sentences are corrected. Its Minor notes are applied: the rewrite happens only when `check` is a non-empty string, `id` and `requirement_id` are strings, and `validate_claim` accepts the upgrade; the handler row names `read_claims` and `load_claim`. No third read. |

The definition moved to `app/discover_model.py`. `app/server.py` imports `_discover_model`. `Handler._get` calls it.

## MIG-19 — extract the Home GET model

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Home. GET `/` shows the cover when a project is open. |
| Baseline | Parent revision `978184f958235f24fc751a642763264553a8216a`. GET model was `app/server.py` `_home_model`. The URL stayed in `Handler._get`. `cover` was already in `app/cover.py`. |
| Extract | `app/home_model.py` `_home_model`. Same return value and the same calls, apart from importing `_sync_adapter_for_pack` from `app.server` when it runs. That helper stays because `_apply_pack_selection` and `app/copy_model.py` use it. `ensure_default_selection` stays imported by `app/server.py` because `_selected_pack_requirements` calls it. `list_pack_options` is no longer imported by `app/server.py`. The model does not call `_sync_open_repo`. `Handler.do_GET` still calls it before the page. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json`. An unknown id raises `ModelError` before that write; `do_GET` discards it. `/` requires an open project. With no open repo, `do_GET` redirects to `/project` and the model does not run. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. With an open repo, the model runs. `_get` does not load a workspace catalog before the cover. The redirect returns before `_get`, so it does not create a workspace catalog. `ensure_default_selection` writes `selection.json` only when the current selection does not resolve and a working copy or a published release exists. A working copy is chosen before a published release. A selection that already resolves is not replaced. `ModelError` from that call is swallowed. When the selection `pack_id` is a string and a listed adapter uses that pack id, `_sync_adapter_for_pack` writes `source_adapter.json`. No matching adapter does not write that file. `list_pack_options`, `read_selection`, and `resolve_selected_pack` only read. The working copy and `curbpack.json` are not written. `app/server.py` still owns the URL and `_home_message`. `cover` stayed in `app/cover.py` and ignores the model argument. No `studio/` directory. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET `/`. |
| UI | Not started. `cover` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_cover_navigation tests.test_ui_smoke tests.test_pilot_pack_selection`. 11 tests, OK, 4.564s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 88 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. The focused tests assert the cover, the closed-project redirect, and that `selection.json` is absent when the workspace has no pack. The HTTP tests do not assert a created `selection.json` or `source_adapter.json` from GET `/`. `test_pilot_pack_selection.py` `test_default_is_latest_working_and_explicit_selection_is_stable` calls `ensure_default_selection` directly and asserts the later working copy. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Two independent reads of `git diff HEAD`. The first found no Critical findings and one Important finding: with a project open, `Handler._get` does not load a workspace catalog before the cover, and `_registered_sources` returns an empty list. That sentence is now in the behavior row and the Extract cell. The same review's note is applied: the tests assert that `selection.json` is absent when the workspace has no pack. The second read found no Critical or Important findings. Its note is applied: the HTTP tests do not assert a created `selection.json` or `source_adapter.json` from GET `/`, and `test_default_is_latest_working_and_explicit_selection_is_stable` asserts the selection `ensure_default_selection` returns. |

The definition moved to `app/home_model.py`. `app/server.py` imports `_home_model`. `Handler._get` calls it.

## MIG-20 — extract the Studio settings GET model

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Studio settings. GET `/studio` shows the studio config form when a project is open. |
| Baseline | Parent revision `79f702ef74df58d6978cf434f6ea4a39d1fcc7bb`. GET model was `app/server.py` `_studio_model`. The URL stayed in `Handler._get`. `studio_page` was already in `app/studio_page.py`. |
| Extract | `app/studio_model.py` `_studio_model`. Same return value and the same calls, apart from importing `_door_chrome` and `_registered_repo_path` from `app.server` when it runs. Those two stay because other handlers use them. `save_studio_config` and `studio_from_form` stay imported by `app/server.py` because POST uses them. `created_studio_config`, `editor_values`, and `studio_file` are no longer imported by `app/server.py`. The model calls `_door_chrome`, which calls `_sync_open_repo`. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json`. `Handler.do_GET` calls `_sync_open_repo` before the page as well, so a registered id is written twice and the page returns. An unknown id raises `ModelError` before that write. `do_GET` discards the first raise. `/studio` requires an open project. With no open repo, `do_GET` redirects to `/project` and the model does not run. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. With an open repo and an unknown id, the model's second call raises and `do_GET` calls `_fail`. A registered id, and a query with no repo id while a repo is already open, do not raise. A query with no repo id skips the `open-repo.json` write. With an open repo, `_get` does not load a workspace catalog before the page. The redirect returns before `_get`, so it does not create a workspace catalog. The model reads `curbpack-studio.json` when that file is present and does not write it. A missing file uses `created_studio_config` in memory. `_door_path_fields` reads `curbpack.json` and does not write it. POST `/studio` with `action=save` stays in `app/server.py` and writes `curbpack-studio.json` through `save_studio_config`. Any other POST to that URL redirects without saving. `app/server.py` still owns the URL and `_studio_message`. `studio_page` stayed in `app/studio_page.py`. No `studio/` directory. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET and POST `/studio`. |
| UI | Not started. `studio_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_sys03_door.StudioConfigTest.test_studio_page_creates_and_edits_curbpack_studio_json tests.test_cover_navigation`. 5 tests, OK, 2.235s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 85 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Independent read of `git diff HEAD`. No Critical or Important findings. The write record matches `open-repo.json`, `product_repos.json`, `curbpack-studio.json`, and `curbpack.json`. |

The definition moved to `app/studio_model.py`. `app/server.py` imports `_studio_model`. `Handler._get` calls it. `Handler._post` still handles POST `/studio`.

## MIG-21 — extract the Check GET model

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Check. GET `/check` shows the open repository's packs and the selected run when a project is open. |
| Baseline | Parent revision `01595379b4b8463f2d89a8851436ebbd55819c09`. GET model was `app/server.py` `_check_editor_model`. The URL stayed in `Handler._get`. `check_page` was already in `app/check_page.py`. |
| Extract | `app/check_model.py` `_check_editor_model` and `_confined_run_result_path`. Same return value and the same calls, apart from importing `_listed_repos`, `_sync_open_repo`, `_door_path_fields`, and `_registered_repo_path` from `app.server` when the model runs. Those four stay because other handlers use them. `_confined_run_result_path` moved because nothing else called it. `_check_report` and `_check_message` stay in `app/server.py`. `_pack_version_dir` and `packs_dir` stay imported by `app/server.py` because other handlers use them. The model imports those two from `checks.run`. The model calls `_sync_open_repo`. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json`. `Handler.do_GET` calls `_sync_open_repo` before the page as well, so a registered id is written twice and the page returns. An unknown id raises `ModelError` before that write. `do_GET` discards the first raise. `/check` requires an open project. With no open repo, `do_GET` redirects to `/project` and the model does not run. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. With an open repo and an unknown id, the model's second call raises and `do_GET` calls `_fail`. A registered id, and a query with no repo id while a repo is already open, do not raise from `_sync_open_repo`. A query with no repo id skips the `open-repo.json` write. After that call, a returned id that is not in the listed repos raises `ModelError` and the model stops. With an open repo, `_get` does not load a workspace catalog before the page. The redirect returns before `_get`, so it does not create a workspace catalog. The model reads `curbpack.json` and pack directories and does not write them. `_confined_run_result_path` reads a run-result file under the results directory and does not write. `_check_report` stays in `app/server.py` and reads that file through `load_run_result`. POST `/check` stays in `app/server.py`. A posted repo id calls `set_open_repo`. `action=check` calls `new_run_result_path`, which creates the results directory when it is missing, then `run_and_write`, which writes the new run-result file. Any other POST to that URL redirects without that run. This POST does not write `curbpack.json`. `app/server.py` still owns the URL. `check_page` stayed in `app/check_page.py`. No `studio/` directory. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET and POST `/check`. |
| UI | Not started. `check_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_check_editor tests.test_sys03_door.CheckIoTest tests.test_cover_navigation tests.test_ui_smoke`. 8 tests, OK, 6.800s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 87 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Independent read of `git diff HEAD`. No Critical or Important findings. One Minor finding: the path-confinement row still listed `_confined_run_result_path` in `app/server.py`. That cell now names `app/check_model.py`. The write record matches `open-repo.json`, `product_repos.json`, `curbpack.json`, the results directory, and the run-result file. |

The definition moved to `app/check_model.py`. `app/server.py` imports `_check_editor_model`. `Handler._get` calls it, then `_check_report`. `Handler._post` still handles POST `/check`.

## MIG-22 — extract the Check run reader

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Check run reader. GET `/check` reads the run-result chosen by `_check_editor_model` and passes it to `check_page`. |
| Baseline | Parent revision `75ea596f0265040a874359f5b284976f4a01cb02`. The reader was `app/server.py` `_check_report`. The URL stayed in `Handler._get`. |
| Extract | `app/check_model.py` `_check_report`. Same return value and the same calls. It imports `load_run_result` directly. `process_exit_code` stays a local import inside the function. `process_exit_code` is no longer imported by `app/server.py`. `load_run_result` stays imported by `app/server.py` because other handlers use it. The reader does not write files. An empty `run_result_path`, or a path that is not a file, returns `None, None`. Otherwise it reads that file through `load_run_result`. A non-empty `exit` is passed to `int` and returned. An empty `exit` uses `process_exit_code`. A non-numeric `exit` raises `ValueError`, and `do_GET` calls `_fail`. A file that `load_run_result` rejects raises, and `do_GET` calls `_fail`. The GET writes recorded for `_check_editor_model` still happen before this reader. `app/server.py` still owns the URL, `_check_message`, and POST `/check`. `check_page` stayed in `app/check_page.py`. No `studio/` directory. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET and POST `/check`. |
| UI | Not started. `check_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_check_editor tests.test_sys03_door.CheckIoTest tests.test_cover_navigation tests.test_ui_smoke`. 8 tests, OK, 6.784s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 86 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Independent read of `git diff HEAD`. No Critical or Important findings. One Minor finding: the Check view-model row still said `_check_report` stays in `app/server.py`. That location now names `app/check_model.py`. The MIG-21 Extract cell still records where the reader was at that step. |

The definition moved to `app/check_model.py`. `app/server.py` imports `_check_report`. `Handler._get` calls it after `_check_editor_model`.

## MIG-23 — extract the Review GET model

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Review. GET `/review` shows the review board when a project is open. |
| Baseline | Parent revision `f4bcf759507b8bc2e6cd98c578897dfdbb7b877b`. GET model was `app/server.py` `_review_view`. The URL stayed in `Handler._get`. `review_page` was already in `app/review_page.py`. |
| Extract | `app/review_model.py` `_review_view`, `_review_file_view`, `_dated_entries`, `_same_as_latest_run`, `_expanded_query`, `_raw_presentation`, `_report_presentation`, and `_unchecked_for_repo`. Same return values and the same calls, apart from importing `_sync_open_repo`, `_registered_repo_path`, `_requested_dated`, and `_report_sources_for_repo` from `app.server` when they run. `_requested_dated` and `_report_sources_for_repo` stay because POST `/review/compile` uses them. `_sync_open_repo` and `_registered_repo_path` stay because other handlers use them. `load_report`, `read_report_signature`, `same_run`, and `unchecked_requirement_ids` are no longer imported by `app/server.py`. The model calls `_sync_open_repo`. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json`. `Handler.do_GET` calls `_sync_open_repo` before the page. After a normal return, `Handler._get` calls `_door_chrome`, which calls `_sync_open_repo` again, so a registered id that renders the page is written three times. An unknown id raises `ModelError` before that write. `do_GET` discards the first raise. `/review` requires an open project. With no open repo, `do_GET` redirects to `/project` and the model does not run. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. With an open repo and an unknown id, the model's call raises. The message does not contain `curbpack.json`, so the handler re-raises and `do_GET` calls `_fail`. A query with no repo id skips the `open-repo.json` write. With an open repo, `_get` does not load a workspace catalog before the page. The redirect returns before `_get`, so it does not create a workspace catalog. A `ModelError` or `ValueError` whose text contains `curbpack.json` is caught in `Handler._get`. That path calls `_sync_open_repo` again and renders the error page. A selected report calls `_report_presentation`, and a selected result calls `_raw_presentation`. Each calls `load_claims`. A claim that already has `checks` is only read. A stored claim is rewritten in place only when `check` is a non-empty string, `id` and `requirement_id` are strings, and `validate_claim` accepts the upgraded document. Otherwise the file stays. A GET with neither `report` nor `result` does not call `load_claims`. `_unchecked_for_repo` reads pack directories and does not write. `_review_file_view` reads one repo-relative file and does not write. `git_commit_signature` runs `git log` and does not write. POST `/review`, `/review/compile`, and the sign branch stay in `app/server.py`. `/review/compile` calls `write_report`. The sign branch calls `save_report_signature`. `app/server.py` still owns the URL and `_door_chrome`. `review_page` stayed in `app/review_page.py`. No `studio/` directory. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET `/review` and the review POSTs. |
| UI | Not started. `review_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_rev03_review tests.test_review_compile tests.test_cover_navigation`. 51 tests, OK, 24.841s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 85 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](df4d0ca2-294e-4c7d-86d4-9a1a8c5a3f6b). Read-only, paths only, no test re-run. No Critical or Important findings. One Minor: the GET `/review` dependency cell named `claims.bind.load_claims`. The model imports `load_claims` from `common.store`. That cell now names `common/store.py` `load_claims`. No second read. |

The definition moved to `app/review_model.py`. `app/server.py` imports `_review_view`. `Handler._get` calls it, then `_door_chrome`.

## MIG-24 — extract the Claims GET model

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Claims editor. GET `/claims` shows existing claims, including when no project is open. |
| Baseline | Parent revision `c0b5c5d1b0be4eac02ae45bb54816ba033a659d7`. GET model was `app/server.py` `_claims_model`. The URL stayed in `Handler._get`. `claims_page` was already in `app/claims_page.py`. |
| Extract | `app/claims_model.py` `_claims_model`. Same return value and the same calls, apart from importing `_claims_lookup`, `_claims_repo`, `_door_chrome`, and `_query_value` from `app.server` when it runs. Those four stay because the claim POST routes use them. `_claims_directory` stays for the same reason and is not called by this model. `exist_args_for_path`, `law_passages`, `read_claim_seal`, and `claim_file_relative` are no longer imported by `app/server.py`. The model calls `_door_chrome`, which calls `_sync_open_repo`. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json`. `Handler.do_GET` calls `_sync_open_repo` before the page as well, so a registered id is written twice and the page returns. An unknown id raises `ModelError` before that write. `do_GET` discards the first raise. `/claims` is not behind the open-project redirect. With no open repo, the model still runs. It does not redirect to `/project`, so this GET does not call `ensure_repos_populated` and does not write `product_repos.json`. A missing `product_repos.json` makes `load_repos` return `{"repos": []}` and does not create the file. `_listed_repos` then yields an empty list. With an open repo and an unknown id, the model's call raises before `load_claims`, and `do_GET` calls `_fail`. A registered id, and a query with no repo id while a repo is already open, do not raise. A query with no repo id skips the `open-repo.json` write. A query with no repo id and no open repo uses `Workspace.repo`, which is `root / "product"`. `_get` does not load a workspace catalog before the page. `handle_get` returns before any discover page for `/claims`. `trust_store` reads `keys.json` and does not create it. When `source_id` is set, `_claims_lookup` uses that id only when it names a pack in `curbpack.json`. `resolve_copy_ref` reads the named working copy or published release and does not write `selection.json`. Without `source_id`, `_claims_lookup` loads every pack named in `curbpack.json`. It reads `curbpack.json` when that file is present and does not write it. A missing `curbpack.json` makes the lookup empty and skips `load_claims`. An invalid `curbpack.json`, including JSON that `read_json` rejects, raises before `load_claims`. Claims GET has no catch for that error, so `do_GET` calls `_fail` and the claims page is not rendered. When the claims directory exists, `load_claims` runs before the prefill check. A claim that already has `checks` is only read. A stored claim is rewritten in place only when `check` is a non-empty string, `id` and `requirement_id` are strings, and `validate_claim` accepts the upgraded document. Otherwise the file stays. An unknown `requirement_id` raises `ModelError` after that read, so a rejected prefill can already have rewritten a retired claim. `load_run` reads the latest run result and does not write. It swallows `ModelError`, `OSError`, and `ValueError` and returns `None`. `read_claim_seal` reads a seal or runs `git log` and does not write. `exist_args_for_path` is called only when the prefill path is non-empty, and its return value is discarded. It does not write. `_door_path_fields` reads `curbpack.json` and does not write it. POST `/claims`, `/claims/{id}`, `/claims/{id}/sign`, and `/claims/{id}/retire` stay in `app/server.py`. Those POST routes call `write_claim`, `retire_claim`, or `sign_claim`. The saved/cleared/signed/retired message stayed in `app/server.py`. `claims_page` stayed in `app/claims_page.py`. No `studio/` directory. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET `/claims` and the claim POSTs. |
| UI | Not started. `claims_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_claims_binding_ui tests.test_cover_navigation tests.test_ui_smoke tests.test_review_replace_flow tests.test_m3_claims tests.test_claim_workflow`. 19 tests, OK, 6.298s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 85 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](2aba341e-d842-4460-b114-18fc016d8d82). Read-only, paths only, no test re-run. No Critical or Important findings. Two Minors: `load_repos` returns `{"repos": []}` when `product_repos.json` is missing, and the unknown-id sentence no longer ties `_fail` to the absence of `curbpack.json`. Both copies of that paragraph now say so. No second read. |

The definition moved to `app/claims_model.py`. `app/server.py` imports `_claims_model`. `Handler._get` calls it, then `claims_page`.

## MIG-25 — extract the Claims create POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Claims editor. POST `/claims` creates one new claim and redirects back to the editor. |
| Baseline | Parent revision `4345cfc9c79342343b8d59bb7720735d8c453e6c`. The create branch was inline in `Handler._post`. The URL stayed there. |
| Extract | `app/claims_model.py` `_create_claim`. Same calls, apart from importing `_claims_lookup`, `_claims_directory`, and `_claims_redirect` from `app.server` when it runs. Those three stay because the other claim routes use them. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` redirects to that return value. `build_claim` and `require_requirement_id` are no longer imported by `app/server.py`. `write_claim` stays imported because the edit and sign routes use it. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it before the branch. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_POST` discards the first raise. `/claims` is not behind the open-project redirect, so a closed project still runs the function. It does not redirect to `/project` and does not write `product_repos.json`. A form with no repo id skips the `open-repo.json` write. No repo id and no open repo uses `Workspace.repo`, which is `root / "product"`. With an unknown id, `_claims_repo` raises after that discarded error. The object name is `discover`, which does not start with `requirement `, so `_requirement_editor_for_error` returns empty and `do_POST` calls `_fail`. No claim file is written. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/claims`. `_registered_sources` returns an empty list. `handle_post` returns before any discover route for `/claims`. `trust_store` is evaluated for that same call. It reads `keys.json` and does not create it. `_claims_lookup` uses `source_id` only when that id names a pack in `curbpack.json`. `resolve_copy_ref` only reads and does not write `selection.json`. This function does not write `curbpack.json`. An invalid file raises in `_claims_lookup` before `write_claim` and is not written. Without both `source_id` and `timestamp`, a missing file makes `_claims_lookup` return an empty lookup and does not raise. `require_requirement_id` then raises because the requirement id is not in that lookup. With both fields set, `repo_pack_requirements` raises `ModelError` on the missing file and does not write it. `require_requirement_id` raises before `write_claim` when the requirement id is blank or not in the lookup. Invalid JSON in `args` or `checks` raises `JSONDecodeError` before `write_claim`. That error is not a `ModelError`, so `do_POST` calls `_fail` and the response is the generic error page. An existing `{id}.json` raises before `write_claim`. An id that is not letters, digits, dot, underscore, or hyphen raises in `save_claim` before the file is written. `write_claim` calls `save_claim`, which writes that claim file. `write_json` creates the parent directory when it is missing. It does not write `keys.json` or a run result. `_claims_redirect` does not write. POST `/claims/{id}`, `/claims/{id}/sign`, and `/claims/{id}/retire` stay in `app/server.py`. `claims_page` stayed in `app/claims_page.py`. No `studio/` directory. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/claims`. |
| UI | Not started. `claims_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_claims_binding_ui tests.test_ui_smoke tests.test_review_replace_flow tests.test_m3_claims tests.test_claim_workflow tests.test_cover_navigation`. 19 tests, OK, 6.691s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 87 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](438a96a0-c2d4-44a1-8e47-8f72436606b8) found one Important: the write record said this POST does not call `ensure_catalog` unless both `source_id` and `timestamp` are set. `Handler._post` passes `sources=[]` for every POST. One Minor: a missing `curbpack.json` on the ordinary path raises from `require_requirement_id`. Both copies of the paragraph now say that. [Review](53611274-0764-4e37-8661-f038b9f47260) was the second read. No Critical, Important, or Minor findings. No third read. |

The create branch moved to `app/claims_model.py` `_create_claim`. `app/server.py` imports it. `Handler._post` redirects to the returned URL.

## MIG-26 — extract the Claims edit POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Claims editor. POST `/claims/{id}` rebinds one claim and redirects back to the editor. |
| Baseline | Parent revision `cf11bc94e0506119aab1f0dbc365654e950f8a25`. The edit branch was inline in `Handler._post`. The URL stayed there. |
| Extract | `app/claims_model.py` `_update_claim`. Same calls, apart from importing `_claims_directory` and `_claims_redirect` from `app.server` when it runs. Those two stay because the sign and retire routes use them. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` parses the claim id and redirects to that return value. `rebind_from_fields` and `version_digest` are no longer imported by `app/server.py`. `read_claim` and `write_claim` stay imported because the sign route uses them. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_POST` discards the first raise. This URL is not behind the open-project redirect, so a closed project still runs the function. It does not redirect to `/project` and does not write `product_repos.json`. A form with no repo id skips the `open-repo.json` write. No repo id and no open repo uses `Workspace.repo`, which is `root / "product"`. With an unknown id, `_claims_repo` raises after that discarded error, before `read_claim`. The object name is `discover`, which does not start with `requirement `, so `do_POST` calls `_fail`. No claim file is written. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/claims/{id}`. `_registered_sources` returns an empty list. `handle_post` returns before any discover route for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` and does not create it. This function does not call `_registered_sources`. `_claims_directory` reads `curbpack.json` and does not write it. A missing file raises `ModelError` before `read_claim`. An invalid file raises before `read_claim`. `read_claim` calls `load_claim`. A claim that already has `checks` is only read. A stored claim is rewritten in place only when `check` is a non-empty string, `id` and `requirement_id` are strings, and `validate_claim` accepts the upgraded document. That rewrite happens before `rebind_from_fields`. If rebind then raises, the upgraded file can already have been written. Invalid JSON in `args` or `checks` becomes `ModelError` before `write_claim`. A changed payload drops `signed`. The same bytes keep the seal. `write_claim` then writes that claim file. `write_json` creates the parent directory when it is missing. A missing claim file raises `FileNotFoundError` from `read_json` before `write_claim`. `do_POST` calls `_fail`, and the response is the generic error page. The handler redirects to the returned URL. `_claims_redirect` does not write. `claim_changed` is only a query flag. POST `/claims/{id}/sign` and `/claims/{id}/retire` stay in `app/server.py`. Sign calls `load_or_create_key`, which writes `keys.json` when that name is new. Retire unlinks the claim file. `claims_page` stayed in `app/claims_page.py`. No `studio/` directory. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/claims/{id}`. |
| UI | Not started. `claims_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_claims_binding_ui tests.test_ui_smoke tests.test_review_replace_flow tests.test_m3_claims tests.test_claim_workflow tests.test_cover_navigation`. 19 tests, OK, 6.497s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 88 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](317aff67-3db8-40c9-a686-a3ae3aabd0e6). Read-only, paths only, no test re-run. No Critical or Important findings. One Minor: the catalog sentence said every POST. Both copies now say every POST `/claims/{id}`. No second read. |

The edit branch moved to `app/claims_model.py` `_update_claim`. `app/server.py` imports it. `Handler._post` parses the claim id and redirects to the returned URL.

## MIG-27 — extract the Claims sign POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Claims editor. POST `/claims/{id}/sign` seals one claim and redirects back to the editor. |
| Baseline | Parent revision `ac3ed903fa52c09532bdb74a9284bb2a874dcd86`. The sign branch was inline in `Handler._post`. The URL stayed there. |
| Extract | `app/claims_model.py` `_sign_claim`. Same calls, apart from importing `_claims_directory`, `_claims_redirect`, and `_now` from `app.server` when it runs. Those three stay because other routes use them. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` parses the claim id and redirects to that return value. `read_claim`, `sign_claim`, and `write_claim` are no longer imported by `app/server.py`. `load_or_create_key` stays imported because other handlers use it. `read_claims` stays imported because `_copy_claim_counts` in `app/server.py` still calls it. Nothing calls `_discover_sections`. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_POST` discards the first raise. This URL is not behind the open-project redirect, so a closed project still runs the function. It does not redirect to `/project` and does not write `product_repos.json`. A form with no repo id skips the `open-repo.json` write. No repo id and no open repo uses `Workspace.repo`, which is `root / "product"`. With an unknown id, `_claims_repo` raises after that discarded error, before `read_claim` and before `load_or_create_key`. The object name is `discover`, which does not start with `requirement `, so `do_POST` calls `_fail`. No claim file is written and this function does not create `keys.json`. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/claims/{id}/sign`. `_registered_sources` returns an empty list. `handle_post` returns before any discover route for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. This function does not call `_registered_sources`. `_claims_directory` reads `curbpack.json` and does not write it. A missing file raises `ModelError` before `read_claim` and before `load_or_create_key`. An invalid file raises before both. `read_claim` calls `load_claim`. A claim that already has `checks` is only read. A stored claim is rewritten in place only when `check` is a non-empty string, `id` and `requirement_id` are strings, and `validate_claim` accepts the upgraded document. That rewrite happens before `load_or_create_key`. A missing claim file raises `FileNotFoundError` from `read_json` before `load_or_create_key`, so no new key is written. `load_or_create_key` creates the keys directory when it is missing. An existing name is returned and `keys.json` is not rewritten. A name that is not already stored appends a key and writes `keys.json`. That write happens before `sign_claim`. `sign_claim` only builds the sealed document in memory. `write_claim` then writes that claim file. `write_json` creates the parent directory when it is missing. If `load_or_create_key` has already written a new key and `write_claim` then raises, the key file stays and the seal is not written. The handler redirects to the returned URL. `_claims_redirect` does not write. `claim_changed` is false. POST `/claims/{id}/retire` stays in `app/server.py` and unlinks the claim file. `claims_page` stayed in `app/claims_page.py`. No `studio/` directory. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/claims/{id}/sign`. |
| UI | Not started. `claims_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_claims_binding_ui tests.test_ui_smoke tests.test_review_replace_flow tests.test_m3_claims tests.test_claim_workflow tests.test_cover_navigation`. 19 tests, OK, 6.487s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 87 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](98e4ff4e-f4db-4353-84ad-88e52f52b95a). Read-only, paths only, no test re-run. No Critical or Important findings. One Minor: `read_claims` is not used by another handler. Both copies now say `_copy_claim_counts` still calls it, and nothing calls `_discover_sections`. No second read. |

The sign branch moved to `app/claims_model.py` `_sign_claim`. `app/server.py` imports it. `Handler._post` parses the claim id and redirects to the returned URL.

## MIG-28 — extract the Claims retire POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Claims editor. POST `/claims/{id}/retire` deletes one claim file and redirects back to the editor. |
| Baseline | Parent revision `2b92a131a9d68e76bd9e1e27c7fea65086ff9092`. The retire branch was inline in `Handler._post`. The URL stayed there. |
| Extract | `app/claims_model.py` `_retire_claim`. Same calls, apart from importing `_claims_directory` and `_claims_redirect` from `app.server` when it runs. Those two stay because other claim routes use them. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` parses the claim id and redirects to that return value. `retire_claim` is no longer imported by `app/server.py`. `read_claims` stays imported because `_copy_claim_counts` still calls it. Nothing calls `_discover_sections`. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_POST` discards the first raise. This URL is not behind the open-project redirect, so a closed project still runs the function. It does not redirect to `/project` and does not write `product_repos.json`. A form with no repo id skips the `open-repo.json` write. No repo id and no open repo uses `Workspace.repo`, which is `root / "product"`. With an unknown id, `_claims_repo` raises after that discarded error, before `retire_claim`. The object name is `discover`, which does not start with `requirement `, so `do_POST` calls `_fail`. The claim file is not removed. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/claims/{id}/retire`. `_registered_sources` returns an empty list. `handle_post` returns before any discover route for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. This function does not call `_registered_sources` or `load_or_create_key`. `_claims_directory` reads `curbpack.json` and does not write it. A missing file raises `ModelError` before `retire_claim`. An invalid file raises before `retire_claim`. `retire_claim` unlinks `{id}.json` when that file exists. It does not read the claim, so a retired `{check, args}` document is deleted without being rewritten. A missing claim file raises `ModelError` and is not created. The handler redirects to the returned URL. `_claims_redirect` does not write. `claim_changed` is false. This function does not write `keys.json`, `curbpack.json`, or a run result. `claims_page` stayed in `app/claims_page.py`. No `studio/` directory. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. No domain logic was rewritten. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/claims/{id}/retire`. |
| UI | Not started. `claims_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_claims_binding_ui tests.test_ui_smoke tests.test_review_replace_flow tests.test_m3_claims tests.test_claim_workflow tests.test_cover_navigation`. 19 tests, OK, 6.288s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 86 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](e4cca316-6965-4736-bc58-2bdb7c3ac95a). Read-only, paths only, no test re-run. No Critical or Important findings. One Minor: the retire row named `test_review_coverage.py` as a direct `retire_claim` test. That file asserts `retire_warning`. The row now says so. No second read. |

The retire branch moved to `app/claims_model.py` `_retire_claim`. `app/server.py` imports it. `Handler._post` parses the claim id and redirects to the returned URL.

## MIG-29 — extract the Scaffold POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Scaffold. POST `/scaffold` writes one unfinished stub and redirects to `/scaffold?wrote=1`. |
| Baseline | Parent revision `44f3812042dab390da09400ddd8a9231e3f3f8b4`. The write branch was inline in `Handler._post`. The URL stayed there. GET `/scaffold` calls `scaffold_page()` with no arguments. |
| Extract | `app/scaffold_write.py` `_write_scaffold`. Same two calls: `write_stub(ws.repo, (form.get("path") or [""])[0].strip())`, then the URL `/scaffold?wrote=1`. `Handler._post` redirects to that return value. `write_stub` stays in `scaffold/stub.py` and is no longer imported by `app/server.py`. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. The scaffold form posts `path` and does not post `repo` or `repo_id`. A form with no repo id skips the `open-repo.json` write. When `repo` or `repo_id` is posted and names an already registered id, that writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_POST` discards the first raise. `/scaffold` requires an open project. With no open repo, `do_POST` redirects to `/project` and the function does not run. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. The redirect returns before `_post`, so it does not create a workspace catalog. With an open repo, `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/scaffold` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` before any discover route for `/scaffold`. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. The stub is written under `Workspace.repo`, which is `root / "product"`. The function does not look up the open repo. `prepare_demo` registers `sample-product` at that same directory. A different registered repo is another path, and this write still uses `root / "product"`. A path that starts with `/`, contains a `..` segment, resolves outside that directory, or already exists raises `ModelError` before `mkdir` and before `write_text`. An empty relative path names `Workspace.repo` itself. When that path already exists, `write_stub` raises before writing. The object name is `scaffold`, which does not start with `requirement `, so `do_POST` calls `_fail`. A relative path that passes those checks creates missing parent directories and writes the stub text. It does not write `curbpack.json`, `keys.json`, a claim file, or a run result. GET `/scaffold` and `scaffold_page` stay. The page does not read `?wrote=1`. This extract does not make `app/server.py` a thin dispatcher. The URL and the redirect stayed in `Handler._post`. No Scaffold component directory, agent, or Repair code. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `write_stub` stayed in `scaffold/stub.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/scaffold`. |
| UI | Not started. `scaffold_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_cover_navigation tests.test_ui_smoke tests.test_e2e_annex_vii`. 7 tests, OK, 4.110s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 87 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](78e37056-9685-4288-9be3-9021e04c14a5). Read-only, paths only, no test re-run. No Critical or Important findings. Two Minors: `Workspace.repo` is the same directory `prepare_demo` registers as `sample-product`, and this extract adds no file under `studio/`. Both copies now say so. No second read. |

The write branch moved to `app/scaffold_write.py` `_write_scaffold`. `app/server.py` imports it. `Handler._post` redirects to the returned URL. `app/server.py` is still the dispatcher.

## MIG-30 — extract the Check POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Studio Check. POST `/check` opens the named repository and, when `action` is `check`, writes one dated run result, then redirects. |
| Baseline | Parent revision `af563e6b7a22af2dcfde2d32f1d3f2d3c1348866`. The branch was inline in `Handler._post`. The URL stayed there. |
| Extract | `app/check_model.py` `_run_check`. Same calls, apart from importing `_registered_repo_path` from `app.server` when it runs. That helper stays because other handlers use it. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` redirects to that return value. `new_run_result_path` and `run_and_write` are no longer imported by `app/server.py`. `results_dir` stays imported because the review compile branch uses it. `set_open_repo` stays imported because other handlers use it. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json` once, and the function calls `set_open_repo`, which writes `open-repo.json` again. An unknown id raises `ModelError` before either write. `do_POST` discards the first raise. With no open repo left, `do_POST` then redirects to `/project` and the function does not run. With a repo already open, the function's `set_open_repo` raises again. The object name is `open-repo.json`, which does not start with `requirement `, so `do_POST` calls `_fail`. No run starts. A form with no repo id skips both writes. When a repo is already open, the function returns `/check` and does not run. `/check` requires an open project. A posted registered id is opened by `_sync_open_repo` before that gate, so the function runs. With no open repo and no posted registered id, `do_POST` redirects to `/project` and the function does not run. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. The redirect returns before `_post`, so it does not create a workspace catalog. With an open repo, `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/check` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for `/check`. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. When `repo_id` is set and `action` is `check`, the function reads the registered repo through `_registered_repo_path`. That path is not `Workspace.repo` unless the registered row points there. It reads `curbpack.json` and validates it. A missing file raises `FileNotFoundError` before `new_run_result_path`, after the open-repo write, and `do_POST` calls `_fail`. Invalid JSON raises `ValueError` from `read_json` before validation. A schema-invalid file raises `ModelError` from `validate_curbpack_config`. Both happen before `new_run_result_path`. `do_POST` calls `_fail`. `ModelError` is shown as the exception text. `ValueError` becomes the generic error page. `new_run_result_path` creates the results directory when it is missing and returns a path that does not exist yet. `run_and_write` then runs the repository, and `save_run_result` writes that file. If the run raises after the directory was created, the directory can remain and the new file is not written. Any other action returns `/check?repo=` or `/check` and does not run. This function does not write `curbpack.json`. GET `/check`, `_check_editor_model`, `_check_report`, `_check_message`, and `check_page` stay. This extract does not make `app/server.py` a thin dispatcher. The URL and the redirect stayed in `Handler._post`. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `run_and_write` stayed in `checks/run.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/check`. |
| UI | Not started. `check_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_check_editor tests.test_chk08_studio tests.test_ui_smoke tests.test_sys03_door tests.test_rev03_review tests.test_review_replace_flow`. 62 tests, OK, 38.096s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 88 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](192ecb1f-727d-4908-b68a-0dda64c6d8ea). Read-only, paths only, no test re-run. No Critical or Important findings. One Minor: invalid JSON raises `ValueError` from `read_json` before validation, and that becomes the generic error page. The Extract cell now says so. No second read. |

The check branch moved to `app/check_model.py` `_run_check`. `app/server.py` imports it. `Handler._post` redirects to the returned URL. `app/server.py` is still the dispatcher.

## MIG-31 — extract the Review compile POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Review. POST `/review/compile` assembles one report from a selected run result and redirects to `/review?compiled=1`. |
| Baseline | Parent revision `fc5429c06e13255b932786ac30e417a1b4641060`. The branch was inline in `Handler._post`. The URL stayed there. |
| Extract | `app/review_model.py` `_compile_review`. Same calls, apart from importing `_registered_repo_path`, `_report_sources_for_repo`, `_requested_dated`, and `_sync_open_repo` from `app.server` when it runs. Those four stay because other handlers use them. `_new_dated_json` and `_new_review_report_path` moved with it because nothing else called them. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` redirects to that return value. `compile_report`, `write_report`, and `load_run_result` are no longer imported by `app/server.py`. `results_dir` is no longer imported by `app/server.py`. `reports_dir` stays imported because POST `/review` and POST `/review/sign` use it. The unused `import time` left with `_new_dated_json`. `datetime` stays because `_now` uses it. The function calls `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json` once, and the function writes it again. An unknown id raises `ModelError` before either write. `do_POST` discards the first raise. With no open repo left, `do_POST` redirects to `/project` and the function does not run. With a repo already open, the function raises again. The object name is `open-repo.json`, which does not start with `requirement `, so `do_POST` calls `_fail`. No report is written. A form with no repo id skips both writes. When a repo is already open, the function uses that id. If that second call returns no id, the function raises `ModelError` with object name `review` before any report write. `/review/compile` requires an open project. A posted registered id is opened before the gate, so the function runs. With no open repo and no posted registered id, the redirect returns before `_post` and does not create a workspace catalog. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. With an open repo, `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/review/compile` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call and again inside the function. It reads `keys.json` when that file exists and does not create it. The function reads the registered repo, not `Workspace.repo`, unless that row resolves to `root / "product"`. A missing `curbpack.json` raises `FileNotFoundError` after the open-repo write and before `load_claims`. Invalid JSON raises `ValueError` from `read_json`. A schema-invalid file raises `ModelError` from `validate_curbpack_config`. `do_POST` calls `_fail` for all three. `ModelError` is shown as the exception text. `FileNotFoundError` and `ValueError` become the generic error page. An empty `result`, or a path that is outside the results directory or is not a `run-result_*.json` file, raises `ModelError` before `load_claims` and before the reports directory is created. The object name is `review`. When the claims directory exists, `load_claims` runs before `compile_report`. A claim that already has `checks` is only read. A stored claim is rewritten in place only when `check` is a non-empty string, `id` and `requirement_id` are strings, and `validate_claim` accepts the upgraded document. Otherwise the file stays. If `compile_report` then raises, those claim files can already have been rewritten, and `_new_review_report_path` has not created the reports directory. `_new_dated_json` creates that directory when it is missing and returns a path that does not exist yet. `write_report` then validates the report and writes the file. If that validation raises, the directory can remain and the new file is not written. The function does not write `curbpack.json` or a decision. POST `/review` and POST `/review/sign` stay in `app/server.py`. GET `/review` and `review_page` stay. This extract does not make `app/server.py` a thin dispatcher. The URL and the redirect stayed in `Handler._post`. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `compile_report` and `write_report` stayed in `review/compile.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/review/compile`. |
| UI | Not started. `review_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_ui_smoke tests.test_rev03_review tests.test_review_compile tests.test_review_replace_flow tests.test_review_report_kept tests.test_compile_pdf tests.test_cover_navigation`. 66 tests, OK, 32.476s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 87 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](19ceb015-2b7f-4850-a68f-98982f7eb7be). Read-only, paths only, no test re-run. No Critical or Important findings. One Minor: living order item 22 still said `load_run_result` stays imported by `app/server.py`. That item now says it left in MIG-31. The MIG-22 Extract cell is unchanged. No second read. |

The compile branch moved to `app/review_model.py` `_compile_review`. `app/server.py` imports it. `Handler._post` redirects to the returned URL. `app/server.py` is still the dispatcher.

## MIG-32 — extract the Review decision POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Review. POST `/review` records one decision on a confined report and redirects to `/review?saved=1`. |
| Baseline | Parent revision `501fec755b9544baa10f11c93e74b49a12eef08d`. The branch was inline in `Handler._post`. The URL stayed there. |
| Extract | `app/review_model.py` `_save_review_decision`. Same calls, apart from importing `_confined_review_report_path`, `_registered_repo_path`, and `_sync_open_repo` from `app.server` when it runs. `_confined_review_report_path` stays because POST `/review/sign` uses it. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` redirects to that return value. `save_report_decision` is no longer imported by `app/server.py`. `save_report_signature` stays imported because the sign branch uses it. `reports_dir` stays imported because the sign branch uses it. The function calls `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json` once, and the function writes it again. An unknown id raises `ModelError` before either write. `do_POST` discards the first raise. With no open repo left, `do_POST` redirects to `/project` and the function does not run. With a repo already open, the function raises again. The object name is `open-repo.json`, which does not start with `requirement `, so `do_POST` calls `_fail`. No report is written. A form with no repo id skips both writes. When a repo is already open, the function uses that id. If that second call returns no id, the function raises `ModelError` with object name `review` before any report write. `/review` requires an open project. A posted registered id is opened before the gate, so the function runs. With no open repo and no posted registered id, the redirect returns before `_post` and does not create a workspace catalog. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. With an open repo, `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/review` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. This function does not call `trust_store` or `load_or_create_key`. The function reads the registered repo, not `Workspace.repo`, unless that row resolves to `root / "product"`. A missing `curbpack.json` raises `FileNotFoundError` after the open-repo write and before `save_report_decision`. Invalid JSON raises `ValueError` from `read_json`. A schema-invalid file raises `ModelError` from `validate_curbpack_config`. `do_POST` calls `_fail` for all three. `ModelError` is shown as the exception text. `FileNotFoundError` and `ValueError` become the generic error page. `_confined_review_report_path` stays in `app/server.py` because POST `/review/sign` uses it. It returns an empty string only when the reports directory has no `review-report_*.json` file. A requested path that is outside that directory, or is not such a file, falls through to the newest matching file. An empty return raises `ModelError` with object name `review` before `save_report_decision`. That call does not create the reports directory. `save_report_decision` reads the existing file. A missing file raises `ModelError` before `write_report`. The object name is `review report`. An empty or whitespace decision raises `ModelError` before `write_report`, and the existing file stays, including a signature. A non-empty decision strips the text, drops `signed`, and `write_report` overwrites that same path. It does not create a new dated file, and it does not write `curbpack.json`, `keys.json`, or a claim file. POST `/review/sign` stays in `app/server.py` and calls `load_or_create_key`. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `save_report_decision` stayed in `review/compile.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/review`. |
| UI | Not started. `review_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_ui_smoke tests.test_rev03_review tests.test_review_compile tests.test_review_replace_flow tests.test_review_report_kept tests.test_compile_pdf tests.test_cover_navigation`. 66 tests, OK, 32.280s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 87 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](60e516b6-18de-4b07-8fdd-f58d0a35fb4d). Read-only, paths only, no test re-run. No Critical, Important, or Minor findings. |

The decision branch moved to `app/review_model.py` `_save_review_decision`. `app/server.py` imports it. `Handler._post` redirects to the returned URL. `app/server.py` is still the dispatcher.

## MIG-33 — extract the Review sign POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Review. POST `/review/sign` seals one report and redirects to `/review?signed=1`. |
| Baseline | Parent revision `e6ff1c46c366972c1ee48854e080e61e06c83717`. The branch was inline in `Handler._post`. The URL stayed there. |
| Extract | `app/review_model.py` `_sign_review`. Same calls, apart from importing `_now`, `_registered_repo_path`, and `_sync_open_repo` from `app.server` when it runs. Those three stay because other handlers use them. `_confined_review_report_path` moved into this module because `_save_review_decision` was the only other caller. `_save_review_decision` now calls that local function. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` redirects to that return value. `save_report_signature` and `reports_dir` are no longer imported by `app/server.py`. `load_or_create_key` stays imported because other handlers use it. The function calls `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json` once, and the function writes it again. An unknown id raises `ModelError` before either write. `do_POST` discards the first raise. With no open repo left, `do_POST` redirects to `/project` and the function does not run. `load_or_create_key` does not run. With a repo already open, the function raises again. The object name is `open-repo.json`, which does not start with `requirement `, so `do_POST` calls `_fail`. No report is sealed. A form with no repo id skips both writes. When a repo is already open, the function uses that id. If that second call returns no id, the function raises `ModelError` with object name `review` before `load_or_create_key`. `/review/sign` requires an open project. A posted registered id is opened before the gate, so the function runs. With no open repo and no posted registered id, the redirect returns before `_post` and does not create a workspace catalog. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. With an open repo, `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/review/sign` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. The function reads the registered repo, not `Workspace.repo`, unless that row resolves to `root / "product"`. A missing `curbpack.json` raises `FileNotFoundError` after the open-repo write and before `load_or_create_key`. Invalid JSON raises `ValueError` from `read_json`. A schema-invalid file raises `ModelError` from `validate_curbpack_config`. `do_POST` calls `_fail` for all three. `ModelError` is shown as the exception text. `FileNotFoundError` and `ValueError` become the generic error page. `_confined_review_report_path` moved here because this function and `_save_review_decision` were the only callers. It returns an empty string only when the reports directory has no `review-report_*.json` file. A requested path that is outside that directory, or is not such a file, falls through to the newest matching file. An empty return raises `ModelError` with object name `review` before `load_or_create_key`, so no new key is written. `load_or_create_key` creates the keys directory when it is missing. An existing name is returned and `keys.json` is not rewritten. A name that is not already stored calls `generate_keypair` before `write_json`. When cryptography is missing, that raises `SigningUnavailable` inside `load_or_create_key`, `keys.json` is not written, and `sign_object` is not called. When the name is new and cryptography is present, `keys.json` is written before `save_report_signature`. An existing name is returned before `write_json`. `SigningUnavailable` for that existing name is raised by `_require_signer` inside `sign_object`, after `load_or_create_key` and before `write_report`. `SigningUnavailable` is not a `ModelError`. `do_POST` calls `_fail`, and `_fail` shows that exception text. An empty name is passed through to `load_or_create_key`. `save_report_signature` reads the existing file. A missing file raises `ModelError` with object name `review report` before `write_report`. If a new key was already written, that key file stays and the report is not sealed. `load_report` calls `validate_report` before `sign_report`. A blank `decision` already in the file raises `ModelError` with object name `review report` before `sign_report`. A missing `decision` key reaches `sign_report`, which raises `ModelError` expected `words recorded before review-sign`. A missing `run_result` fails in `validate_run_result` with object name `run result` before `sign_report`. All three happen before `write_report`. An empty name reaches `_require_signer`, which raises `ModelError` with object name `signed` before `write_report`. `sign_report` only builds the sealed document in memory. `write_report` overwrites that same path. It does not create a new dated file. `SigningUnavailable` is not a `ModelError`. `do_POST` calls `_fail`, and `_fail` shows that exception text. That raise is inside `sign_object`, after `load_or_create_key`. The function does not write `curbpack.json` or a claim file. `load_or_create_key` stays imported by `app/server.py` because other handlers use it. `reports_dir` and `save_report_signature` are no longer imported by `app/server.py`. `_now` stays in `app/server.py`. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `save_report_signature` stayed in `review/compile.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/review/sign`. |
| UI | Not started. `review_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_ui_smoke tests.test_rev03_review tests.test_review_compile tests.test_review_replace_flow tests.test_review_report_kept tests.test_compile_pdf tests.test_cover_navigation`. 66 tests, OK, 30.815s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 86 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](a210c5d1-c0d0-4d28-b0a8-790a66c429b3). Read-only, paths only, no test re-run. No Critical or Important findings. Two Minors: a blank stored decision and a missing `run_result` fail in `load_report` before `sign_report`, and a missing cryptography install raises `SigningUnavailable` inside `load_or_create_key` before `keys.json` is written. Both copies now say so. No second read. |

The sign branch moved to `app/review_model.py` `_sign_review`. `app/server.py` imports it. `Handler._post` redirects to the returned URL. `app/server.py` is still the dispatcher.

## MIG-34 — extract the Studio settings POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Studio settings. POST `/studio` saves `curbpack-studio.json` when `action` is `save`, and otherwise redirects without that write. |
| Baseline | Parent revision `54fa0134fc5bbad13a59347007d44400f75f9dfa`. The branch was inline in `Handler._post`. The URL stayed there. |
| Extract | `app/studio_model.py` `_save_studio`. Same calls, apart from importing `_registered_repo_path` and `_sync_open_repo` from `app.server` when it runs. Those two stay because other handlers use them. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` redirects to that return value. `save_studio_config` and `studio_from_form` are no longer imported by `app/server.py`. The function calls `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. When `repo` or `repo_id` names an already registered id, that writes `open-repo.json` once, and the function writes it again. An unknown id raises `ModelError` before either write. `do_POST` discards the first raise. With no open repo left, `do_POST` redirects to `/project` and the function does not run. With a repo already open, the function raises again. The object name is `open-repo.json`, which does not start with `requirement `, so `do_POST` calls `_fail`. No studio file is written. A form with no repo id skips both writes. When a repo is already open, the function uses that id. If that second call returns no id, the function raises `ModelError` with object name `studio` before `studio_from_form`. `/studio` requires an open project. A posted registered id is opened before the gate, so the function runs. With no open repo and no posted registered id, the redirect returns before `_post` and does not create a workspace catalog. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. An existing repo list is returned without that write. With an open repo, `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/studio` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. The function passes `_registered_repo_path` to `save_studio_config`, which writes `curbpack-studio.json` in that registered repo, not `Workspace.repo`, unless that row resolves to `root / "product"`. `action=save` calls `studio_from_form` and then `save_studio_config`. Any other action returns `/studio?repo=` and does not call either. A port that is not an integer, or a temperature that is not a number, raises `ModelError` with object name `curbpack-studio.json` before `write_json`. The same object name is used when `validate_studio_config` rejects the document. `do_POST` calls `_fail` and shows that exception text. `save_studio_config` writes `curbpack-studio.json` in the registered repo through `write_json`. `write_json` creates the parent directory when it is missing, writes a temporary file, and replaces the destination. If that write raises before the replace, the temporary file is removed and an existing `curbpack-studio.json` stays. The function does not write `.env` or `curbpack.json`. `save_studio_config` and `studio_from_form` are no longer imported by `app/server.py`. GET `/studio`, `_studio_model`, `_studio_message`, and `studio_page` stay. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `save_studio_config` and `studio_from_form` stayed in `discovery/studio.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/studio`. |
| UI | Not started. `studio_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_sys03_door tests.test_cover_navigation tests.test_ui_smoke`. 23 tests, OK, 10.128s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 88 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Read-only review of `git diff HEAD` by [Review](7b7ea730-bf2e-4e91-81bb-aba21d317078). No Critical or Important. One Minor applied before the commit: the function does not read the registered repo; it writes `curbpack-studio.json` there. No second read. |

The settings branch moved to `app/studio_model.py` `_save_studio`. `app/server.py` imports it. `Handler._post` redirects to the returned URL. `app/server.py` is still the dispatcher.

## MIG-35 — extract the pack-selection POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Pack selection. POST `/select-pack` writes `selection.json` for a working copy or a published release, then redirects to `/?selected=1`. |
| Baseline | Parent revision `70acc9d8fe4934777a8590062732d2bcd11ffb22`. The branch called `_apply_pack_selection` in `Handler._post`. The URL stayed there. |
| Extract | `app/home_model.py` `_select_pack`. Same calls, apart from importing `_sync_adapter_for_pack` from `app.server` when it runs. That helper stays because the Home GET model and `app/copy_model.py` use it. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` redirects to that return value. `mark_published_selected` is no longer imported by `app/server.py`. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. When the form names an already registered `repo` or `repo_id`, that writes `open-repo.json` once. The function does not write it again. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/select-pack` does not require an open project, so the function still runs. A form with no repo id skips that write. The asserting test posts `kind`, `pack_id`, and `ref` only. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/select-pack` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. A missing `kind`, `pack_id`, or `ref` raises `ModelError` with object name `active pack` before `_sync_adapter_for_pack`. A `pack` value that contains `|` replaces those three fields. A `pack` value with one `|` raises `ValueError` before the adapter sync. That is not a `ModelError`, so `_fail` shows the generic error page. `_sync_adapter_for_pack` stays in `app/server.py` because the Home GET model and `app/copy_model.py` also call it. The function calls it before `mark_selected` or `mark_published_selected`. It reads adapter files through `list_adapters`. When one adapter's `pack_id` matches, `mark_source_adapter` writes `source_adapter.json`. When none match, that file is not written. A later `ModelError` from `mark_selected` or `mark_published_selected` can therefore leave `source_adapter.json` already written. `select_working_copy` only reads the working copy. `select_published_pack` only reads the published release. `mark_selected` writes `selection.json` with kind `working` after that read. `mark_published_selected` writes `selection.json` with kind `published` after that read. Neither writes the working copy, the published release, or `curbpack.json`. `write_json` creates the parent directory when it is missing, writes a temporary file, and replaces the destination. If that write raises before the replace, the temporary file is removed and an existing `selection.json` stays. A kind other than `working` or `published` raises `ModelError` with object name `active pack` after the adapter sync. The object name does not start with `requirement `, so `do_POST` calls `_fail` and shows that exception text. The function returns `/?selected=1`. `mark_published_selected` is no longer imported by `app/server.py`. `mark_selected` stays imported because POST `/requirements/select` uses it. POST `/prepare`, POST `/requirements/source`, and POST `/requirements/start-empty` have no test that posts them, so they are not extracted. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `mark_selected` and `mark_published_selected` stayed in `requirements/workspace.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/select-pack`. |
| UI | Not started. `cover` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_pilot_pack_selection tests.test_cover_navigation tests.test_ui_smoke`. 11 tests, OK, 4.374s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 85 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Read-only review of `git diff HEAD` by [Review](04db84ce-bc90-4c4f-abc7-46b9825de145). No Critical or Important. One Minor applied before the commit: `select_published_pack` reads the published release, not the working copy. No second read. |

The selection branch moved to `app/home_model.py` `_select_pack`. `app/server.py` imports it. `Handler._post` redirects to the returned URL. `app/server.py` is still the dispatcher.

## MIG-36 — extract the curbpack save POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Curbpack save. POST `/requirements/curbpack` opens the posted repository and, when `action` is `save`, writes `curbpack.json`. |
| Baseline | Parent revision `0e0cf36b34141da22dd48b8a09ddb4dbb7ab59eb`. The branch was inline in `Handler._post` and called `_save_curbpack_form`. The URL stayed there. |
| Extract | `app/documents_model.py` `_save_curbpack` and `_save_curbpack_form`. Same calls, apart from importing `_registered_repo_path` from `app.server` when `_save_curbpack` runs. That helper stays because other handlers use it. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` redirects to that return value. `created_curbpack` is no longer imported by `app/server.py`. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. The function then calls `set_open_repo` when `repo` is non-empty. A registered `repo` is therefore written to `open-repo.json` twice. An unknown id raises `ModelError` before either write. `do_POST` discards the first raise. `/requirements/curbpack` does not require an open project, so the function still runs and raises again. The object name is `open-repo.json`, which does not start with `requirement `, so `do_POST` calls `_fail`. No `curbpack.json` is written. A form with neither `repo` nor `repo_id` skips both writes and raises `ModelError` with object name `curbpack.json` before `set_open_repo`. A form that posts `repo_id` and not `repo` can still be written once by `do_POST`, and the function then raises before its own `set_open_repo`. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/requirements/curbpack` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. The save target is the registered repo from `_registered_repo_path`, not `Workspace.repo`, unless that row resolves to `root / "product"`. Any action other than `save` returns `/requirements?repo=` and does not call `_save_curbpack_form`. `action=save` calls it after `set_open_repo`. Search hints that are not JSON raise `ModelError` with object name `curbpack.json` before `write_json`. Empty hints use `created_curbpack()["search_hints"]` in memory. `created_curbpack` does not write a file. An existing `curbpack.json` is read. Invalid JSON there is `ValueError` from `read_json` before `write_json`, so the existing file stays and `_fail` shows the generic error page. When that file is a dict with `requirements` and the form has no exclude list, those requirements are copied into the new document. An exclude list sets `exclude_requirements` and drops `requirements`. `validate_curbpack_config` rejects a bad document with object name `curbpack.json` before `write_json`. `write_json` creates the parent directory when it is missing, writes a temporary file, and replaces `curbpack.json`. If that write raises before the replace, the temporary file is removed and an existing file stays. The function does not write `.env`. `created_curbpack` is no longer imported by `app/server.py`. `set_open_repo` stays imported because other handlers use it. GET `_documents_model` stays. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `set_open_repo` and `created_curbpack` stayed in `discovery/door.py`. `validate_curbpack_config` stayed in `common/validate.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/requirements/curbpack`. |
| UI | Not started. `documents_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_sys03_door`. 17 tests, OK, 7.940s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 86 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Read-only review of `git diff HEAD` by [Review](d1322d53-3810-4d8c-8cc8-fbe551115717). No Critical or Important. One Minor applied before the commit: a form with no `repo` can still write `open-repo.json` once when it posts a registered `repo_id`. No second read. |

The save branch moved to `app/documents_model.py` `_save_curbpack`. `app/server.py` imports it. `Handler._post` redirects to the returned URL. `app/server.py` is still the dispatcher.

## MIG-37 — extract the pack-document POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Pack document. POST `/requirements/documents` updates an existing `pack.json` when `action` is `update`, and otherwise adds a pack and rewrites `curbpack.json`. |
| Baseline | Parent revision `18726cc11993f288b9208964f794fda8803f97bf`. The branch was inline in `Handler._post`. The URL stayed there. |
| Extract | `app/documents_model.py` `_save_pack_document`, `_add_pack_to_repo`, and `_update_pack_info`. Same calls, apart from importing `_adapter_for_url`, `_registered_repo_path`, `_locate_repo_pack`, and `_write_curbpack` from `app.server` when they run. Those stay because other handlers, or `tests/test_sys03_door.py`, use them. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` redirects to that return value. `make_document_id` is no longer imported by `app/server.py`. The function does not call `_sync_open_repo` or `set_open_repo`. `Handler.do_POST` calls `_sync_open_repo` once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. The function does not write it again. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/requirements/documents` does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that write. An empty `repo` raises `ModelError` with object name `pack` before either pack function. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/requirements/documents` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. The pack directory is under the registered repo from `_registered_repo_path`, not `Workspace.repo`, unless that row resolves to `root / "product"`. `action=update` calls `_update_pack_info` and returns `/requirements?repo=&updated=1`. Any other action calls `_add_pack_to_repo` and returns `/requirements?repo=&added=1`. Add reads `curbpack.json` first. A missing file raises `ModelError` with object name `curbpack.json` before `mkdir`. Invalid JSON is `ValueError` from `read_json` before `mkdir`, and `_fail` shows the generic error page. `validate_curbpack_config` rejects a bad document before `mkdir`. An adapter that does not match the URL raises `ModelError` with object name `pack` before `mkdir`. An existing `pack.json` raises before `mkdir`. `validate_pack` runs before `mkdir`. The function then creates the pack directory, writes `pack.json`, and calls `_write_curbpack`. `_write_curbpack` stays in `app/server.py` because `tests/test_sys03_door.py` imports it. It rewrites `curbpack.json` in that repo, keeping the existing path and hint fields and replacing `packs`. If `pack.json` is written and `_write_curbpack` then raises before its replace, the new `pack.json` stays and the previous `curbpack.json` stays. Update writes the existing `pack.json` only. It does not write `curbpack.json`. A pack that is not named in `curbpack.json` raises before that write. `manual` clears the URL. Another adapter that does not match the URL raises before the write. `write_json` creates the parent directory when it is missing, writes a temporary file, and replaces the destination. If that write raises before the replace, the temporary file is removed and an existing file stays. Neither path writes `.env`. `make_document_id` is no longer imported by `app/server.py`. GET `_documents_model` stays. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `_write_curbpack` stayed in `app/server.py` because a test imports it. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/requirements/documents`. |
| UI | Not started. `documents_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_sys03_door tests.test_requirements_catalog tests.test_requirements_ui`. 24 tests, OK, 12.200s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 87 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Read-only review of `git diff HEAD` by [Review](66772e6c-bd68-43e4-9b06-08abf502a6a2). No Critical, Important, or Minor. |

The document branch moved to `app/documents_model.py` `_save_pack_document`. `app/server.py` imports it. `Handler._post` redirects to the returned URL. `app/server.py` is still the dispatcher.

## MIG-38 — extract the catalog section POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Pack section. POST `/requirements/catalog` adds a section on the loaded Pack. |
| Baseline | Parent revision `13a669f7eb9e012a833a8abaafe6f6ef4d3e62cb`. The branch was inline in `Handler._post` and called `_add_pack_section`. The URL stayed there. |
| Extract | `app/catalog_model.py` `_add_catalog_section` and `_add_pack_section`. Same calls, apart from importing `_adapter_for_url` and `_locate_repo_pack` from `app.server` when `_add_pack_section` runs. Those two stay because other handlers use them. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` redirects to that return value. `find_document`, `add_section`, `save_catalog`, and `make_id` are no longer imported by `app/server.py`. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. The function does not write it again. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/requirements/catalog` does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/requirements/catalog` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. The function calls `_add_pack_section`. An empty section id, an unknown pack, a missing adapter, or a section that cannot be extracted raises `ModelError`. An empty section id raises `ModelError` with object name `pack` before `_locate_repo_pack`. `_locate_repo_pack` reads the registered repo, not `Workspace.repo`, unless that row resolves to `root / "product"`. An unknown repo id raises `ModelError` with object name `pack`. Invalid JSON in `curbpack.json` is `ValueError` from `read_json`, and `_fail` shows the generic error page. `validate_curbpack_config` rejects a bad document with object name `curbpack.json` before the pack lookup returns. A missing pack, a missing adapter, or a section that cannot be extracted raises `ModelError` with object name `pack`. A successful call writes Pack `sections` on `pack.json`. `find_document`, `add_section`, `save_catalog`, and `make_id` are no longer imported by `app/server.py`. `_registered_sources` returns an empty list. `make_id` stays imported by `app/catalog_model.py` because the GET model also uses it. `_locate_repo_pack` and `_adapter_for_url` stay in `app/server.py`. GET `_catalog_model` stays. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. Add Section now goes through the loaded Pack. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/requirements/catalog`. |
| UI | Not started. `catalog_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_catalog tests.test_requirements_ui tests.test_cover_navigation`. 11 tests, OK, 6.012s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 88 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Read-only review of `git diff HEAD` by [Review](6e0368be-1f1d-47f6-9f89-d933f865d9e6). One Important: `_add_pack_section` writes Pack `sections` only after the section, pack, and adapter checks. That sentence was corrected. The same review read the correction. No remaining Critical, Important, or Minor. |

The section branch moved to `app/catalog_model.py` `_add_catalog_section`. `app/server.py` imports it. `Handler._post` redirects to the returned URL. `app/server.py` is still the dispatcher.

## MIG-39 — extract the working-copy select POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Working-copy select. POST `/requirements/select` remembers the adapter and a dated working copy, then redirects. |
| Baseline | Parent revision `2803bfdc54a5a21f2f7a6f687811436ebbdffe8c`. The branch was inline in `Handler._post`. The URL stayed there. |
| Extract | `app/copy_model.py` `_select_working_copy`. Same calls, apart from importing `_load_adapter` from `app.server` when it runs. That helper stays because other handlers use it. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` redirects to that return value. `mark_selected` is no longer imported by `app/server.py`. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. The function does not write it again. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/requirements/select` does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/requirements/select` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. An empty `adapter_id` uses `selected_source_adapter`, which reads `source_adapter.json` when that file exists and does not create it. A missing file uses `cra`. `_load_adapter` reads that adapter. An unknown id raises `ModelError` with object name `source` before either write. An empty timestamp raises `ModelError` whose object name is the adapter id, before either write. That name does not start with `requirement `, so `do_POST` calls `_fail` and shows the exception text. `mark_source_adapter` then writes `source_adapter.json`. `mark_selected` calls `select_working_copy`, which only reads the copy. A timestamp that is not a single directory name, a missing directory, a missing `pack.json`, or a pack id that does not match raises `ModelError` with object name `working copy` before `selection.json` is written. `source_adapter.json` can already have been written. A successful call writes `selection.json` with kind `working` and does not write the copy, `curbpack.json`, or a Requirement. `write_json` creates the parent directory when it is missing, writes a temporary file, and replaces the destination. If that write raises before the replace, the temporary file is removed and an existing file stays. `next=edit` returns `/requirements/copy`. `next=publish` returns `/requirements/publish`. Any other value returns `/requirements?selected=1`. `mark_selected` is no longer imported by `app/server.py`. `mark_source_adapter`, `selected_source_adapter`, and `_load_adapter` stay because other handlers use them. GET `_copy_model` stays. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `mark_selected`, `mark_source_adapter`, and `selected_source_adapter` stayed in `requirements/workspace.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/requirements/select`. |
| UI | Not started. `copy_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_ui tests.test_cover_navigation tests.test_pilot_pack_selection`. 14 tests, OK, 6.526s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 88 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Read-only review of `git diff HEAD` by [Review](f08ee0cd-b061-4824-8719-fd1746573702). No Critical, Important, or Minor. |

The select branch moved to `app/copy_model.py` `_select_working_copy`. `app/server.py` imports it. `Handler._post` redirects to the returned URL. `app/server.py` is still the dispatcher.

## MIG-40 — extract the extract POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Extract. POST `/requirements/extract` checks that the section is ready and in scope, starts an extract job, and redirects to `/requirements`. With `document_id` that is the sections page. Without `document_id` it is the Pack Sources page. |
| Baseline | Parent revision `05c15160a3aec1fb908328cddfb296b6acc1b295`. The branch was inline in `Handler._post`. The URL stayed there. |
| Extract | `app/extract_start.py` `_start_extract` and `_pack_for_adapter`. Same calls, apart from importing `_load_adapter` and `_locate_repo_pack` from `app.server` when `_start_extract` runs. Those two stay because other handlers use them. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` redirects to that return value. `draft_pack` and `start_extract_job` are no longer imported by `app/server.py`. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. The function does not write it again. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/requirements/extract` does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/requirements/extract` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. An empty `adapter_id` uses `selected_source_adapter`. `_load_adapter` reads the adapter. An unknown id raises `ModelError` with object name `source` before `mark_source_adapter`. `mark_source_adapter` then writes `source_adapter.json` before the section checks. An empty section id, or a section that is not ready and in scope, raises `ModelError` whose object name is the adapter id. `source_adapter.json` can already have been written. No job file is written. When `document_id` is set, `_locate_repo_pack` reads the registered repo, not `Workspace.repo`, unless that row resolves to `root / "product"`. An unknown repo raises `ModelError` with object name `pack` after the adapter write and before the job. A missing pack leaves the destination empty and the job still starts. `start_extract_job` creates the jobs directory, writes the job file, and starts a daemon thread. The redirect returns after that start. The thread can later write a working copy. `document_id`, `job_id`, and `adapter_id` are placed in the redirect without quoting. `repo` is quoted. `_pack_for_adapter` moved because nothing else called it. `draft_pack` and `start_extract_job` are no longer imported by `app/server.py`. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `start_extract_job` stayed in `requirements/jobs.py`. `draft_pack` stayed in `requirements/extract/pipeline.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/requirements/extract`. |
| UI | Not started. The sections page is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_ui tests.test_requirements_jobs`. 11 tests, OK, 3.920s. Exit code 0. Then `make test`: **Summary: 418 PASS, 0 FAIL**, exit code 0, about 87 seconds. No skip summary was printed. This run did not execute `make cicd`, `make package`, `make package-studio`, `make package-curbcheck`, or `tests/cs/`. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Read-only review of `git diff HEAD` by [Review](291c1214-e27b-4241-ba42-6cb1a5e5b0a8). No Critical or Important. One Minor applied before the commit: with `document_id` the redirect is the sections page, and without it the Pack Sources page. No second read. |

The extract branch moved to `app/extract_start.py` `_start_extract`. `app/server.py` imports it. `Handler._post` redirects to the returned URL. `app/server.py` is still the dispatcher.

## MIG-41 — extract the seal POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher. This extract does not rebuild Publish.

| Field | Record |
| --- | --- |
| Identifier | Seal. POST `/requirements/seal` seals the selected working copy and redirects to `/requirements/publish?sealed=1`. |
| Baseline | Parent revision `e4777d132d4d72724d2748ff683cdd2438b204b5`. The branch called `_seal_selected` in `Handler._post`. The URL stayed there. |
| Extract | `app/publication_model.py` `_seal_selected`. Same calls, apart from importing `_active_adapter` and `_now` from `app.server` when it runs. Those two stay because other handlers use them. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` redirects to that return value. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. The function does not write it again. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/requirements/seal` does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/requirements/seal` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. The function does not call `trust_store`. No selected copy raises `ModelError` with object name `working copy` before `load_or_create_key`. `load_or_create_key` creates the keys directory. An existing name does not rewrite `keys.json`. A new name calls `generate_keypair` before `write_json`. If cryptography is missing and the name is new, `generate_keypair` raises `SigningUnavailable` before `keys.json` and before `pack.json`. An existing name does not rewrite `keys.json`. `seal_pack_directory` then writes `pack.json` with an empty signature. If cryptography is missing, `signed_block` raises `SigningUnavailable` before the second write, and that pending `pack.json` remains. When signing is available, the function writes `pack.json` a second time with the seal. If that second write raises before its replace, the pending `pack.json` can remain. The function does not write a new dated copy or `curbpack.json`. It returns `/requirements/publish?sealed=1`. `seal_pack_directory` stays imported by `app/server.py` because the demo POST `/seal-pack` uses it. `load_or_create_key` and `_now` stay because other handlers use them. GET `_publication_model` stays. POST `/requirements/publish` stays. This extract does not rebuild Publish. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `seal_pack_directory` stayed in `requirements/editing.py`. `load_or_create_key` stayed in `common/keystore.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/requirements/seal`. |
| UI | Not started. `publication_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_ui tests.test_requirements_publish`. 16 tests, OK, 3.808s. Exit code 0. `make test` 418 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Read-only review of `git diff HEAD` by [Review](3d606257-382d-46da-81d3-3fa68b097985). One Important: a missing cryptography install writes the pending `pack.json` for an existing name before `signed_block` raises. Corrected in the living row and the Extract cell. The same reviewer re-read that sentence and found no remaining Critical, Important, or Minor. No third round. |

The seal branch moved to `app/publication_model.py` `_seal_selected`. `app/server.py` imports it. `Handler._post` redirects to the returned URL. `app/server.py` is still the dispatcher. Publish was not rebuilt.

## MIG-42 — extract the legacy Publish POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher. This extract does not rebuild Publish.

| Field | Record |
| --- | --- |
| Identifier | Publish. POST `/requirements/publish` publishes the selected sealed working copy and redirects to `/requirements?published=1`. |
| Baseline | Parent revision `96f073389579c1e313ceb3e7eaf2f2df33307b60`. The branch called `_publish_selected` in `Handler._post`. The URL stayed there. |
| Extract | `app/publication_model.py` `_publish_selected`. Same calls, apart from importing `_active_adapter` from `app.server` when it runs. That helper stays because other handlers use it. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` redirects to that return value. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. The function does not write it again. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/requirements/publish` does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/requirements/publish` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that call and again inside the function before `publish_pack`. Both calls read `keys.json` when that file exists. Neither creates it. No selected copy raises `ModelError` with object name `working copy` before the function's `trust_store` and before any published directory. `publish_pack` calls `_require_publishable` before it checks the destination. A version mismatch, no requirements, a requirement whose signature does not verify, or a seal that does not verify raises `ModelError` before the temp directory. The working copy is not rewritten. An existing `published/<pack-id>/<version>` raises `ModelError` before the temp directory. Success copies each JSON file from the working copy into `root/.publish-tmp-*`, checks that copy, creates `published/<pack-id>/`, and renames the temp there. The working copy and `curbpack.json` are not written. An exception after the temp exists removes the temp and re-raises. A failed rename removes the temp and raises `ModelError`. The function returns `/requirements?published=1`. `publish_pack` is no longer imported by `app/server.py`. This extract does not rebuild Publish. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `publish_pack` stayed in `requirements/workspace.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/requirements/publish`. |
| UI | Not started. `publication_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_ui tests.test_requirements_publish`. 16 tests, OK, 3.868s. Exit code 0. `make test` 418 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Read-only review of `git diff HEAD` by [Review](f38635c4-fbf3-4265-bd40-d64cfd4cba0b). No Critical, Important, or Minor. |

The publish branch moved to `app/publication_model.py` `_publish_selected`. `app/server.py` imports it. `Handler._post` redirects to the returned URL. `app/server.py` is still the dispatcher. Publish was not rebuilt.

## MIG-43 — extract the discover repository POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Discover repository. POST `/discover/repos` adds a product repository, opens it, and redirects to `next` or `/discover?added=1`. |
| Baseline | Parent revision `b8f62b66cd6bcbd309132757b891af8f5ee22deb`. The branch was inline in `Handler._post`. The URL stayed there. |
| Extract | `app/discover_model.py` `_add_discover_repo`. Same calls, apart from importing `_safe_local_next` from `app.server` when it runs. That helper stays because another handler uses it. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` redirects to that return value. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once before `add_repo`. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. The function calls `set_open_repo` when the new row has an id, so that posted id is written again as the new id. A form with neither `repo` nor `repo_id` skips the first write. `/discover/repos` does not require an open project, so the function still runs when no repo is open. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/discover/repos` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that same call. It reads `keys.json` when that file exists and does not create it. `add_repo` raises `ModelError` for an empty name, an empty path, an existing id, or a path that is not a directory. Those raises happen before `save_repos`, so `product_repos.json` is not written. `save_repos` then writes `product_repos.json`. `set_open_repo` then writes `open-repo.json` when the new id is non-empty. `_safe_local_next` keeps a same-origin relative path. A `next` value that does not start with `/`, starts with `//`, or contains a backslash or a newline is discarded, and the function returns `/discover?added=1`. A kept `next` that does not already contain `try_repo=` gains `try_repo=` and the quoted new id when that id is non-empty. The function does not write `curbpack.json`. `load_repos`, `add_repo`, `save_repos`, and `set_open_repo` stay imported by `app/server.py` because other handlers use them. `_safe_local_next` stays because another handler uses it. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `add_repo` and `save_repos` stayed in `discovery/repos.py`. `set_open_repo` stayed in `discovery/door.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/discover/repos`. |
| UI | Not started. `discover_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_discover_claims_ui tests.test_claims_binding_ui tests.test_try_discovery_ui`. 13 tests, OK, 4.768s. Exit code 0. `make test` 418 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Read-only review of `git diff HEAD` by [Review](54d1057a-6ea2-49f6-a035-659db977a6eb). No Critical, Important, or Minor. |

The repository branch moved to `app/discover_model.py` `_add_discover_repo`. `app/server.py` imports it. `Handler._post` redirects to the returned URL. `app/server.py` is still the dispatcher.

## MIG-44 — extract the discover run POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Discover run. POST `/discover/run` starts a discover job and redirects to `/discover?job=` plus the job id. A form `pack_id` discovers that pack. Otherwise the form `source_id` and `timestamp` select the copy. |
| Baseline | Parent revision `3bba38b7f83d48c5b37898d1a2f10f687c0337e8`. `_start_discover` and `_start_pack_discover` were in `app/server.py`. The URL stayed in `Handler._post`. |
| Extract | `app/discover_model.py` `_start_discover` and `_start_pack_discover`. Same calls. A leftover `source_id` starts pack Discover only when that id is named in `curbpack.json`. The function still returns the job id. `Handler._post` still redirects to `/discover?job=` plus that id. The function does not call `_sync_open_repo` or `set_open_repo`. `Handler.do_POST` calls `_sync_open_repo` once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/discover/run` requires an open project. With no open repo, and no registered id in the form, `do_POST` redirects to `/project` and the function does not run. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. A registered posted id opens the project before that gate, so the function still runs. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/discover/run` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that call and reads `keys.json` when the file exists. It does not create it. A non-empty `pack_id` uses `_start_pack_discover`. An unknown repo raises `ModelError` before `curbpack.json` is read and before a job file. Invalid `curbpack.json` raises before the pack-membership check. A pack id that is not in that file raises before `repo_pack_requirements` and before a job file. A non-digit `assess_limit` raises before `start_discover_job`. A limit outside 0 to 20 raises inside `start_discover_job` before `jobs` is created. A leftover `source_id` with no `pack_id` is used only when that id is named in `curbpack.json`. An unknown source, a source with no pack id, or an empty timestamp raises before `resolve_copy_ref`. `resolve_copy_ref` only reads the named copy. A missing copy raises before `curbpack.json` is read and before a job file. `start_discover_job` creates `jobs` if needed and writes a running job file. It then calls `set_repo_status`, which rewrites `product_repos.json` with `last_status` `running`, and only then starts the daemon thread. The redirect returns after that start. The thread can later update the job and rewrite `product_repos.json` to `done`, `aborted`, or `failed`. The function returns the job id. The handler redirects to `/discover?job=` plus that id. The function does not write `curbpack.json` or the working copy. `CURBPACK_COPY` and `start_discover_job` are no longer imported by `app/server.py`. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `start_discover_job` stayed in `discovery/jobs.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/discover/run`. |
| UI | Not started. `discover_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_sys03_door tests.test_discover_claims_ui tests.test_claims_binding_ui tests.test_try_discovery_ui`. 30 tests, OK, 12.734s. Exit code 0. `make test` 418 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Read-only review of `git diff HEAD` by [Review](86c7aabb-32ff-486d-9c72-432e7b1ded67). One Important: `start_discover_job` rewrites `product_repos.json` through `set_repo_status` after the running job file and before the daemon thread. Corrected in the living row, the Extract cell, and order item 44. The same reviewer re-read those sentences and found no remaining Critical, Important, or Minor. No third round. |

The run functions moved to `app/discover_model.py`. `app/server.py` imports `_start_discover`. `Handler._post` redirects to `/discover?job=` plus the returned id. `app/server.py` is still the dispatcher.

## MIG-45 — extract the requirement sign POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Requirement sign. POST `/requirements/requirement/{id}/sign` signs the requirement and redirects to the editor with `signed=1`. |
| Baseline | Parent revision `86c3020797feedfdbd64d36f8025151927abd3b7`. `_sign_requirement` was in `app/server.py`. The path parse and the redirect stayed in `Handler._post`. |
| Extract | `app/requirement_editor.py` `_sign_requirement`. Same calls, apart from importing `_now`, `_open_requirement`, and `_pack_query` from `app.server` when it runs. Those three stay because other handlers use them. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` still parses the requirement id and redirects to that return value. The path parse stays in `Handler._post`. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/requirements/requirement/{id}/sign` does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every sign POST that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that call and reads `keys.json` when the file exists. It does not create it. No selected requirement, and a `pack` that is not in `curbpack.json`, raise `ModelError` before `load_or_create_key`. `load_or_create_key` creates the keys directory. An existing name does not rewrite `keys.json`. A new name calls `generate_keypair` before `write_json`. If cryptography is missing and the name is new, `generate_keypair` raises `SigningUnavailable` before `keys.json` and before the requirement file. An existing name does not rewrite `keys.json`. If cryptography is missing, `signed_block` then raises `SigningUnavailable` before the requirement file. When signing is available, an empty name raises `ModelError` in `signed_block` before the requirement file. A new empty name can already have written `keys.json`. A requirement with `origin` uses `approve_working_copy`. A requirement without `origin` uses `publish_requirement`. Both return a dict and do not write a file. `save_working_requirement` then refuses a published directory, and refuses a digest that is not the digest read before this save, before it writes `<requirement-id>.json`. If that write raises before its replace, the previous requirement file stays. The function does not write `pack.json` or `curbpack.json`. It returns `/requirements/requirement/{id}?signed=1`, with the pack query before `signed=1` when `_pack_query` returns text. The requirement id in that URL is not quoted. `_open_requirement` and `_pack_query` stay in `app/server.py` because other handlers use them. `approve_working_copy` and `save_working_requirement` are no longer imported by `app/server.py`. `publish_requirement` stays imported because the demo POST `/publish` uses it. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `approve_working_copy`, `publish_requirement`, and `save_working_requirement` stayed in `requirements/editing.py`. `load_or_create_key` stayed in `common/keystore.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves the sign POST. |
| UI | Not started. `editor_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_ui tests.test_requirement_field_errors`. 7 tests, OK, 3.924s. Exit code 0. `make test` 418 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Read-only review of `git diff HEAD` by [Review](f5ee3fee-db9e-4d21-959a-6aed71dbb807). No Critical, Important, or Minor. |

The sign function moved to `app/requirement_editor.py`. `app/server.py` imports it. `Handler._post` parses the requirement id and redirects to the returned URL. `app/server.py` is still the dispatcher.

## MIG-46 — extract the try-discovery POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Try-discovery. POST `/requirements/requirement/{id}/try-discovery` starts a discovery test run and redirects to the editor with `try_job=` plus the job id. |
| Baseline | Parent revision `dffdf549790f8030f50ffb65781ecba5d33e0252`. `_run_try_discovery` and `_pack_id_for_requirement` were in `app/server.py`. The path parse and the redirect stayed in `Handler._post`. |
| Extract | `app/requirement_editor.py` `_run_try_discovery` and `_pack_id_for_requirement`. Same calls, apart from importing `_open_requirement` and `_pack_query` from `app.server` when the POST runs. Those two stay because other handlers use them. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` still parses the requirement id and redirects to that return value. The path parse stays in `Handler._post`. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. This path does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every try-discovery POST that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that call and reads `keys.json` when the file exists. It does not create it. No selected requirement raises `ModelError` before `load_repos`. An unknown `repo_id` raises `ModelError` before `curbpack.json` is read and before a job file. A non-digit `assess_limit`, or a limit above 20, raises `ModelError` before `start_try_job`. A missing `curbpack.json` leaves the hunt hints empty. Invalid JSON in that file raises `ValueError` before a job file. `start_try_job` refuses an empty requirement id, an empty repo id, a limit outside 0 to 20, or a repo path that is not a directory before it creates `jobs`. It then writes a running job file and starts a daemon thread. The redirect returns after that start. The thread can later update the job and write a try result. It does not rewrite `product_repos.json`. The function does not write `curbpack.json` or the requirement file. It returns the editor URL with `try_job=` and the job id. The requirement id and the job id in that URL are not quoted. `_pack_id_for_requirement` moved with this function because nothing else called it. `_open_requirement` and `_pack_query` stay in `app/server.py`. `start_try_job` is no longer imported by `app/server.py`. `read_try_job` stays imported because the job poll uses it. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `start_try_job` stayed in `discovery/try_run.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves the try-discovery POST. |
| UI | Not started. `editor_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_try_discovery_ui tests.test_requirements_ui`. 7 tests, OK, 4.853s. Exit code 0. `make test` 418 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Read-only review of `git diff HEAD` by [Review](d7cc0550-2b66-4fa9-a24f-c3a9f4a584e9). No Critical, Important, or Minor. |

The try-discovery POST moved to `app/requirement_editor.py`. `app/server.py` imports `_run_try_discovery`. `Handler._post` parses the requirement id and redirects to the returned URL. `app/server.py` is still the dispatcher.

## MIG-47 — move the requirement save redirect

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Requirement save. POST `/requirements/requirement/{id}` saves the form and redirects to the editor with `saved=1`. |
| Baseline | Parent revision `b5e26360a7699df17d65048b66640c503304bb8b`. `_save_requirement_form` was already in `app/requirement_editor.py`. The path parse and the `saved=1` redirect stayed in `Handler._post`. |
| Extract | The function now returns the URL that the branch passed to `self._redirect`. It imports `_pack_query` from `app.server` when it runs. That helper stays because other handlers use it. `Handler._post` still parses the requirement id and redirects to the returned URL. The path parse stays in `Handler._post`. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. This path does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every save POST that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that call and reads `keys.json` when the file exists. It does not create it. No selected requirement raises `ModelError` before `apply_edits` and before the requirement file. `apply_edits` does not write a file. `save_working_requirement` refuses a published directory, and refuses a digest that is not the digest read before this save, before it writes `<requirement-id>.json`. The function does not write `pack.json` or `curbpack.json`. It returns `/requirements/requirement/{id}?saved=1`, with the pack query before `saved=1` when `_pack_query` returns text. The requirement id in that URL is not quoted. `_open_requirement` and `_pack_query` stay in `app/server.py`. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `apply_edits` and `save_working_requirement` stayed in `requirements/editing.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves the save POST. |
| UI | Not started. `editor_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_ui tests.test_requirement_field_errors`. 7 tests, OK, 4.262s. Exit code 0. `make test` 418 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Read-only review of `git diff HEAD` by [Review](3825766b-2548-4f26-9d33-19dc5db4e55c). No Critical, Important, or Minor. |

The save function returns the redirect. `Handler._post` parses the requirement id and redirects to that URL. `app/server.py` is still the dispatcher.

## MIG-48 — extract the source-details GET

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Source details. GET `/requirements/inspect` shows one adapter. An empty `adapter` is HTTP 400. |
| Baseline | Parent revision `f598eac33ed38ca280dda1060d1d90b92ffc4fa2`. `_inspect_model` was in `app/server.py`. No test entered this URL. |
| Test | `tests/test_requirements_inspect.py` was added before the move. It GETs `adapter=cra` with no open project and asserts `<h1>Source details</h1>`, `<code>cra</code>`, and `<code>VII</code>`, and that the page is not the project list. A missing adapter is HTTP 400 and the body contains `source: field adapter: expected an adapter id`. |
| Extract | `app/inspect_model.py` `_inspect_model` and `_adapter_from_query`. Same calls, apart from importing `_load_adapter` from `app.server` when the query is read. That helper stays because other handlers use it. `Handler._get` still calls `source_page` with the returned model. The function does not call `_sync_open_repo`. `Handler.do_GET` calls it once before `_get`. A registered `repo` or `repo_id` writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_GET` discards the raise. `/requirements/inspect` does not require an open project, so the function still runs. A query with neither `repo` nor `repo_id` skips that write. `Handler._get` passes `sources=[]` before the path branch. `_registered_sources` returns an empty list. An empty `adapter` raises `ModelError` with object name `source` before `_load_adapter`, so the empty-id default inside `_load_adapter` is not used. The handler sends that as HTTP 400. An unknown adapter raises `ModelError` in `_load_adapter` before `stage00`. The model then reads the adapter. A `section` that is ready and in scope also calls `section_provisions`. The model does not write `pack.json`, `curbpack.json`, or a requirement. `_adapter_from_query` moved with the model because nothing else called it. `_load_adapter` stays in `app/server.py`. `stage00` and `section_provisions` are no longer imported by `app/server.py`. `source_page` stays in `requirements/ui/pages.py`. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `stage00` and `section_provisions` stayed in `requirements/extract/adapter.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET `/requirements/inspect`. |
| UI | Not started. `source_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_inspect`. 1 test, OK, 0.517s. Exit code 0. `make test` 419 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Read-only review of `git diff HEAD` by [Review](0151d8a5-9789-4652-ab77-6b9ac3b980c9). One Important was raised against the living order list, then withdrawn: no `| Extract |` cell says the inspect page later moved. No remaining Critical, Important, or Minor. |

The source-details model moved to `app/inspect_model.py`. `app/server.py` imports `_inspect_model`. `Handler._get` still renders `source_page`. `app/server.py` is still the dispatcher.

## MIG-49 — extract the prepare POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Prepare. POST `/prepare` builds the sample workspace and redirects to `/?prepared=1`. A workspace that already has the demo pack or `product/curbpack.json` is refused. |
| Baseline | Parent revision `edfcff6cc4df81a1f84fac0dc04adec7adf87e29`. The branch called `prepare_demo` in `Handler._post`. No test posted this URL. |
| Test | `tests/test_prepare_post.py` was added before the move. It posts `/prepare` on an empty workspace, asserts the redirect is `/?prepared=1`, asserts the home page says `Sample workspace prepared.`, asserts `product/curbpack.json` exists, and asserts a second post is HTTP 400 and contains `an empty workspace`. |
| Extract | `app/prepare_post.py` `_prepare_workspace`. It calls `prepare_demo(ws.root)` and returns `/?prepared=1`. `Handler._post` redirects to that return value. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once before `prepare_demo`. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/prepare` does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that first write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/prepare` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that call and reads `keys.json` when the file exists. It does not create it. `prepare_demo` raises `ModelError` before any of its writes when `packs/cra-baseline/CRA-ANNEX-VII-RISK.json` or `product/curbpack.json` already exists. On an empty workspace it writes `packs/cra-baseline/pack.json` and `packs/cra-baseline/CRA-ANNEX-VII-RISK.json`, writes `product/curbpack.json`, writes that same pack and requirement under `product/curbpack/packs/cra-baseline/<version>`, writes the sample product files, runs `git init`, `git add`, and one commit in `product`, writes `product_repos.json`, and writes `open-repo.json` for `sample-product`. It returns `/?prepared=1`. `prepare_demo` is no longer imported by `app/server.py`. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `prepare_demo` stayed in `demo_setup.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/prepare`. |
| UI | Not started. The home page is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_prepare_post`. 1 test, OK, 0.620s. Exit code 0. `make test` 420 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Read-only review of `git diff HEAD` by [Review](9235caef-eadd-4c8d-8763-8f4237a29184). No Critical, Important, or Minor. |

The prepare branch moved to `app/prepare_post.py`. `app/server.py` imports `_prepare_workspace`. `Handler._post` redirects to the returned URL. `app/server.py` is still the dispatcher.

## MIG-50 — extract the source POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Source. POST `/requirements/source` remembers the adapter and redirects to `/requirements/inspect?adapter=` plus that id. An empty id is refused before the file is written. An unknown id is written and then refused. |
| Baseline | Parent revision `ecb2aba9bff595165b3677a1a8dabe09f3e0bf75`. The branch was inline in `Handler._post`. No test posted this URL. |
| Test | `tests/test_requirements_source.py` was added before the move. An empty `adapter_id` is HTTP 400 and does not create `source_adapter.json`. `missing-adapter` is HTTP 400 and leaves `source_adapter.json` with that id. `cra` redirects to `/requirements/inspect?adapter=cra` and leaves that id in the file. |
| Extract | `app/inspect_model.py` `_select_source`. Same calls, apart from importing `_load_adapter` from `app.server` when it runs. That helper stays because other handlers use it. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` redirects to that return value. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/requirements/source` does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/requirements/source` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that call and reads `keys.json` when the file exists. It does not create it. An empty `adapter_id` makes `mark_source_adapter` raise `ModelError` before `source_adapter.json` is written and before `_load_adapter`. An unknown id writes `source_adapter.json` and then `_load_adapter` raises `ModelError`. That file remains. A known id writes `source_adapter.json`, loads the adapter, and the function returns `/requirements/inspect?adapter=` plus the id. The id is not quoted. The function does not write `pack.json`, `curbpack.json`, or a requirement. `mark_source_adapter` stays imported by `app/server.py` because another handler uses it. `_load_adapter` stays there. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `mark_source_adapter` stayed in `requirements/workspace.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/requirements/source`. |
| UI | Not started. `source_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_source tests.test_requirements_inspect`. 2 tests, OK, 1.047s. Exit code 0. `make test` 421 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Read-only review of `git diff HEAD` by [Review](e66d5798-d249-4157-9952-d3002a1a936e). No Critical, Important, or Minor. |

The source branch moved to `app/inspect_model.py` `_select_source`. `app/server.py` imports it. `Handler._post` redirects to the returned URL. `app/server.py` is still the dispatcher.

## MIG-51 — extract the empty-folder POST

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Empty folder. POST `/requirements/start-empty` creates a folder, registers it, opens it, and redirects to `/requirements?repo=` plus the repo id. A blank folder is refused before the directory is created. |
| Baseline | Parent revision `d8ffc05e52065c95dcda574896390ebc74efa304`. `_start_empty_folder` was in `app/server.py`. No test posted this URL. |
| Test | `tests/test_requirements_start_empty.py` was added before the move. A blank folder is HTTP 400 and does not create `empty-product`. `empty-product` redirects to `/requirements?repo=empty-product`, creates that directory, does not write `curbpack.json` there, and stores the repo. A second post of the same folder redirects to the same URL. |
| Extract | `app/empty_folder.py` `_start_empty_folder`. Same calls. The function returns the URL that the branch passed to `self._redirect`. `Handler._post` redirects to that return value. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it once before the branch. A registered `repo` or `repo_id` writes `open-repo.json` once before the function. An unknown id raises `ModelError` before that write. `do_POST` discards the raise. `/requirements/start-empty` does not require an open project, so the function still runs. A form with neither `repo` nor `repo_id` skips that first write. `Handler._post` calls `claim_http.handle_post` with `sources=[]` before the branch. That argument is evaluated for every POST `/requirements/start-empty` that reaches `_post`. `_registered_sources` returns an empty list. `handle_post` returns `None` for this URL. `trust_store` is evaluated for that call and reads `keys.json` when the file exists. It does not create it. A blank folder raises `ModelError` before `mkdir`. A new folder is created, `save_repos` writes `product_repos.json`, and `set_open_repo` writes `open-repo.json`. The function does not write `curbpack.json`. If that path exists and is not a file, `ModelError` is raised before `set_open_repo`. On a new repo, `save_repos` has already written `product_repos.json`. On an existing repo id, `save_repos` was not called. A folder whose repo id already exists does not call `save_repos` again. The matching row is opened with `set_open_repo`. The function returns `/requirements?repo=` plus the quoted id. `add_repo`, `save_repos`, `resolve_repo_path`, and `set_open_repo` stay imported by `app/server.py` because other handlers use them. This extract does not make `app/server.py` a thin dispatcher. This extract adds no file under `studio/`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `add_repo` and `save_repos` stayed in `discovery/repos.py`. `set_open_repo` stayed in `discovery/door.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/requirements/start-empty`. |
| UI | Not started. The Pack Sources page is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_start_empty`. 1 test, OK, 0.528s. Exit code 0. `make test` 422 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Read-only review of `git diff HEAD` by [Review](b261dffe-5495-4804-a4d6-75ec1c5ebbd8). No Critical, Important, or Minor. |

The empty-folder function moved to `app/empty_folder.py`. `app/server.py` imports it. `Handler._post` redirects to the returned URL. `app/server.py` is still the dispatcher.

## MIG-52 — move the discover run redirect

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Discover run. POST `/discover/run` starts a discover job and redirects to `/discover?job=` plus the job id. |
| Baseline | Parent revision `b73bc071eec19a6f7c8673200c22a9606edb0410`. `_start_discover` returned the job id. `Handler._post` built `/discover?job=` plus that id. |
| Extract | Both return paths of `_start_discover` now return that URL. `_start_pack_discover` still returns the job id. The job id is not quoted. `Handler._post` redirects to the returned URL. The job file, `product_repos.json` rewrite, and daemon thread are unchanged. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `start_discover_job` stayed in `discovery/jobs.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/discover/run`. |
| UI | Not started. `discover_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_sys03_door tests.test_discover_claims_ui tests.test_claims_binding_ui tests.test_try_discovery_ui`. 30 tests, OK, 11.388s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 422 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](c15b4243-93c4-43f2-ac5a-e87876e5667e). The first read found an Important: order item 44 described the MIG-44 extract as already returning the URL. Item 44 now keeps the returned job id and says the redirect later moved in MIG-52. The same reviewer read the corrected diff: no Critical, Important, or Minor. |

The discover run function returns the redirect. `Handler._post` redirects to that URL. `app/server.py` is still the dispatcher.

## MIG-53 — move the demo requirement load

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Demo requirement. GET `/requirement` shows the saved demo requirement text. |
| Baseline | Parent revision `4b44ec3cd22895de4853214cb5218497aa221788`. `Handler._get` called `load_requirement` and `snapshot`, then `requirement_page`. |
| Extract | `app/requirement_demo.py` `_demo_requirement`. Same two calls, then `requirement_page`. The URL stays in `Handler._get`. `_require_demo_requirement` stays in `app/server.py` because the demo POST branches use it. The function does not call `_sync_open_repo`. `Handler.do_GET` calls it before `_get`. A query that names an id already in `product_repos.json` writes `open-repo.json`. An unknown id raises `ModelError` before that write, and `do_GET` discards the error. `/requirement` requires an open project. With no open repo, `do_GET` redirects 303 to `/project` and the function does not run. That page calls `project_model`, which calls `ensure_repos_populated`. That writes `product_repos.json` when the repo list is empty and a child directory has `curbpack.json`. `Handler._get` calls `claim_http.handle_get` with `sources=[]` and `trust_store(ws.keys)` before the branch. `_registered_sources` returns an empty list. `trust_store` reads `keys.json` and does not create it. `load_requirement` reads the demo requirement and does not write it. `snapshot` sets the product repo to `root / "product"`. It reads `packs/cra-baseline/pack.json` only when that file exists, the demo requirement only when `packs/cra-baseline/CRA-ANNEX-VII-RISK.json` exists, claims only when `product/claims` is a directory, `product/.curbpack/run-result.json` only when that file exists, and `product/docs/reports/review-report.json` only when that file exists. `load_claim` writes a claim file under `product/claims` when `upgrade_stored_claim` returns a dict. A document that already has `checks` is only read. When `validate_claim` raises, `snapshot` does not catch it, and `Handler.do_GET` calls `_fail`. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `load_requirement` stayed in `common/store.py`. `snapshot` stayed in `workflow.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET `/requirement`. |
| UI | Not started. `requirement_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_ui_smoke`. 2 tests, OK, 1.581s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 422 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](395dec3f-d54d-4836-9ec0-8d9a00404fa3). The first read found an Important: the Extract cell treated every snapshot read as unconditional and omitted the `open-repo.json` and `product_repos.json` writes. The cell now names the conditional paths and those writes. The same reviewer read the corrected diff: no Critical, Important, or Minor. |

The demo requirement load returns the page. `Handler._get` returns that page. `app/server.py` is still the dispatcher.

## MIG-54 — move the review page assembly

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Review. GET `/review` shows the review board when a project is open. |
| Baseline | Parent revision `bf876a39b3c2764862384517db268b59ae17c836`. `Handler._get` called `_review_view` and `_door_chrome`, then `review_page`. A `curbpack.json` error rendered `review_page` with that error. |
| Extract | `app/review_model.py` `_review_get` and `_review_message`. Same calls. `_review_message` moved because nothing else called it. `_door_chrome`, `_listed_repos`, and `_sync_open_repo` stay in `app/server.py` because other handlers use them. The URL stays in `Handler._get`. On a normal return the function does not call `_sync_open_repo` directly. `_review_view` does, and then `_door_chrome` calls it again. `Handler.do_GET` calls it before `_get`. A registered `repo` or `repo_id` therefore writes `open-repo.json` three times when the page renders. A `curbpack.json` error returns `review_page` with that error and calls `_listed_repos` and `_sync_open_repo` directly. An unknown id raises `ModelError` before the `open-repo.json` write, and `do_GET` discards that raise. With no open repo, `/review` is in `_requires_open_project`, so `do_GET` redirects 303 to `/project` and returns before `_get`. `_review_get` does not run, `_fail` is not called, and no workspace catalog is created. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. With an open repo, an unknown id reaches `_review_get`. The message does not contain `curbpack.json`, so `_review_get` re-raises and `do_GET` calls `_fail`. With an open repo, `Handler._get` calls `claim_http.handle_get` with `sources=[]` and `trust_store(ws.keys)` before the branch. `_registered_sources` returns an empty list. `trust_store` reads `keys.json` and does not create it. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `review_page` stayed in `app/review_page.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET `/review`. |
| UI | Not started. `review_page` is still the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_ui_smoke tests.test_rev03_review tests.test_review_compile tests.test_review_replace_flow tests.test_review_discover_again tests.test_sys03_door`. 68 tests, OK, 33.179s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 422 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](39090d1c-3ed2-4130-901d-b7fcc35a23a7). The first read found an Important: an unknown id with no open repo was described as a re-raise, and the living row still said the handler catches `curbpack.json`. The Extract cell now keeps the closed-project redirect separate, and the living row names `_review_get`. The same reviewer read the corrected diff: no Critical, Important, or Minor. |

The review page assembly returns the page. `Handler._get` returns that page. `app/server.py` is still the dispatcher.

## MIG-55 — move the compare apply redirect

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Compare apply. POST `/requirements/compare/apply` transfers one field and redirects to `/requirements/compare?left=` plus the source and `&right=` plus the destination. |
| Baseline | Parent revision `62b933c21f65091b2d197aa2403008dd1b77a4f0`. `_apply_compare_form` returned nothing. `Handler._post` built the redirect from the raw form fields. |
| Extract | `_apply_compare_form` now returns that URL. The source and destination are not quoted. `Handler._post` redirects to the returned URL. A destination that is not a working copy still raises `ModelError` before `apply_transfer`. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it before the branch. This path is not in `_requires_open_project`, so it runs without an open project. `Handler._post` calls `claim_http.handle_post` with `sources=[]` and `trust_store(ws.keys)` before the branch. `_registered_sources` returns an empty list. `trust_store` reads `keys.json` and does not create it. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `apply_transfer` stayed in `requirements/compare.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/requirements/compare/apply`. |
| UI | Not started. `compare_page` is still the Python page. |
| Gate | The handler test passed before the move: `.venv/bin/python -m unittest tests.test_requirements_compare_apply`. 1 test, OK, 0.531s. After the move: `.venv/bin/python -m unittest tests.test_requirements_compare_apply tests.test_requirements_compare`. 12 tests, OK, 1.186s. The redirect response is closed in the test helper; that re-run was 1 test, OK, 0.523s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 423 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](ff2c8655-6a4b-4a12-8c08-540316d87b4f). The first read found an Important: order item 55 wrote `/right=` and living rows still called the apply URL untested. Item 55 now uses `&right=`, and the living rows name the handler test. The same reviewer read the corrected diff: no Critical, Important, or Minor. |

The compare apply function returns the redirect. `Handler._post` redirects to that URL. `app/server.py` is still the dispatcher.

## MIG-56 — move the consolidate apply redirect

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Consolidate apply. POST `/requirements/consolidate/apply` merges the chosen drafts and redirects to `/requirements/consolidate?merged=1`. |
| Baseline | Parent revision `c38ed6b3197d6af45571685a9ec02095de494c9a`. `_apply_consolidation_form` returned nothing. `Handler._post` redirected to `/requirements/consolidate?merged=1`. |
| Extract | `_apply_consolidation_form` now returns that URL. `Handler._post` redirects to the returned URL. No selected copy still raises `ModelError` before `apply_consolidation`. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it before the branch. This path is not in `_requires_open_project`, so it runs without an open project. `Handler._post` calls `claim_http.handle_post` with `sources=[]` and `trust_store(ws.keys)` before the branch. `_registered_sources` returns an empty list. `trust_store` reads `keys.json` and does not create it. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `apply_consolidation` stayed in `requirements/consolidate.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/requirements/consolidate/apply`. |
| UI | Not started. `consolidate_page` is still the Python page. |
| Gate | The handler test passed before the move: `.venv/bin/python -m unittest tests.test_requirements_consolidate_apply`. 1 test, OK, 0.601s. After the move: `.venv/bin/python -m unittest tests.test_requirements_consolidate_apply tests.test_requirements_consolidate`. 4 tests, OK, 0.644s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 424 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](21038c41-9a69-427e-a357-72ee6c18890e). Read-only, paths only, no test re-run. No Critical, Important, or Minor findings. |

The consolidate apply function returns the redirect. `Handler._post` redirects to that URL. `app/server.py` is still the dispatcher.

## MIG-57 — move the extract job abort

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Extract job abort. POST `/requirements/jobs/{id}/abort` marks a running job aborted and redirects to `/requirements`. |
| Baseline | Parent revision `08abdf1c7dbaff186b15fdf82cf96172e9a73e17`. `Handler._post` parsed the job id, called `request_abort`, and built the redirect. |
| Extract | `app/extract_abort.py` `_abort_extract`. The job id stays parsed in `Handler._post`. The function calls `request_abort` and returns `/requirements?document=` plus the stripped document and `&job=` plus the job id. An empty document returns `/requirements?job=` plus the job id. Neither value is quoted. A missing job file raises `ModelError` before `request_abort` writes that job file. The handler does not create a workspace catalog on that path. A job whose status is not `running` is left as it is, and the redirect still returns. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it before the branch. This path is not in `_requires_open_project`, so it runs without an open project. `Handler._post` calls `claim_http.handle_post` with `sources=[]` and `trust_store(ws.keys)` before the branch. `_registered_sources` returns an empty list. `trust_store` reads `keys.json` and does not create it. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `request_abort` stayed in `requirements/jobs.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/requirements/jobs/{id}/abort`. |
| UI | Not started. The redirect is still the requirements page. |
| Gate | The handler test passed before the move: `.venv/bin/python -m unittest tests.test_requirements_job_abort`. 1 test, OK, 0.576s. After the move: the same command, 1 test, OK, 0.525s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 425 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](c0c5be25-e889-439e-806a-f45e8643cf83). The first read found an Important: a missing job was described as raising before any write. The cell now limits that raise to the job file. The same reviewer read the corrected diff: no Critical, Important, or Minor. |

The extract abort function returns the redirect. `Handler._post` redirects to that URL. `app/server.py` is still the dispatcher.

## MIG-58 — move the discover job abort

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher.

| Field | Record |
| --- | --- |
| Identifier | Discover job abort. POST `/discover/jobs/{id}/abort` marks a running job aborted and redirects to `/discover?job=` plus the job id. |
| Baseline | Parent revision `8ed52adc02b176525951863099596230a7e1cc39`. `Handler._post` parsed the job id, called `request_abort`, and built the redirect. |
| Extract | `app/discover_model.py` `_abort_discover`. The job id stays parsed in `Handler._post`. The function calls `request_abort` and returns `/discover?job=` plus the job id. The job id is not quoted. A missing job file raises `ModelError` before `request_abort` writes that job file. A job whose status is not `running` is left as it is, and the redirect still returns. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it before the branch. This path is in `_requires_open_project`. With no open repo, `do_POST` redirects 303 to `/project` and returns before `_post`. The job file is not changed and no workspace catalog is created. That project page calls `ensure_repos_populated`, which writes `product_repos.json` only when the repo list is empty and a child directory has `curbpack.json`. With an open project, `Handler._post` calls `claim_http.handle_post` with `sources=[]` and `trust_store(ws.keys)` before the branch. `_registered_sources` returns an empty list. `trust_store` reads `keys.json` and does not create it. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `request_abort` stayed in `discovery/jobs.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/discover/jobs/{id}/abort`. |
| UI | Not started. The redirect is still the discover page. |
| Gate | The handler test passed before the move: `.venv/bin/python -m unittest tests.test_discover_job_abort`. 1 test, OK, 0.580s. After the move: `.venv/bin/python -m unittest tests.test_discover_job_abort tests.test_discover_repos`. 9 tests, OK, 1.211s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 426 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](6c8202c3-85bb-45ae-9842-5787c7adf352). Read-only, paths only, no test re-run. No Critical, Important, or Minor findings. |

The discover abort function returns the redirect. `Handler._post` redirects to that URL. `app/server.py` is still the dispatcher.

## MIG-59 — move the demo requirement save

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher. This does not rebuild the demo as the Pack editor.

| Field | Record |
| --- | --- |
| Identifier | Demo requirement save. POST `/requirement` edits the sample requirement and redirects to `/requirement?saved=1`. |
| Baseline | Parent revision `b6b4d1b3999a8a5294a8938b6dbafc5600359709`. `Handler._post` loaded the demo requirement, applied `edits_for_requirement`, saved it, and redirected. |
| Extract | `app/requirement_demo.py` `_save_demo_requirement` and `edits_for_requirement`. Same calls. `edits_for_requirement` imports `_lines` from `app.server` when it runs. `_lines` stays because `app/requirement_editor.py` imports it. `_require_demo_requirement` stays because POST `/publish` uses it. POST `/seal-pack` does not call it. The function writes `packs/cra-baseline/CRA-ANNEX-VII-RISK.json` through `save_requirement`. It does not call `_sync_open_repo`. `Handler.do_POST` calls it before the branch. `/requirement` requires an open project. With no open repo, `do_POST` redirects 303 to `/project` and returns before `_post`. The demo file is not created and no workspace catalog is created. With an open project, `Handler._post` calls `claim_http.handle_post` with `sources=[]` and `trust_store(ws.keys)` before the branch. `_registered_sources` returns an empty list. `trust_store` reads `keys.json` and does not create it. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `apply_edits` and `save_requirement` stayed in their modules. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/requirement`. |
| UI | Not started. `requirement_page` is still the Python page. |
| Gate | The handler test passed before the move: `.venv/bin/python -m unittest tests.test_requirement_demo_post`. 1 test, OK, 0.612s. After the move: `.venv/bin/python -m unittest tests.test_requirement_demo_post tests.test_ui_smoke`. 3 tests, OK, 2.140s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 427 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](84eeeaef-f7dc-46e6-91e3-c49a93d3aae1). The first read found an Important: the record said POST `/seal-pack` uses `_require_demo_requirement`. It stays because POST `/publish` uses it. POST `/seal-pack` does not call it. The same reviewer read the corrected diff: no Critical, Important, or Minor. |

The demo save returns the redirect. `Handler._post` redirects to that URL. `app/server.py` is still the dispatcher.

## MIG-60 — move the demo requirement publish

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher. This does not rebuild Publish. It is legacy demo behavior.

| Field | Record |
| --- | --- |
| Identifier | Demo publish. POST `/publish` signs the sample requirement and redirects to `/requirement?published=1`. |
| Baseline | Parent revision `f22a8c8daa96151f2704d8d4bec3c4f03e933b57`. `Handler._post` created or loaded the key, published the demo requirement, saved it with `published=True`, and redirected. |
| Extract | `app/requirement_demo.py` `_publish_demo_requirement`. `_require_demo_requirement` moved with it because nothing else, including tests, called it. The function calls `load_or_create_key` before it loads the requirement. A new name writes `keys.json`. An existing name does not rewrite it. A missing sample then raises `ModelError`, and that key file can already exist. `save_requirement` then writes `packs/cra-baseline/CRA-ANNEX-VII-RISK.json` with `published=True`. The function does not call `_sync_open_repo`. `Handler.do_POST` calls it before the branch. `/publish` is not in `_requires_open_project`, so the function runs without an open project. `Handler._post` calls `claim_http.handle_post` with `sources=[]` and `trust_store(ws.keys)` before the branch. `_registered_sources` returns an empty list. `trust_store` reads `keys.json` and does not create it. `load_or_create_key` can create that file first. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `publish_requirement` stayed in `requirements/editing.py`. `load_or_create_key` stayed in `common/keystore.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/publish`. |
| UI | Not started. The redirect is still the demo requirement page. |
| Gate | The handler test passed before the move: `.venv/bin/python -m unittest tests.test_requirement_demo_publish`. 1 test, OK, 0.628s. After the move, including the helper move: `.venv/bin/python -m unittest tests.test_requirement_demo_publish tests.test_requirement_demo_post tests.test_ui_smoke`. 4 tests, OK, 2.742s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`, after `_require_demo_requirement` moved: 428 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](609309ed-10fa-4d8f-8b65-8899b86c2acc). Read-only, paths only, no test re-run. No Critical or Important findings. One Minor: the module row still said load and save. It now includes publish. No second read. |

The demo publish returns the redirect. `Handler._post` redirects to that URL. `app/server.py` is still the dispatcher.

## MIG-61 — move the demo pack seal

**Status:** extract gate passed. Move, separate, Pydantic, FastAPI, and TypeScript are not this step. This extract does not make `app/server.py` a thin dispatcher. This does not rebuild Publish. It is legacy demo behavior.

| Field | Record |
| --- | --- |
| Identifier | Demo pack seal. POST `/seal-pack` seals `packs/cra-baseline/pack.json` and redirects to `/requirement?sealed=1`. |
| Baseline | Parent revision `149eb91091c770f91dc7e5ba4ed6e8b14500fc91`. `Handler._post` created or loaded the key, checked `pack.json`, called `seal_pack_directory`, and redirected. |
| Extract | `app/requirement_demo.py` `_seal_demo_pack`. The function calls `load_or_create_key` before it checks `pack.json`. A new name writes `keys.json`. An existing name does not rewrite it. A missing `pack.json` then raises `ModelError`, and that key file can already exist. `seal_pack_directory` writes `pack.json` twice: a pending seal, then the sealed file. The function does not call `_require_demo_requirement` or `_sync_open_repo`. `Handler.do_POST` calls `_sync_open_repo` before the branch. `/seal-pack` is not in `_requires_open_project`, so the function runs without an open project. `Handler._post` calls `claim_http.handle_post` with `sources=[]` and `trust_store(ws.keys)` before the branch. `_registered_sources` returns an empty list. `trust_store` reads `keys.json` and does not create it. `load_or_create_key` can create that file first. `_now` stays in `app/server.py` because other modules import it. |
| Move | Not started. File is not under `studio/`. |
| Separate | Not started. `seal_pack_directory` stayed in `requirements/editing.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/seal-pack`. |
| UI | Not started. The redirect is still the demo requirement page. |
| Gate | The handler test passed before the move: `.venv/bin/python -m unittest tests.test_requirement_demo_seal`. 1 test, OK, 0.628s. After the move: `.venv/bin/python -m unittest tests.test_requirement_demo_seal tests.test_requirement_demo_publish tests.test_requirement_demo_post tests.test_ui_smoke`. 5 tests, OK, 3.362s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 429 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](ddfe8a96-ca16-4174-8d4d-dd25d4c9f1a3). The first read found an Important: living rows said `seal_pack_directory` and `load_or_create_key` stayed imported by `app/server.py`. Those rows now say the server import left and the functions stayed in their modules. The same reviewer read the corrected diff: no Critical, Important, or Minor. |

The demo seal returns the redirect. `Handler._post` redirects to that URL. `app/server.py` is still the dispatcher.

## MIG-62 — move the demo requirement page

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches GET `/requirement`.

| Field | Record |
| --- | --- |
| Identifier | Demo requirement page. GET `/requirement` renders the sample requirement. |
| Baseline | Parent revision `dbc1b26be00d1d604c174ea6e8a2d39b6a2ec5dc`. The renderer was `app/requirement_page.py` `requirement_page`. `app/requirement_demo.py` imported it. |
| Extract | Already done in MIG-02. This step does not change the function text. |
| Move | `studio/pack/requirement_page.py`. Same function. It still imports `page`, `_flash`, and `_reading` from `app/pages.py`. `studio/pack/requirement_demo.py` imports `requirement_page` from `studio.pack.requirement_page`. The URL stays in `Handler._get`. |
| Separate | Not started. The page still only renders the values it is given. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET `/requirement`. |
| UI | Not started. The page is still Python HTML. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_ui_smoke tests.test_cover_navigation tests.test_requirement_demo_post tests.test_requirement_demo_publish tests.test_requirement_demo_seal`. 9 tests, OK, 5.172s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 429 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](952c3445-d57f-4a13-8757-178b730b5cf7). The first read found two Important findings: the opening status still said stages 2–7 were not started, and the deviation fact still listed the moved page beside `app/pages.py`. The same reviewer read the corrected diff: none. |

The demo requirement page lives in `studio/pack/`. `Handler._get` still returns the page built by `studio/pack/requirement_demo.py`.

## MIG-63 — move the Claims editor page

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches GET `/claims`.

| Field | Record |
| --- | --- |
| Identifier | Claims editor page. GET `/claims` renders the claims editor. |
| Baseline | Parent revision `ef17c5c3e03bffb7b3806d08bef2dd49d59b29c6`. The renderer was `app/claims_page.py` `claims_page`. `app/server.py` imported it. |
| Extract | Already done in MIG-05. This step does not change the function text. |
| Move | `studio/claim/claims_page.py`. Same function. It still imports `page`, `_flash`, and `repo_config_panel` from `app/pages.py`. `app/server.py` imports `claims_page` from `studio.claim.claims_page`. The URL and the saved/cleared/signed/retired message stay in `Handler._get`. |
| Separate | Not started. The page still only renders the values it is given. `app/claims_model.py` stays where it is. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET `/claims`. |
| UI | Not started. The page is still Python HTML. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_claims_binding_ui tests.test_cover_navigation tests.test_ui_smoke tests.test_review_replace_flow`. 13 tests, OK, 5.848s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 429 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](49880f8f-a7f7-433d-8b3f-ceee76da1102). Read-only, paths only, no test re-run. No Critical, Important, or Minor findings. |

The Claims editor page lives in `studio/claim/`. `Handler._get` still builds the message and calls `claims_page`.

## MIG-64 — move the Check page

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches GET `/check`. This move does not call `curbcheck/api.py`.

| Field | Record |
| --- | --- |
| Identifier | Check page. GET `/check` renders the Check editor and a run result. |
| Baseline | Parent revision `4f409830a36b9106fae90ed52647f6f81049d863`. The renderer was `app/check_page.py` `check_page`. `app/server.py` imported it. |
| Extract | Already done in MIG-04. This step does not change the function text. |
| Move | `studio/check/check_page.py`. Same function. It still imports `page`, `_flash`, and `repo_config_panel` from `app/pages.py`, and `check_caption` from `checks.labels`. `app/server.py` imports `check_page` from `studio.check.check_page`. The URL and `_check_message` stay in `Handler._get`. |
| Separate | Not started. The page still only renders the values it is given. The model later moved in MIG-82 to `studio/check/check_model.py`. The Check engine stays in `checks/`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET `/check`. |
| UI | Not started. The page is still Python HTML. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_check_editor tests.test_sys03_door tests.test_ui_smoke tests.test_chk08_studio tests.test_cover_navigation`. 28 tests, OK, 15.345s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 429 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](2951105f-31f7-4062-b694-040123834dac). Read-only, paths only, no test re-run. No Critical, Important, or Minor findings. |

The Check page lives in `studio/check/`. `Handler._get` still calls the model, the reader, and `check_page`.

## MIG-65 — move the Review page

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches GET `/review`.

| Field | Record |
| --- | --- |
| Identifier | Review page. GET `/review` renders the review board. |
| Baseline | Parent revision `cd19427160452d5c94e7a094a4ebd203a4df8afb`. The renderer was `app/review_page.py` `review_page`. `app/review_model.py` imported it when the page was built. `tests/test_review_compile.py` imported it directly. |
| Extract | Already done in MIG-06. This step does not change the function text. |
| Move | `studio/review/review_page.py`. Same function. It still imports `page`, `_flash`, `_reading`, and `repo_config_panel` from `app/pages.py`. `app/review_model.py` imports `review_page` from `studio.review.review_page` when it builds the page. `tests/test_review_compile.py` imports it from the same module. The URL stays in `Handler._get`. |
| Separate | Not started. The page still only renders the values it is given. `app/review_model.py` stays where it is. Assembly's later owner remains `studio/compile/`; this move does not split it. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves GET `/review`. |
| UI | Not started. The page is still Python HTML. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_rev03_review tests.test_review_compile tests.test_ui_smoke tests.test_cover_navigation tests.test_review_report_kept tests.test_review_replace_flow tests.test_review_discover_again`. 57 tests, OK, 29.314s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 429 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](77064ea1-269e-43cf-9509-3cef49983a45). Read-only, paths only, no test re-run. No Critical, Important, or Minor findings. |

The Review page lives in `studio/review/`. `Handler._get` still calls `_review_get`, which builds the page.

## MIG-66 — move the empty-folder POST

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches POST `/requirements/start-empty`.

| Field | Record |
| --- | --- |
| Identifier | Empty folder. POST `/requirements/start-empty` creates a folder, registers it, opens it, and redirects. |
| Baseline | Parent revision `cb09970f5cb3eba547c959669c8fbc6792cb17e5`. The function was `app/empty_folder.py` `_start_empty_folder`. `app/server.py` imported it. |
| Extract | Already done in MIG-51. This step does not change the function text. |
| Move | `studio/pack/empty_folder.py`. Same function. `app/server.py` imports `_start_empty_folder` from `studio.pack.empty_folder`. The URL stays in `Handler._post`. The handler still passes the folder field and redirects to the returned URL. |
| Separate | Not started. `add_repo`, `save_repos`, and `set_open_repo` stay where they are. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/requirements/start-empty`. |
| UI | Not started. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_start_empty`. 1 test, OK, 0.556s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 429 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](923a28ea-b969-40d4-abd2-e8649c21782f). The first read found an Important: the living empty-folder row still said the extract adds no file under `studio/`. It now says the function lives under `studio/pack/`. The same reviewer read the corrected diff: none. |

The empty-folder POST lives in `studio/pack/`. `Handler._post` redirects to the returned URL.

## MIG-67 — move the extract job abort

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches POST `/requirements/jobs/{id}/abort`.

| Field | Record |
| --- | --- |
| Identifier | Extract job abort. POST `/requirements/jobs/{id}/abort` requests abort and redirects. |
| Baseline | Parent revision `771b41ef1562bfdcbafede87dcd6ff1607bc5553`. The function was `app/extract_abort.py` `_abort_extract`. `app/server.py` imported it. |
| Extract | Already done in MIG-57. This step does not change the function text. |
| Move | `studio/pack/extract_abort.py`. Same function. `app/server.py` imports `_abort_extract` from `studio.pack.extract_abort`. The job id stays parsed in `Handler._post`. The handler redirects to the returned URL. |
| Separate | Not started. `request_abort` stays in `requirements/jobs.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves the abort URL. |
| UI | Not started. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_job_abort tests.test_requirements_jobs`. 7 tests, OK, 0.795s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 429 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](4bc31971-089f-4fac-a19e-0dbd14912268). Read-only, paths only, no test re-run. No Critical, Important, or Minor findings. |

The extract job abort lives in `studio/pack/`. `Handler._post` redirects to the returned URL.

## MIG-68 — move the extract POST

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches POST `/requirements/extract`.

| Field | Record |
| --- | --- |
| Identifier | Extract POST. POST `/requirements/extract` starts an extract job and redirects. |
| Baseline | Parent revision `47dad366095a24f59211c38e4d3e9e46353f4367`. The function was `app/extract_start.py` `_start_extract`. `app/server.py` imported it. |
| Extract | Already done in MIG-40. This step does not change the function text. |
| Move | `studio/pack/extract_start.py`. Same functions. `app/server.py` imports `_start_extract` from `studio.pack.extract_start`. The URL stays in `Handler._post`. The handler redirects to the returned URL. `_start_extract` still imports `_load_adapter` and `_locate_repo_pack` from `app.server` when it runs. Those two stay because other handlers use them. |
| Separate | Not started. `start_extract_job` stays in `requirements/jobs.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves POST `/requirements/extract`. |
| UI | Not started. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_ui`. 5 tests, OK, 3.713s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 429 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](f6e87ed4-fd44-47a1-bb32-6b3f1caf401e). Read-only, paths only, no test re-run. No Critical, Important, or Minor findings. |

The extract POST lives in `studio/pack/`. `Handler._post` redirects to the returned URL.

## MIG-69 — move the source-details model

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches GET `/requirements/inspect` and POST `/requirements/source`.

| Field | Record |
| --- | --- |
| Identifier | Source details and source selection. GET `/requirements/inspect` reads an adapter. POST `/requirements/source` marks the adapter and redirects. |
| Baseline | Parent revision `5b0e66cff4814fb1a5ac7fe445c839b6506f5cd1`. The functions were `app/inspect_model.py` `_inspect_model` and `_select_source`. `app/server.py` imported them. |
| Extract | Already done in MIG-48 and MIG-50. This step does not change the function text. |
| Move | `studio/pack/inspect_model.py`. Same functions. `app/server.py` imports them from `studio.pack.inspect_model`. The URLs stay in `Handler`. `_inspect_model` and `_select_source` still import `_load_adapter` from `app.server` when they run. That helper stays because other handlers use it. |
| Separate | Not started. `stage00`, `section_provisions`, and `mark_source_adapter` stay where they are. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves both URLs. |
| UI | Not started. `source_page` later moved in MIG-86 to `studio/pack/pages.py`. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_inspect tests.test_requirements_source`. 2 tests, OK, 1.117s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 429 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](eac3c429-23f0-4b22-b761-749bd48cff89). Read-only, paths only, no test re-run. No Critical, Important, or Minor findings. |

The source-details model lives in `studio/pack/`. `Handler._get` still renders `source_page`. `Handler._post` redirects to the returned URL.

## MIG-70 — move the compare model

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches GET `/requirements/compare` and POST `/requirements/compare/apply`.

| Field | Record |
| --- | --- |
| Identifier | Compare. GET `/requirements/compare` builds the compare model. POST `/requirements/compare/apply` transfers a field and redirects. |
| Baseline | Parent revision `82862a50bd617d55bccf9c0e2f97d67c6de7d736`. The functions were `app/pack_compare.py` `_compare_model` and `_apply_compare_form`. `app/server.py` imported them. |
| Extract | Already done in MIG-12. The redirect return was already in the function from MIG-55. This step does not change the function text. |
| Move | `studio/pack/pack_compare.py`. Same functions. `app/server.py` imports them from `studio.pack.pack_compare`. The URLs stay in `Handler`. The model and the apply still import `_active_adapter` from `app.server` when they run. That helper stays because other handlers use it. |
| Separate | Not started. `compare_copies` and `apply_transfer` stay in `requirements/compare.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves both URLs. |
| UI | Not started. `compare_page` later moved in MIG-86 to `studio/pack/pages.py`. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_compare tests.test_requirements_compare_apply tests.test_cover_navigation`. 16 tests, OK, 2.819s. Exit code 0. The run printed one `ResourceWarning` for an unclosed socket. That warning was not a failure. `make test` via `scripts/ci/checks/tests.py`: 429 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](580afbfb-275c-4670-a936-23e77fd2674a). Read-only, paths only, no test re-run. No Critical, Important, or Minor findings. |

The compare model lives in `studio/pack/`. `Handler._get` still renders `compare_page`. `Handler._post` redirects to the returned URL.

## MIG-71 — move the consolidate model

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches GET `/requirements/consolidate` and POST `/requirements/consolidate/apply`.

| Field | Record |
| --- | --- |
| Identifier | Consolidate. GET `/requirements/consolidate` builds the merge model. POST `/requirements/consolidate/apply` merges and redirects to `/requirements/consolidate?merged=1`. |
| Baseline | Parent revision `75db730880271d24a1aca28a1728395ca2e025c4`. The functions were `app/pack_consolidate.py` `_consolidate_model` and `_apply_consolidation_form`. `app/server.py` imported them. |
| Extract | Already done in MIG-13. The redirect return was already in the function from MIG-56. This step does not change the function text. |
| Move | `studio/pack/pack_consolidate.py`. Same functions. `app/server.py` imports them from `studio.pack.pack_consolidate`. The URLs stay in `Handler`. The model and the apply still import `_active_adapter` from `app.server` when they run. That helper stays because other handlers use it. |
| Separate | Not started. `suggest_consolidations` and `apply_consolidation` stay in `requirements/consolidate.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves both URLs. |
| UI | Not started. `consolidate_page` later moved in MIG-86 to `studio/pack/pages.py`. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_consolidate tests.test_requirements_consolidate_apply tests.test_cover_navigation`. 8 tests, OK, 2.227s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 429 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](69eb8e70-a92f-4611-b563-6aaf7a88a73d). Read-only, paths only, no test re-run. No Critical, Important, or Minor findings. |

The consolidate model lives in `studio/pack/`. `Handler._get` still renders `consolidate_page`. `Handler._post` redirects to the returned URL.

## MIG-72 — move the export model

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches GET and POST `/requirements/export`.

| Field | Record |
| --- | --- |
| Identifier | Pack export. GET `/requirements/export` builds the export page. POST `/requirements/export` writes the destination or redirects on conflict. |
| Baseline | Parent revision `7b61c2a09e4f8f940617ae04b8e5a13677e88b39`. The functions were `app/pack_export.py` `_export_model` and `_export_selected`. `app/server.py` imported them. |
| Extract | Already done in MIG-10. This step does not change the function text. |
| Move | `studio/pack/pack_export.py`. Same functions. `app/server.py` imports them from `studio.pack.pack_export`. The URLs stay in `Handler`. `_export_document` still imports `_formex_sources` from `app.server` when it runs. That helper stays because other handlers use it. POST still writes the HTTP body itself through the handler. |
| Separate | Not started. `export_pack` stays in `requirements/workspace.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves both methods. |
| UI | Not started. `export_page` later moved in MIG-86 to `studio/pack/pages.py`. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_export`. 25 tests, OK, 5.130s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 429 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](8515a3ea-c9f5-488f-933a-b38aa384b565). Read-only, paths only, no test re-run. No Critical or Important findings. One Minor: the Pack catalogue status still said only that export was extracted. It now names the MIG-72 path. No second read. |

The export model lives in `studio/pack/`. `Handler._get` still renders `export_page`. `Handler._post` still calls `_export_selected`.

## MIG-73 — move the copy model

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches GET `/requirements/copy` and POST `/requirements/select`.

| Field | Record |
| --- | --- |
| Identifier | Working copies. GET `/requirements/copy` builds the copy page. POST `/requirements/select` selects a copy and redirects. |
| Baseline | Parent revision `c5c47d87384a8e59dc0448fd53997eb7b9982503`. The functions were `app/copy_model.py` `_copy_model` and `_select_working_copy`. `app/server.py` imported them. |
| Extract | Already done in MIG-15 and MIG-39. This step does not change the function text. |
| Move | `studio/pack/copy_model.py`. Same functions. `app/server.py` imports them from `studio.pack.copy_model`. The URLs stay in `Handler`. The model still imports the shared helpers from `app.server` when it runs. Those helpers stay because other handlers use them. |
| Separate | Not started. Selection and copy loading stay in `requirements/workspace.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves both URLs. |
| UI | Not started. `copy_page` later moved in MIG-86 to `studio/pack/pages.py`. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_pilot_pack_selection tests.test_requirements_ui tests.test_cover_navigation`. 14 tests, OK, 6.309s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 429 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](128c8a8a-ad0b-4464-832a-c885f5e1580f). The first read found an Important: the living Pack selection row still named `app/copy_model.py` as a caller. That row now names `studio/pack/copy_model.py`. The same reviewer read the corrected diff: none. |

The copy model lives in `studio/pack/`. `Handler._get` still renders `copy_page`. `Handler._post` redirects to the returned URL.

## MIG-74 — move the extract-review model

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches GET and POST `/requirements/extract/review`.

| Field | Record |
| --- | --- |
| Identifier | Extract review. GET `/requirements/extract/review` builds the review. POST `/requirements/extract/review` applies the choices and redirects. |
| Baseline | Parent revision `ed3f58fc6d6bf9413416f374d940d93c341b1d11`. The functions were `app/extract_review.py` `_extract_review_model` and `_apply_extraction_review`. `app/server.py` imported them. |
| Extract | Already done in MIG-11. This step does not change the function text. |
| Move | `studio/pack/extract_review.py`. Same functions. `app/server.py` imports them from `studio.pack.extract_review`. The URLs stay in `Handler`. Both functions still import `_active_adapter` and `_locate_repo_pack` from `app.server` when they run. Those two stay because other handlers use them. |
| Separate | Not started. `extraction_review` and `apply_extraction_choices` stay in `requirements/compare.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves both methods. |
| UI | Not started. `extract_review_page` later moved in MIG-86 to `studio/pack/pages.py`. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_compare tests.test_requirements_ui`. 16 tests, OK, 4.445s. Exit code 0. The run printed one `ResourceWarning` for an unclosed socket. That warning was not a failure. `make test` via `scripts/ci/checks/tests.py`: 429 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](7279b49b-823e-4210-b10c-47b89daea086). Read-only, paths only, no test re-run. No Critical or Important findings. One Minor: `extract_review` was imported after `extract_start`. The pack imports are now alphabetical. No second read. |

The extract-review model lives in `studio/pack/`. `Handler._get` still renders `extract_review_page`. `Handler._post` redirects to the returned path.

## MIG-75 — move the Pack sections model

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches GET `/requirements?document=` and POST `/requirements/catalog`.

| Field | Record |
| --- | --- |
| Identifier | Pack sections. GET `/requirements?document=` builds the sections page. POST `/requirements/catalog` adds a section and redirects. |
| Baseline | Parent revision `817752b18a2d920307b934c37b044a87b6b4400f`. The functions were `app/catalog_model.py` `_catalog_model` and `_add_catalog_section`. `app/server.py` imported them. |
| Extract | Already done in MIG-14 and MIG-38. This step does not change the function text. |
| Move | `studio/pack/catalog_model.py`. Same functions. `app/server.py` imports them from `studio.pack.catalog_model`. The URLs stay in `Handler`. The model still imports the shared helpers from `app.server` when it runs. Those helpers stay because other handlers use them. `_catalog_job` stays in `app/server.py` because `app/documents_model.py` imports it. |
| Separate | Not started. Production Studio paths no longer call the catalog file readers and writers. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves both URLs. |
| UI | Not started. `catalog_page` later moved in MIG-86 to `studio/pack/pages.py`. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_ui tests.test_cover_navigation`. 9 tests, OK, 5.149s. Exit code 0. `.venv/bin/python -m unittest tests.test_requirements_catalog`. 2 tests, OK, 0.602s. Exit code 0. `make test` via `scripts/ci/checks/tests.py`: 429 PASS, 0 FAIL. Exit code 0. `make cicd` and the package targets were not run. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](474e71eb-5eb7-426a-a08d-ee87b144a0c1). The first read found three Important findings: living rows still named `app/catalog_model.py`. Those rows now name `studio/pack/catalog_model.py`. The same reviewer read the corrected diff: none. |

The Pack sections model lives in `studio/pack/`. `Handler._get` still renders `catalog_page`. `Handler._post` redirects to the returned URL.

## MIG-76 — move the Pack sources model

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches GET `/requirements`, POST `/requirements/curbpack`, and POST `/requirements/documents`.

| Field | Record |
| --- | --- |
| Identifier | Pack sources. GET `/requirements` without `document` builds the sources page. POST `/requirements/curbpack` saves the repo config. POST `/requirements/documents` adds or updates a pack document. |
| Baseline | Parent revision `8f7d3df08256168b8c8c128aa9d0df39aa041eb3`. The functions were `app/documents_model.py` `_documents_model`, `_save_curbpack`, and `_save_pack_document`. `app/server.py` imported them. |
| Extract | Already done in MIG-08, MIG-36, and MIG-37. This step does not change the function text. |
| Move | `studio/pack/documents_model.py`. Same functions. `app/server.py` imports them from `studio.pack.documents_model`. The URLs stay in `Handler`. The functions still import shared helpers from `app.server` when they run. `_write_curbpack` stays in `app/server.py` because `tests/test_sys03_door.py` imports it and `_add_pack_to_repo` calls it. The curbpack path fields stay workspace config. |
| Separate | Not started. Repo and catalog writes stay in their current modules. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves the three URLs. |
| UI | Not started. `documents_page` later moved in MIG-86 to `studio/pack/pages.py`. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_cover_navigation tests.test_requirements_export tests.test_sys03_door tests.test_requirements_catalog tests.test_requirements_ui`. 53 tests, OK, 18.253s. Exit code 0. `make test`: 429 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](fdb6e834-1e5f-46b8-b679-c2042339df3d). The first read found one Important finding: the GET `/requirements` row still called `app.documents_model._documents_model`. That row now calls `studio.pack.documents_model._documents_model`. A second read found none: [Review](59e10ccf-6885-4ac6-81a1-c54ef4026794). |

The Pack sources model lives in `studio/pack/`. `Handler._get` still renders `documents_page`. `Handler._post` redirects to the returned URLs.

## MIG-77 — move the requirement editor

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches GET and POST `/requirements/requirement/{id}`, POST `/requirements/requirement/{id}/sign`, and POST `/requirements/requirement/{id}/try-discovery`.

| Field | Record |
| --- | --- |
| Identifier | Requirement editor. GET `/requirements/requirement/{id}` builds the editor. POST save returns the `saved=1` URL. POST sign writes the requirement. POST try-discovery starts a discovery job. |
| Baseline | Parent revision `59b4ba178969dd7520752f1496058459a8c08bad`. The functions were `app/requirement_editor.py` `_editor_model`, `_save_requirement_form`, `_sign_requirement`, and `_run_try_discovery`. `app/server.py` imported them. |
| Extract | Already done in MIG-09, MIG-45, MIG-46, and MIG-47. This step does not change the function text. |
| Move | `studio/pack/requirement_editor.py`. Same functions. `app/server.py` imports them from `studio.pack.requirement_editor`. The URLs stay in `Handler`. The functions still import shared helpers from `app.server` when they run. Try-discovery stays a call into `discovery/try_run.py` `start_try_job`. It is not a move of Discovery into `studio/claim/`. |
| Separate | Not started. Requirement writes stay in `requirements/editing.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves the four URLs. |
| UI | Not started. `editor_page` later moved in MIG-86 to `studio/pack/pages.py`. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_ui tests.test_requirement_field_errors tests.test_try_discovery_ui`. 9 tests, OK, 5.359s. Exit code 0. `make test`: 429 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](2d602390-6ee8-409d-8b81-ef9b5a51fd24). The first read found one Important finding: the living sign, try-discovery, and save rows named `studio/pack/requirement_editor.py` and still said this extract adds no file under `studio/`. Those rows now say the function lives under `studio/pack/`. A second read found none: [Review](28251647-d3dc-4b05-9aa9-a734ee57d75c). |

The requirement editor lives in `studio/pack/`. `Handler._get` still renders `editor_page`. `Handler._post` redirects to the returned URLs.

## MIG-78 — move the demo requirement handler

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches GET and POST `/requirement`, POST `/publish`, and POST `/seal-pack`.

| Field | Record |
| --- | --- |
| Identifier | Demo requirement. GET `/requirement` loads the sample. POST `/requirement` saves it. POST `/publish` signs it. POST `/seal-pack` seals the demo pack. |
| Baseline | Parent revision `f79b100af05ab48e0e464d3631183a54e592a93d`. The functions were `app/requirement_demo.py` `_demo_requirement`, `_save_demo_requirement`, `_publish_demo_requirement`, and `_seal_demo_pack`. `app/server.py` imported them. |
| Extract | Already done in MIG-53, MIG-59, MIG-60, and MIG-61. This step does not change the function text. |
| Move | `studio/pack/requirement_demo.py`. Same functions. `app/server.py` imports them from `studio.pack.requirement_demo`. The URLs stay in `Handler`. The module still imports `requirement_page` from `studio.pack.requirement_page`. `edits_for_requirement` still imports `_lines` from `app.server` when it runs. This does not rebuild Publish. |
| Separate | Not started. The sample writes stay in their current modules. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves the four URLs. |
| UI | Not started. `requirement_page` already lives in `studio/pack/requirement_page.py`. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_ui_smoke tests.test_requirement_demo_post tests.test_requirement_demo_publish tests.test_requirement_demo_seal tests.test_cover_navigation`. 9 tests, OK, 5.385s. Exit code 0. `make test`: 429 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](a599e102-973c-449d-bc9d-9e58f4b6df5e). The first read found two Important findings: the Seal POST row and the MIG-62 closer still named `app/requirement_demo.py`. Those now name `studio/pack/requirement_demo.py`. A second read found one Important finding: the MIG-62 Move cell still said `app/requirement_demo.py` imports `requirement_page`. That cell now names `studio/pack/requirement_demo.py`. No third read. |

The demo requirement handler lives in `studio/pack/`. `Handler._get` still returns the page. `Handler._post` redirects to the returned URLs.

## MIG-79 — move the try-discovery file model

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches GET `/requirements/requirement/{id}/try-discovery/file`.

| Field | Record |
| --- | --- |
| Identifier | Try-discovery file. GET `/requirements/requirement/{id}/try-discovery/file` shows one candidate file. |
| Baseline | Parent revision `c1f61ab55058814998ddedddc2a2170d907f804f`. The function was `app/try_discovery_file.py` `_try_discovery_file_model`. `app/server.py` imported it. |
| Extract | Already done in MIG-17. This step does not change the function text. |
| Move | `studio/claim/try_discovery_file.py`. Same function. `app/server.py` imports it from `studio.claim.try_discovery_file`. The URL stays in `Handler._get`. `discovery/try_run.py` stays where it is. The model does not write files. |
| Separate | Not started. Repo and job reads stay in `discovery/`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves the URL. |
| UI | Not started in MIG-79. `file_page` later moved in MIG-83 to `studio/claim/try_discovery.py`. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_try_discovery_ui`. 2 tests, OK, 1.450s. Exit code 0. `make test`: 429 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](b477738b-d00e-4202-84bc-c4a38e264348). None. |

The try-discovery file model lives in `studio/claim/`. `Handler._get` still renders `file_page`.

## MIG-80 — move the Claims model

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches GET and POST `/claims`, POST `/claims/{id}`, POST `/claims/{id}/sign`, and POST `/claims/{id}/retire`.

| Field | Record |
| --- | --- |
| Identifier | Claims. GET `/claims` builds the editor. POST `/claims` creates a claim. POST `/claims/{id}` edits it. POST `/claims/{id}/sign` signs it. POST `/claims/{id}/retire` retires it. |
| Baseline | Parent revision `fb7c79942f53dfa321aae7a73d214596e63baf17`. The functions were `app/claims_model.py` `_claims_model`, `_create_claim`, `_update_claim`, `_sign_claim`, and `_retire_claim`. `app/server.py` imported them. |
| Extract | Already done in MIG-24, MIG-25, MIG-26, MIG-27, and MIG-28. This step does not change the function text. |
| Move | `studio/claim/claims_model.py`. Same functions. `app/server.py` imports them from `studio.claim.claims_model`. The URLs stay in `Handler`. The saved, cleared, signed, and retired messages stay in `Handler._get`. The functions still import shared helpers from `app.server` when they run. |
| Separate | Not started. Claim writes stay in `claims/bind.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves the five URLs. |
| UI | Not started. `claims_page` already lives in `studio/claim/claims_page.py`. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_claims_binding_ui tests.test_cover_navigation tests.test_ui_smoke tests.test_review_replace_flow`. 13 tests, OK, 5.938s. Exit code 0. `make test`: 429 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](5032be21-b34a-40f4-9360-5a3656936719). The first read found one Important finding: the Claims editor row and GET `/claims` still called `app.claims_model._claims_model`. Those rows now call `studio.claim.claims_model._claims_model`. A second read found none: [Review](900c8d8f-dd86-4e73-a717-0a60faccb30a). |

The Claims model lives in `studio/claim/`. `Handler._get` still renders `claims_page`. `Handler._post` redirects to the returned URLs.

## MIG-81 — move the Discover model

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches GET `/discover`, GET `/discover/repo`, POST `/discover/repos`, POST `/discover/run`, and POST `/discover/jobs/{id}/abort`.

| Field | Record |
| --- | --- |
| Identifier | Discover. GET `/discover` and GET `/discover/repo` build the packs page. POST `/discover/repos` adds a repository. POST `/discover/run` starts a job. POST `/discover/jobs/{id}/abort` aborts one. |
| Baseline | Parent revision `efc9fc2dea67f36a93e7c90e65fffdf8c490b30d`. The functions were `app/discover_model.py` `_discover_model`, `_add_discover_repo`, `_start_discover`, and `_abort_discover`. `app/server.py` imported them. |
| Extract | Already done in MIG-18, MIG-43, MIG-44, MIG-52, and MIG-58. This step does not change the function text. |
| Move | `studio/claim/discover_model.py`. Same functions. `app/server.py` imports them from `studio.claim.discover_model`. The URLs stay in `Handler`. The functions still import shared helpers from `app.server` when they run. |
| Separate | Not started. Repo and job writes stay in `discovery/`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves the five URLs. |
| UI | Not started in MIG-81. `discover_page` later moved in MIG-84 to `studio/claim/discover_page.py`. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_ui_smoke tests.test_discover_layout tests.test_project_page tests.test_discover_job_abort tests.test_discover_claims_ui tests.test_sys03_door`. 28 tests, OK, 12.131s. Exit code 0. `make test`: 429 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](ecdd76cc-deef-400f-8bd1-c9b5e9c7683d). The first read found one Important finding: the Discover repository POST and Discover run POST rows still said this extract adds no file under `studio/`. Those rows now say the function lives under `studio/claim/`. A second read found none: [Review](af6ad907-5413-444d-ac06-70f559cd971d). |

The Discover model lives in `studio/claim/`. `Handler._get` still renders `discover_page`. `Handler._post` redirects to the returned URLs.

## MIG-82 — move the Check model

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches GET and POST `/check`.

| Field | Record |
| --- | --- |
| Identifier | Check. GET `/check` builds the editor and reads one run result. POST `/check` runs the check and redirects to the returned URL. |
| Baseline | Parent revision `be7f4195e477825c131afef06f7856eea79ffdb3`. The functions were `app/check_model.py` `_check_editor_model`, `_check_report`, and `_run_check`. `app/server.py` imported them. |
| Extract | Already done in MIG-21, MIG-22, and MIG-30. This step does not change the function text. |
| Move | `studio/check/check_model.py`. Same functions. `app/server.py` imports them from `studio.check.check_model`. The URLs stay in `Handler`. `_check_message` stays in `app/server.py`. The model still imports shared helpers from `app.server` when it runs. The Check engine stays in `checks/`. |
| Separate | Not started. Run writes stay in `checks/run.py`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves the two URLs. |
| UI | Not started. `check_page` already lives in `studio/check/check_page.py`. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_check_editor tests.test_sys03_door tests.test_ui_smoke tests.test_chk08_studio tests.test_cover_navigation`. 28 tests, OK, 15.543s. Exit code 0. `make test`: 429 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](4466ba7e-39e5-4d69-b91c-8d1699cd77b2). The first read found one Important finding: the Check view-model row still said `_check_report` is in `app/check_model.py`. That sentence now names `studio/check/check_model.py`. A second read found none: [Review](7f1edc08-578f-4271-803d-73b165d62b0b). |

The Check model lives in `studio/check/`. `Handler._get` still renders `check_page`. `Handler._post` redirects to the returned URL.

## MIG-83 — move the try-discovery HTML

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches GET `/requirements/requirement/{id}/try-discovery/file`.

| Field | Record |
| --- | --- |
| Identifier | Try-discovery HTML. `file_page` renders one candidate file. `dialog_html` renders the dialog on the requirement editor. |
| Baseline | Parent revision `71123b7b363312e65cb46ea7d6a0494055a581df`. The functions were `requirements/ui/try_discovery.py` `file_page` and `dialog_html`. `app/server.py` imported the module. The editor page imported it when it rendered. |
| Extract | The file was already separate from `app/server.py`. This step does not change the function text. |
| Move | `studio/claim/try_discovery.py`. Same functions. `app/server.py` imports `file_page` from `studio.claim.try_discovery`. `studio/pack/pages.py` imports `dialog_html` from there when the editor renders. The URL stays in `Handler`. The module still imports `progress_dialog` from `app.pages`. |
| Separate | Not started. Repo and job reads stay in `discovery/`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves the file URL. |
| UI | This is the Python page move. The button and job poll stay where they are. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_try_discovery_ui tests.test_requirements_ui`. 7 tests, OK, 5.073s. Exit code 0. `make test`: 429 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](20fe2907-21c7-4d0b-a20c-78492b51bd73). None. |

The try-discovery HTML lives in `studio/claim/`. `Handler._get` still returns `file_page`. The editor still includes `dialog_html`.

## MIG-84 — move the Discover page

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches GET `/discover` and GET `/discover/repo`.

| Field | Record |
| --- | --- |
| Identifier | Discover page. `discover_page` renders the product-repo list and the product view. |
| Baseline | Parent revision `f588463dffd911555d623c65a755181ecaa783dd`. The function was `claims/ui/pages.py` `discover_page`. `app/server.py` imported that module. |
| Extract | The file was already separate from `app/server.py`. This step does not change the function text. |
| Move | `studio/claim/discover_page.py`. Same functions. `app/server.py` imports `discover_page` from `studio.claim.discover_page`. The URLs stay in `Handler`. The module still imports `page`, `progress_dialog`, and `repo_config_panel` from `app.pages`. |
| Separate | Not started. Repo and job reads stay in `discovery/`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves the two URLs. |
| UI | This is the Python page move. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_discover_layout tests.test_ui_smoke tests.test_project_page tests.test_discover_claims_ui`. 10 tests, OK, 4.254s. Exit code 0. `make test`: 429 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](60ca677b-d93f-4494-9393-6fd8299835bc). None. |

The Discover page lives in `studio/claim/`. `Handler._get` still returns `discover_page`.

## MIG-85 — move the researcher HTML

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still calls `claims/ui/http.py`, which renders these pages.

| Field | Record |
| --- | --- |
| Identifier | Researcher HTML. `overview_page`, `requirement_page`, and `file_page` render `/discover/claims`, `/discover/claims/{id}`, and `/discover/claims/{id}/file`. |
| Baseline | Parent revision `383082c7b4b0631418f978a983c3c626940c24e6`. The functions were `claims/ui/researcher.py`. `claims/ui/http.py` imported the module. |
| Extract | The file was already separate from `app/server.py`. This step does not change the function text. |
| Move | `studio/claim/researcher.py`. Same functions. `claims/ui/http.py` imports it from `studio.claim`. The tests that import `overview_page` and `requirement_page` import them from `studio.claim.researcher`. The URLs stay in `claims/ui/http.py`. The module still imports `page` from `app.pages`. |
| Separate | Not started. Claim writes stay in `claims/bind.py`. `claims/ui/http.py` stays. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still calls `handle_get` and `handle_post`. |
| UI | This is the Python page move. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_discover_claims_ui tests.test_claims_binding_ui tests.test_rev03_review`. 48 tests, OK, 25.851s. Exit code 0. The `studio.claim` import in `claims/ui/http.py` was then placed after the other local packages. `make test` on that text: 429 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | [Review](37c094d0-32ed-43e2-bf93-387b0c969e8d). Critical none. Important none. Minor none. |

The researcher HTML lives in `studio/claim/`. `claims/ui/http.py` still calls it. The old server still dispatches those URLs.

## MIG-86 — move the pack-editor HTML

**Status:** move gate passed. Separate, Pydantic, FastAPI, and TypeScript are not this step. The old server still dispatches the URLs. Stage 3 waits until after EP-11.

| Field | Record |
| --- | --- |
| Identifier | Pack-editor HTML. `documents_page`, `catalog_page`, `source_page`, `extract_review_page`, `copy_page`, `export_page`, `compare_page`, `consolidate_page`, `editor_page`, and `job_fragment`. |
| Baseline | Parent revision `5ab30f10f623115e0cbf3782692a0ee68fb14467`. The functions were `requirements/ui/pages.py`. `publication_page`, `_seal_form`, and `_publish_form` were in that same file. |
| Extract | The file was already separate from `app/server.py`. This step does not change the function text. The three Publish functions moved to `requirements/ui/publication_page.py` with the same text. |
| Move | `studio/pack/pages.py` for the pack pages. `requirements/ui/publication_page.py` for the legacy Publish page. That page imports `_flash`, `_reading_block`, and `_coverage_label` from `studio.pack.pages`. It is not in `studio/`. |
| Separate | Not started. Stage 3 waits until after EP-11. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches the URLs. |
| UI | This is the Python page move. Publish is not rebuilt. ZIP export is VL-02 in EP-11. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_ui tests.test_cover_navigation tests.test_requirements_export tests.test_requirements_publish tests.test_requirements_compare_apply tests.test_requirements_consolidate_apply tests.test_requirements_inspect tests.test_pilot_pack_selection`. 53 tests, OK, 13.245s. Exit code 0. `make test`: 429 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Not a separate read. Tests are the gate for this step. |

The pack-editor HTML lives in `studio/pack/`. The legacy Publish page stays in `requirements/ui/publication_page.py`. The old server still dispatches the URLs.

## MIG-87 — Studio Check run calls the Curbcheck API

**Status:** separate gate passed for this one call. The Check engine is still `checks.run.run_and_write`. Studio Check no longer imports that name. Path helpers stay in `checks.run`. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | POST `/check` when `action` is `check`. The run that writes a Run Result. |
| Baseline | Parent revision `197be14`. `studio/check/check_model.py` `_run_check` called `checks.run.run_and_write`. |
| Extract | Not this step. The handler was already outside `app/server.py`. |
| Move | Not this step. The model already lives in `studio/check/`. |
| Separate | `curbcheck/api.py` exports `run_and_write`. That name is the function in `checks.run`. `_run_check` imports it from `curbcheck.api`. No second execution path. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches POST `/check`. |
| UI | Not started. The Check page stays the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_chk08_studio.CurbcheckApiTest tests.test_chk08_studio.InventoryTest tests.test_check_editor tests.test_ui_smoke`. 5 tests, OK. `make test`: 532 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `1e26d57` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

`_run_check` still imports `new_run_result_path` and `results_dir` from `checks.run`. Those are not this call.

## MIG-88 — Studio Check exit code calls the Curbcheck API

**Status:** separate gate passed for this one call. `process_exit_code` is still `checks.run.process_exit_code`. Studio Check no longer imports that name. Path helpers stay in `checks.run`. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | GET `/check` when a saved Run Result is shown and the query has no `exit`. The exit code read from that result. |
| Baseline | Parent revision `d7707ff`. `studio/check/check_model.py` `_check_report` called `checks.run.process_exit_code`. |
| Extract | Not this step. The handler was already outside `app/server.py`. |
| Move | Not this step. The model already lives in `studio/check/`. |
| Separate | `curbcheck/api.py` exports `process_exit_code`. That name is the function in `checks.run`. `_check_report` imports it from `curbcheck.api`. No second exit-code rule. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches GET `/check`. |
| UI | Not started. The Check page stays the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_chk08_studio.CurbcheckApiTest tests.test_chk08_studio.InventoryTest tests.test_check_editor tests.test_ui_smoke`. 6 tests, OK. `make test`: 533 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `3d0d292` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-89 — Studio Check result path calls the Curbcheck API

**Status:** separate gate passed for this path pair. Both names are still the functions in `checks.run`. `_run_check` no longer imports `checks.run`. The editor still imports `packs_dir` and `_pack_version_dir` from `checks.run` to list Pack directories. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | POST `/check` when `action` is `check`. The directory and file name of the new Run Result. |
| Baseline | Parent revision `3d0d292`. `studio/check/check_model.py` `_run_check` called `checks.run.new_run_result_path` and `checks.run.results_dir`. |
| Extract | Not this step. The handler was already outside `app/server.py`. |
| Move | Not this step. The model already lives in `studio/check/`. |
| Separate | `curbcheck/api.py` exports `new_run_result_path` and `results_dir`. Those names are the functions in `checks.run`. `_run_check` imports them from `curbcheck.api`. No second path rule. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches POST `/check`. |
| UI | Not started. The Check page stays the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_chk08_studio.CurbcheckApiTest tests.test_chk08_studio.InventoryTest tests.test_check_editor tests.test_ui_smoke`. 7 tests, OK. `make test`: 534 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `08814dd` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-90 — Studio Check Pack list calls the Curbcheck API

**Status:** the Pack list uses the public names. Both are still the functions in `checks.run`. Studio Check no longer imports `checks.run`. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | GET `/check` for a registered repository. The Pack directories listed from that repository's configured Packs. |
| Baseline | Parent revision `08814dd`. `studio/check/check_model.py` imported `packs_dir` and `_pack_version_dir` from `checks.run`. |
| Extract | Not this step. The handler was already outside `app/server.py`. |
| Move | Not this step. The model already lives in `studio/check/`. |
| Separate | `curbcheck/api.py` exports `packs_dir` and `_pack_version_dir`. Those names are the functions in `checks.run`. The Check model imports them from `curbcheck.api`. No second directory rule. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches GET `/check`. |
| UI | Not started. The Check page stays the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_chk08_studio.CurbcheckApiTest tests.test_chk08_studio.InventoryTest tests.test_check_editor tests.test_ui_smoke`. 8 tests, OK. `make test`: 535 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `04f198a` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-91 — Requirement editor Packs directory calls the Curbcheck API

**Status:** the editor reads the Packs directory through the public name. That name is still `checks.run.packs_dir`. The editor no longer imports `checks.run`. Both Compare apply posts call the same function. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | The open repository's Packs directory returned with the publisher namespace base. Requirement save and both Compare apply posts use it when they take ownership. |
| Baseline | Parent revision `04f198a`. `studio/pack/requirement_editor.py` `_namespace_base_for_edit` imported `packs_dir` from `checks.run`. |
| Extract | Not this step. The handler was already outside `app/server.py`. |
| Move | Not this step. The editor already lives in `studio/pack/`. |
| Separate | `_namespace_base_for_edit` imports `packs_dir` from `curbcheck.api`. That name is the function in `checks.run`. No second directory rule. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches the save and apply posts. |
| UI | Not started. The Requirement and Compare pages stay the Python pages. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_chk08_studio.CurbcheckApiTest tests.test_chk08_studio.InventoryTest tests.test_check_editor tests.test_ui_smoke`. 9 tests, OK. `make test`: 536 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `0e53385` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-92 — Coverage mark results directory calls the Curbcheck API

**Status:** the coverage mark reads the results directory through the public name. That name is still `checks.run.results_dir`. `claims/ui/coverage.py` no longer imports `checks.run`. Cover stays in `claims/ui/`. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | The results directory read when the coverage mark loads the latest Run Result. |
| Baseline | Parent revision `0e53385`. `claims/ui/coverage.py` `load_run` imported `results_dir` from `checks.run`. |
| Extract | Not this step. Cover was already outside `app/server.py`. |
| Move | Not this step. Cover stays in `claims/ui/coverage.py`. |
| Separate | `load_run` imports `results_dir` from `curbcheck.api`. That name is the function in `checks.run`. No second directory rule. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves the page that shows the mark. |
| UI | Not started. The coverage mark stays the Python presentation. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_chk08_studio.CurbcheckApiTest tests.test_chk08_studio.InventoryTest tests.test_check_editor tests.test_ui_smoke`. 10 tests, OK. `make test`: 537 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `be33966` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-93 — Sample snapshot exit code calls the Curbcheck API

**Status:** the sample snapshot reads the exit code through the public name. That name is still `checks.run.process_exit_code`. `workflow.py` no longer imports `checks.run`. The demo requirement page still calls `snapshot`. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | The exit code in the sample-workspace snapshot. The demo requirement page reads that snapshot. |
| Baseline | Parent revision `be33966`. `workflow.py` imported `process_exit_code` from `checks.run`. |
| Extract | Not this step. The snapshot was already outside `app/server.py`. |
| Move | Not this step. `workflow.py` stays. |
| Separate | `workflow.py` imports `process_exit_code` from `curbcheck.api`. That name is the function in `checks.run`. No second exit-code rule. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves the demo requirement page. |
| UI | Not started. The demo requirement page stays the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_chk08_studio.CurbcheckApiTest tests.test_chk08_studio.InventoryTest tests.test_check_editor tests.test_ui_smoke`. 11 tests, OK. `make test`: 538 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `ca20ced` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-94 — Claim binding Pack directory calls the Curbcheck API

**Status:** Claim binding reads the Pack directory through the public names. Both are still the functions in `checks.run`. `claims/impact.py` no longer imports `checks.run`. A timestamp still opens the named working copy and does not use these functions. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | The repository Requirement found by namespace, Pack id, and Requirement id when no timestamp names a working copy. |
| Baseline | Parent revision `ca20ced`. `claims/impact.py` `requirement_for_binding` imported `packs_dir` and `_pack_version_dir` from `checks.run`. |
| Extract | Not this step. The lookup was already outside `app/server.py`. |
| Move | Not this step. `claims/impact.py` stays. |
| Separate | `requirement_for_binding` imports `packs_dir` and `_pack_version_dir` from `curbcheck.api`. Those names are the functions in `checks.run`. No second directory rule. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still serves the pages that bind a Claim. |
| UI | Not started. The Claim pages stay the Python pages. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_chk08_studio.CurbcheckApiTest tests.test_chk08_studio.InventoryTest tests.test_check_editor tests.test_ui_smoke`. 12 tests, OK. `make test`: 539 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `d7727b7` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-95 — Review resolution directories call the Curbcheck API

**Status:** Review resolution reads the Pack and Claim directories through the public names. All three are still the functions in `checks.run`. `studio/review/resolve.py` no longer imports `checks.run`. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | The Pack and Claim files Review reads when it resolves the Requirement and Claim a Run Result recorded. |
| Baseline | Parent revision `d7727b7`. `studio/review/resolve.py` imported `_pack_version_dir`, `claims_dir`, and `packs_dir` from `checks.run`. |
| Extract | Not this step. Resolution was already outside `app/server.py`. |
| Move | Not this step. Resolution already lives in `studio/review/`. |
| Separate | `curbcheck/api.py` exports `claims_dir`. `resolve.py` imports `claims_dir`, `packs_dir`, and `_pack_version_dir` from `curbcheck.api`. Those names are the functions in `checks.run`. No second directory rule. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches Review. |
| UI | Not started. The Review page stays the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_chk08_studio.CurbcheckApiTest tests.test_chk08_studio.InventoryTest tests.test_check_editor tests.test_ui_smoke`. 13 tests, OK. `make test`: 540 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `ccab567` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-96 — Pack sources directories call the Curbcheck API

**Status:** the Pack sources model reads its directories through the public names. All five are still the functions in `checks.run`. `studio/pack/documents_model.py` no longer imports `checks.run`. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | The Pack, Claim, result, and report directories used by the Pack sources model and the pack-document POST. |
| Baseline | Parent revision `ccab567`. `studio/pack/documents_model.py` imported `_pack_version_dir`, `claims_dir`, `packs_dir`, `reports_dir`, and `results_dir` from `checks.run`. |
| Extract | Not this step. The model was already outside `app/server.py`. |
| Move | Not this step. The model already lives in `studio/pack/`. |
| Separate | `curbcheck/api.py` exports `reports_dir`. The model imports that name and the four already exported directory names from `curbcheck.api`. Those names are the functions in `checks.run`. No second directory rule. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches the Pack sources GET and the pack-document POST. |
| UI | Not started. The Pack sources page stays the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_chk08_studio.CurbcheckApiTest tests.test_chk08_studio.InventoryTest tests.test_check_editor tests.test_ui_smoke`. 14 tests, OK. `make test`: 541 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `a31cf3f` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-97 — Open repository directories call the Curbcheck API

**Status:** the open-repository door reads its directories through the public names. All five are still the functions in `checks.run`. `discovery/door.py` no longer imports `checks.run`. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | The open repository's Pack, Claim, result, and report directories, and the Pack version directory used for a Pack's display name and Requirement list. |
| Baseline | Parent revision `a31cf3f`. `discovery/door.py` imported `claims_dir`, `packs_dir`, `reports_dir`, `results_dir`, and `_pack_version_dir` from `checks.run`. |
| Extract | Not this step. The door was already outside `app/server.py`. |
| Move | Not this step. `discovery/door.py` stays. |
| Separate | The door imports those five names from `curbcheck.api`. Those names are the functions in `checks.run`. No second directory rule. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still reads the open repository through this door. |
| UI | Not started. Pages that show the open repository stay the Python pages. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_chk08_studio.CurbcheckApiTest tests.test_chk08_studio.InventoryTest tests.test_check_editor tests.test_ui_smoke`. 15 tests, OK. `make test`: 542 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `f30aa0f` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-98 — Review model calls the Curbcheck API

**Status:** the Review model reads its directories and selected Requirement ids through the public names. All five are still the functions in `checks.run`. `app/review_model.py` no longer imports `checks.run`. The file stays in `app/`. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | The result directory, report directory, Pack directory, and selected Requirement ids used when Review shows a run, compiles a report, or lists unchecked Requirements. |
| Baseline | Parent revision `f30aa0f`. `app/review_model.py` imported `_pack_version_dir`, `packs_dir`, `reports_dir`, `results_dir`, and `selected_requirement_ids` from `checks.run`. |
| Extract | Not this step. The model was already outside the HTTP handler. |
| Move | Not this step. `app/review_model.py` stays. |
| Separate | `curbcheck/api.py` exports `selected_requirement_ids`. The model imports that name and the four directory names from `curbcheck.api`. Those names are the functions in `checks.run`. No second selection rule. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches Review. |
| UI | Not started. The Review page stays the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_chk08_studio.CurbcheckApiTest tests.test_chk08_studio.InventoryTest tests.test_check_editor tests.test_ui_smoke`. 16 tests, OK. `make test`: 543 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `4a5c784` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-99 — HTTP server Pack directories call the Curbcheck API

**Status:** the HTTP server reads Pack directories through the public names. All three are still the functions in `checks.run`. `app/server.py` no longer imports `checks.run`. FastAPI is not this step.

| Field | Record |
| --- | --- |
| Identifier | The Pack directories the server reads for report sources and when it locates a repository Pack. The same import names `claims_dir`. |
| Baseline | Parent revision `4a5c784`. `app/server.py` imported `_pack_version_dir`, `claims_dir`, and `packs_dir` from `checks.run`. |
| Extract | Not this step. The server stays the HTTP adapter. |
| Move | Not this step. `app/server.py` stays. |
| Separate | The server imports those three names from `curbcheck.api`. Those names are the functions in `checks.run`. No second directory rule. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches every route. |
| UI | Not started. The pages stay the Python pages. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_chk08_studio.CurbcheckApiTest tests.test_chk08_studio.InventoryTest tests.test_check_editor tests.test_ui_smoke`. 17 tests, OK. `make test`: 544 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `a8f34bf` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

`checks/__main__.py` stays on the engine. It imports `new_run_result_path`, `results_dir`, and `run_repository` from `checks.run`. Moving that import to `curbcheck.api` would make the engine package depend on the API package that imports the engine. The CLI moves to `curbcheck/cli.py` later, and that file calls `curbcheck.api`. Tests still import `checks.run` when they compare the API with the engine.

## MIG-100 — Review compile calls the Compile backend

**Status:** POST `/review/compile` assembles and writes the report through `studio.compile.impl`. Both names are still the functions in `review.compile`. Decision and signature stay on `review.compile`. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | POST `/review/compile`. The unsigned report assembled from the selected Run Result and written under the repository's reports directory. |
| Baseline | Parent revision `a8f34bf`. `app/review_model.py` `_compile_review` called `review.compile.compile_report` and `review.compile.write_report`. |
| Extract | Not this step. The handler was already outside `app/server.py`. |
| Move | Not this step. The Review model stays in `app/review_model.py`. |
| Separate | `studio/compile/impl/` exports `compile_report` and `write_report`. Those names are the functions in `review.compile`. `_compile_review` imports them from `studio.compile.impl`. No second assembly rule. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches POST `/review/compile`. |
| UI | Not started. The Review page stays the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_review_compile tests.test_ui_smoke`. 13 tests, OK. `make test`: 545 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `e6eae0f` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-101 — Report assembly bodies live in Compile

**Status:** `compile_report`, `validate_report`, and `write_report` are defined in `studio/compile/impl/report.py`. `review.compile` re-exports those same objects. Decision and signature are still defined in `review.compile`. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | The report assembled from a Run Result, the validation of that report, and the write of the validated report. |
| Baseline | Parent revision `e6eae0f`. The three functions were defined in `review/compile.py`. `studio.compile.impl` re-exported `compile_report` and `write_report`. |
| Extract | Not this step. The handler was already outside `app/server.py`. |
| Move | The three function bodies, and the helpers only they use, live in `studio/compile/impl/report.py`. |
| Separate | `review.compile` imports the three names from `studio.compile.impl`. Callers of `review.compile` still receive those objects. No second assembly rule. `record_decision` and `sign_report` stay defined in `review.compile`. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches POST `/review/compile`. |
| UI | Not started. The Review page stays the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_review_compile tests.test_ui_smoke`. 13 tests, OK. `make test`: 545 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `04a45ec` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-102 — Report load and replace live in Compile

**Status:** `load_report` and `replace_saved_report` are defined in `studio/compile/impl/report.py`. `review.compile` re-exports those same objects. Decision and signature are still defined in `review.compile`. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Reading a saved review report, and replacing that file with an unsigned report after confirmation. |
| Baseline | Parent revision `04a45ec`. Both functions were defined in `review/compile.py`. |
| Extract | Not this step. The handler was already outside `app/server.py`. |
| Move | Both function bodies live in `studio/compile/impl/report.py`. |
| Separate | `review.compile` imports both names from `studio.compile.impl`. Callers of `review.compile` still receive those objects. No second load or replace rule. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches Review. |
| UI | Not started. The Review page stays the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_review_compile tests.test_ui_smoke`. 13 tests, OK. `make test`: 545 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `e88b140` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-103 — Review decision and signature live in Review

**Status:** `record_decision`, `sign_report`, `save_report_decision`, `save_report_signature`, and `read_report_signature` are defined in `studio/review/impl/decision.py`. `review.compile` re-exports those same objects. Report assembly stays in Compile. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | The human decision on a saved review report, the signature of that report, and the reading of that signature. |
| Baseline | Parent revision `e88b140`. The five functions were defined in `review/compile.py`. |
| Extract | Not this step. The handler was already outside `app/server.py`. |
| Move | The five function bodies live in `studio/review/impl/decision.py`. |
| Separate | `review.compile` imports the five names from `studio.review.impl`. Callers of `review.compile` still receive those objects. No second decision or signature rule. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches POST `/review` and POST `/review/sign`. |
| UI | Not started. The Review page stays the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_review_compile tests.test_ui_smoke`. 14 tests, OK. `make test`: 546 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `ca0110e` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-104 — PDF renderer lives in Compile

**Status:** `compile_pdf` is defined in `studio/compile/impl/pdf.py`. `compile/pdf.py` re-exports that same function. `compile-pdf.py` still calls `compile.cli`, which still imports `compile.pdf`. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | `compile-pdf.py --report --out`. The PDF rendered from a saved review report. |
| Baseline | Parent revision `ca0110e`. `compile_pdf` was defined in `compile/pdf.py`. |
| Extract | Not this step. There is no HTTP route for PDF. |
| Move | The renderer body lives in `studio/compile/impl/pdf.py`. |
| Separate | `compile/pdf.py` imports `compile_pdf` from `studio.compile.impl.pdf`. No second renderer. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. No PDF route exists. |
| UI | Not started. No PDF page exists. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_compile_pdf`. 12 tests, OK. `make test`: 547 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `a5c3001` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-105 — PDF command lives in Compile

**Status:** `main` is defined in `studio/compile/cli.py`. `compile/cli.py` re-exports that same function. `compile-pdf.py` still imports `compile.cli`. The command still calls `compile.pdf.compile_pdf`. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | `compile-pdf.py --report --out`. The command that renders the PDF. |
| Baseline | Parent revision `a5c3001`. `main` was defined in `compile/cli.py`. |
| Extract | Not this step. There is no HTTP route for PDF. |
| Move | The command body lives in `studio/compile/cli.py`. |
| Separate | `compile/cli.py` imports `main` from `studio.compile.cli`. No second command. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. No PDF route exists. |
| UI | Not started. No PDF page exists. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_compile_pdf`. 13 tests, OK. `make test`: 548 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `29a9acc` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-106 — Review read model lives in Review

**Status:** the read model is defined in `studio/review/impl/present.py`. `review/present.py` re-exports those same names. Decision and signature stay in `studio/review/impl/decision.py`. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | The grouped reading of a raw Run Result and of a compiled report. No HTML. |
| Baseline | Parent revision `29a9acc`. The functions were defined in `review/present.py`. |
| Extract | Not this step. The handler was already outside `app/server.py`. |
| Move | The read-model bodies live in `studio/review/impl/present.py`. |
| Separate | `review/present.py` imports the public names from `studio.review.impl.present`. Callers still receive those objects. No second reading. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches GET `/review`. |
| UI | Not started. The Review page stays the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_review_compile`. 13 tests, OK. `make test`: 549 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `02c9e4d` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-107 — Report inspection lives in Review

**Status:** `same_run` and `unchecked_requirement_ids` are defined in `studio/review/impl/present.py`. `review.compile` and `review.present` re-export those same objects. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Whether a saved report is the selected Run Result, and which selected Requirement ids have no row in that report. |
| Baseline | Parent revision `02c9e4d`. Both functions were defined in `review/compile.py`. |
| Extract | Not this step. The handler was already outside `app/server.py`. |
| Move | Both function bodies live in `studio/review/impl/present.py`. |
| Separate | `review.compile` imports both names from `studio.review.impl.present`. Callers of `review.compile` still receive those objects. No second comparison. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches GET `/review`. |
| UI | Not started. The Review page stays the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_review_compile`. 14 tests, OK. `make test`: 550 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `992c09b` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-108 — Shared review sentences

**Status:** `worktree_sentence`, `NOT_A_LEGAL_CONCLUSION`, and `NO_CRA_FIELD` are defined in `studio/common/presentation.py`. `review.compile` re-exports those same objects. They are not stored on the report. `durable_report_path` stays defined in `review/compile.py` for this step. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | The sentences the Review page and the PDF show beside a run. They are not report fields. |
| Baseline | Parent revision `992c09b`. The two constants and `worktree_sentence` were defined in `review/compile.py`. |
| Extract | Not this step. The pages were already outside `app/server.py`. |
| Move | The sentences live in `studio/common/presentation.py`. |
| Separate | `review.compile` imports the three names from `studio.common.presentation`. The Review page and the PDF still import them from `review.compile` and receive the same objects. No second wording. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. The report schema is unchanged. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches Review. |
| UI | Not started. The Review page stays the Python page. No template engine. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_review_compile tests.test_compile_pdf`. 28 tests, OK. `make test`: 551 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `d88cf69` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-109 — Fixed Review report path

**Status:** `durable_report_path` is defined in `studio/review/impl/path.py`. `review.compile` re-exports that same function. The path is still `docs/reports/review-report.json`. It is not Compile's configured output directory. `review/gitseal.py` stays the shared signature reading. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | The conventional Review report path inside a product repository. |
| Baseline | Parent revision `d88cf69`. `durable_report_path` was defined in `review/compile.py`. |
| Extract | Not this step. The handler was already outside `app/server.py`. |
| Move | The function body lives in `studio/review/impl/path.py`. |
| Separate | `review.compile` imports `durable_report_path` from `studio.review.impl.path`. `app/server.py` and `workflow.py` still import it from `review.compile` and receive the same object. No second path. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. The path string is unchanged. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches Review. |
| UI | Not started. The Review page stays the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_review_compile`. 16 tests, OK. `make test`: 552 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `4678741` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-110 — Dated compiled-report path

**Status:** `_new_review_report_path` and `_new_dated_json` are defined in `studio/compile/impl/path.py`. `_compile_review` calls that same path function, then `write_report`. The file name is still `review-report_YYYYMMDDTHHMMSSZ.json` under the configured reports directory. Review's fixed `docs/reports/review-report.json` path is unchanged. `review/gitseal.py` stays the shared signature reading. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | The next compiled review-report file under the configured reports directory. |
| Baseline | Parent revision `4678741`. Both functions were defined in `app/review_model.py`. |
| Extract | Not this step. The compile POST was already outside `app/server.py`. |
| Move | The path bodies live in `studio/compile/impl/path.py`. |
| Separate | `_compile_review` imports `_new_review_report_path` from `studio.compile.impl.path`. No second naming rule. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. The file name and the one-second retry are unchanged. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches the compile POST. |
| UI | Not started. The Review page stays the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_review_compile`. 17 tests, OK. `make test`: 553 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `edcf646` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-111 — Saved report listing and confinement

**Status:** `_dated_entries` and `_confined_review_report_path` are defined in `studio/review/impl/saved.py`. `app/review_model.py` calls those same functions. A requested report must still be a `review-report_*.json` file inside the configured reports directory; otherwise the latest file there is used. The Review page still lists run results with the same lister. `review/gitseal.py` stays the shared signature reading. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | The saved reports a reviewer can open, and the report a decision or signature applies to. |
| Baseline | Parent revision `edcf646`. Both functions were defined in `app/review_model.py`. |
| Extract | Not this step. The Review GET and POSTs were already outside `app/server.py`. |
| Move | The function bodies live in `studio/review/impl/saved.py`. |
| Separate | `app/review_model.py` imports both names from `studio.review.impl.saved`. No second listing and no second confinement. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. The file-name rule is unchanged. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches Review. |
| UI | Not started. The Review page stays the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_review_compile`. 18 tests, OK. `make test`: 554 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `35fff5d` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-112 — Review GET model

**Status:** the Review GET model is defined in `studio/review/model.py`. `app/review_model.py` calls that same `_review_view` and still returns the page. Compile, decision, and signature keep the responsibilities already moved. `review/gitseal.py` stays the shared signature reading. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | The Review page's reading of the open repository, the selected run, and the selected report. |
| Baseline | Parent revision `35fff5d`. The GET model was defined in `app/review_model.py`. |
| Extract | Not this step. GET `/review` was already outside `app/server.py`. |
| Move | The GET-model bodies live in `studio/review/model.py`. |
| Separate | `app/review_model.py` imports `_review_view` from `studio.review.model`. `_review_get` still passes that result to the existing page. No second reading. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches Review. The compile, decision, and sign adapters stay in `app/review_model.py`. |
| UI | Not started. The Review page stays the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_review_compile tests.test_chk08_studio`. 36 tests, OK. `make test`: 555 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `b5d25e5` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-113 — Registered source catalog

**Status:** the catalog operations are defined in `studio/pack/impl/catalog.py`. `requirements/catalog.py` re-exports those same objects. Production Studio paths no longer create, read, or write a workspace catalog file. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | The registered regulatory sources shown by the Requirements catalog. |
| Baseline | Parent revision `b5d25e5`. The operations were defined in `requirements/catalog.py`. |
| Extract | Not this step. The catalog page and POST were already outside `app/server.py`. |
| Move | The module body lives in `studio/pack/impl/catalog.py`. |
| Separate | `requirements/catalog.py` imports the same names from `studio.pack.impl.catalog`. Existing callers still import `requirements.catalog`. No second catalog. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. Production Studio paths no longer create, read, or write a workspace catalog file. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches the catalog routes. |
| UI | Not started. The Requirements pages stay Python. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_catalog`. 3 tests, OK. `make test`: 556 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `4af5fda` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-114 — Requirement editing

**Status:** the editing operations are defined in `studio/pack/impl/editing.py`. `requirements/editing.py` re-exports those same objects. A changed payload still loses `signed`. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Human edits, Requirement publish, and the Pack-directory seal. |
| Baseline | Parent revision `4af5fda`. The operations were defined in `requirements/editing.py`. |
| Extract | Not this step. The editor was already outside `app/server.py`. |
| Move | The module body lives in `studio/pack/impl/editing.py`. |
| Separate | `requirements/editing.py` imports the same names from `studio.pack.impl.editing`. Existing callers still import `requirements.editing`. No second editor. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches the editor routes. |
| UI | Not started. The Requirements pages stay Python. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_m1_requirement`. 9 tests, OK. `make test`: 557 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `fd782c2` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-115 — Pack working copies

**Status:** the working-copy operations are defined in `studio/pack/impl/workspace.py`. `requirements/workspace.py` re-exports those same objects. A new extraction still allocates a directory. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Dated Pack working copies, selection, publish, and export. |
| Baseline | Parent revision `fd782c2`. The operations were defined in `requirements/workspace.py`. |
| Extract | Not this step. The Pack pages were already outside `app/server.py`. |
| Move | The module body lives in `studio/pack/impl/workspace.py`. |
| Separate | `requirements/workspace.py` imports the same names from `studio.pack.impl.workspace`. Existing callers still import `requirements.workspace`. No second working-copy store. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches the Pack routes. |
| UI | Not started. The Requirements pages stay Python. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_publish tests.test_requirements_export`. 39 tests, OK. `make test`: 558 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `b058874` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-116 — Copy comparison

**Status:** the comparison operations are defined in `studio/pack/impl/compare.py`. `requirements/compare.py` re-exports those same objects. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Copy diff, field transfer, and extraction review. |
| Baseline | Parent revision `b058874`. The operations were defined in `requirements/compare.py`. |
| Extract | Not this step. The compare page was already outside `app/server.py`. |
| Move | The module body lives in `studio/pack/impl/compare.py`. |
| Separate | `requirements/compare.py` imports the same names from `studio.pack.impl.compare`. Existing callers still import `requirements.compare`. No second comparison. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches the compare routes. |
| UI | Not started. The Requirements pages stay Python. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_compare`. 12 tests, OK. `make test`: 559 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `ee6e57b` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-117 — Consolidation

**Status:** the consolidation operations are defined in `studio/pack/impl/consolidate.py`. `requirements/consolidate.py` re-exports those same objects. A merge still happens only after confirmation. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Locator suggestions and the explicit merge of overlapping Requirements. |
| Baseline | Parent revision `ee6e57b`. The operations were defined in `requirements/consolidate.py`. |
| Extract | Not this step. The consolidate page was already outside `app/server.py`. |
| Move | The module body lives in `studio/pack/impl/consolidate.py`. |
| Separate | `requirements/consolidate.py` imports the same names from `studio.pack.impl.consolidate`. Existing callers still import `requirements.consolidate`. No second merge. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches the consolidate routes. |
| UI | Not started. The Requirements pages stay Python. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_consolidate`. 4 tests, OK. `make test`: 560 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `122c57c` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-118 — Extract jobs

**Status:** the extract-job operations are defined in `studio/pack/impl/jobs.py`. `requirements/jobs.py` re-exports those same objects. Job files stay operational state, not Pack contents. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | An extract job: start, progress, abort, and the log cap. |
| Baseline | Parent revision `122c57c`. The operations were defined in `requirements/jobs.py`. |
| Extract | Not this step. The extract POST and abort were already outside `app/server.py`. |
| Move | The module body lives in `studio/pack/impl/jobs.py`. |
| Separate | `requirements/jobs.py` imports the same names from `studio.pack.impl.jobs`. Existing callers still import `requirements.jobs`. No second job runner. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches extract jobs. |
| UI | Not started. The Requirements pages stay Python. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_jobs`. 7 tests, OK. `make test`: 561 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `d548796` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-119 — Extract package

**Status:** the extract Python modules are defined in `studio/pack/impl/extract/`. `requirements/extract/` re-exports those same objects. Adapter JSON, prompts, guidance, and official XML stay in `requirements/extract/` because the code reads them from that installed path. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Adapters, Formex, producers, the revise loop, and assembly. |
| Baseline | Parent revision `d548796`. The Python modules were defined in `requirements/extract/`. |
| Extract | Not this step. Extract pages were already outside `app/server.py`. |
| Move | The Python module bodies live in `studio/pack/impl/extract/`. |
| Separate | Each `requirements/extract` module imports the same names from `studio.pack.impl.extract`. Existing callers still import `requirements.extract`. No second extractor. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. Data paths are unchanged. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches extract. |
| UI | Not started. The Requirements pages stay Python. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_requirements_ui.RepoPackSectionsTest.test_extract_of_a_repo_pack_is_accepted_into_that_pack tests.test_requirements_ui.RequirementsUiTest.test_catalog_edit_sign_publish_and_extract tests.test_requirements_extract tests.test_xml_adapters`. 20 tests, OK. `make test`: 562 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `357047c` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-120 — Claim binding

**Status:** the binding operations are defined in `studio/claim/impl/bind.py`. `claims/bind.py` re-exports those same objects. Binding still does not rewrite the Requirement. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Build, rebind, retire, sign, and configured create of a Claim. |
| Baseline | Parent revision `357047c`. The operations were defined in `claims/bind.py`. |
| Extract | Not this step. The Claims editor was already outside `app/server.py`. |
| Move | The module body lives in `studio/claim/impl/bind.py`. |
| Separate | `claims/bind.py` imports the same names from `studio.claim.impl.bind`. Existing callers still import `claims.bind`. No second binding. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches Claims. `claims/ui/http.py` stays until a router exists. |
| UI | Not started. The Claims pages stay Python. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_m3_claims tests.test_claim_workflow tests.test_create_configured_claims`. 10 tests, OK. `make test`: 563 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `d1516e5` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-121 — Discovery domain

**Status:** `search`, `jobs`, `feedback`, `repos`, `assess`, `try_run`, and `present` are defined in `studio/claim/impl/`. `discovery/` re-exports those same objects. `discovery/door.py`, `discovery/studio.py`, `discovery/browse.py`, and `discovery/browse_ui.py` stay. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | Repository search, discovery jobs, feedback, assessment, try-run, and the discovery reading. |
| Baseline | Parent revision `d1516e5`. The operations were defined in `discovery/`. |
| Extract | Not this step. Discover pages were already outside `app/server.py`. |
| Move | The module bodies live in `studio/claim/impl/`. |
| Separate | Each old module imports the same names from `studio.claim.impl`. Existing callers still import `discovery`. No second search. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches Discover. |
| UI | Not started. The browse dialog and Discover pages stay Python. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_m2_discovery tests.test_discovery_assess tests.test_discover_layout`. 12 tests, OK. `make test`: 564 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | `0f61437` on `daniel/post-pilot-fixes-1`. |
| Review | Not a separate read. Tests are the gate for this step. |

## MIG-122 — Coverage mark

**Status:** the coverage mark is defined in `studio/claim/impl/coverage.py`. `claims/ui/coverage.py` re-exports those same objects. It still answers which paths a passed Claim covers and does not write Claims. `checks/__main__.py` is unchanged. Pydantic, FastAPI, and TypeScript are not this step.

| Field | Record |
| --- | --- |
| Identifier | The paths a passed Claim covers in the selected Check run. |
| Baseline | Parent revision `0f61437`. The operations were defined in `claims/ui/coverage.py`. |
| Extract | Not this step. The Review page was already outside `app/server.py`. |
| Move | The module body lives in `studio/claim/impl/coverage.py`. |
| Separate | `claims/ui/coverage.py` imports the same names from `studio.claim.impl.coverage`. Existing callers still import `claims.ui.coverage`. No second coverage mark. |
| Boundary | Not applicable. No Packs v2 or Pydantic change. |
| HTTP | Not started. Old `ThreadingHTTPServer` still dispatches Review. |
| UI | Not started. The Review page stays the Python page. |
| Gate | Focused: `.venv/bin/python -m unittest tests.test_review_coverage tests.test_chk08_studio.CurbcheckApiTest.test_coverage_mark_reads_results_through_the_public_api`. 5 tests, OK. `make test`: 565 PASS, 0 FAIL. Exit code 0. |
| Checkpoint | The later local commit on `daniel/post-pilot-fixes-1` that adds this section. The hash is not written here; a commit cannot record itself. |
| Review | Not a separate read. Tests are the gate for this step. |

## Stage 3 closed

MIG-122 closes stage 3. The planned backend moves for Pack, Claim binding, Discovery, and the coverage mark are in `studio/pack/impl/` and `studio/claim/impl/`. Compile and Review were already separated. Old import paths re-export the same objects.

These stay for a later stage or a decision already made:

- `checks/__main__.py` stays on the engine until the CLI lives in `curbcheck/cli.py`.
- `review/gitseal.py` stays the shared signature reading.
- `claims/ui/http.py` stays until a router exists.
- `discovery/door.py`, `discovery/studio.py`, `discovery/browse.py`, and `discovery/browse_ui.py` stay.
- Review POST adapters stay in `app/review_model.py`.
- Scaffold, the legacy Publish model, Home, and Studio settings stay out of a new shell.
- Stage 4 Pydantic, stage 5 FastAPI, and stage 6 TypeScript are not started. EP-02 pauses before stage 4.

## Stop

Stage 3 is closed. The next EP-02 stage is not started.
