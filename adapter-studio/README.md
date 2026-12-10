# adapter-studio

Experimental research tool for inspecting one regulation-adapter extraction, one step at a time. It is not Curbpack Studio. It is not installed, packaged, or run in CI, and it does not publish a Pack or a Requirement.

Curbpack Studio on port 8770 is the application for Packs, Claims, Checks, and Review. `curbcheck` is the checker. A decision to keep a Requirement, sign it, or bind a Claim is made there.

## Run

From the repository root, after the Studio dependencies in `requirements.txt` are installed:

```sh
python3 adapter-studio/server.py
```

The process prints `http://127.0.0.1:8766`. The first page lists adapters that can cut, with the URL Add Pack Source would fill in. Starting a run calls `chart_run` and writes that run under `adapter-studio/runs/`. `runs/` and `inbox/` are gitignored.

An empty URL uses the saved package. A text adapter does not fetch the URL. A Formex URL is fetched again into the run directory.

## Steps

| Step | Page | What it shows |
| --- | --- | --- |
| 00 | Structure | The adapter sections. A click shows the section text, and a note can be handed to Cursor. |
| 01 | Atomize | One row per atom. A note on a row can be handed to Cursor. |
| 02 | Interpret | Interpretation of the atoms. |
| 03 | Discovery hints | Discovery hints for those atoms. |
| 04 | Verification hints | Suggestions for how a requirement could be verified and what evidence could be retained. |
| 05 | Assemble | The pack editor's requirements view, filled from the requirements assembled for this run. |

The first open of step 02 or 03 calls the local model and writes `steps.json` in the run directory. A later open reads that file. Step 04 calls the same local model for its own column and stores the reply in that file. The default endpoint is `http://127.0.0.1:11434`, the same default as extract. `?again=1` on step 04 asks for verification suggestions again.

Verification suggestions stay in this run. They are not written into a Curbpack Requirement, and they do not determine compliance.

Handing a prompt to Cursor from step 00 or 01 uses the macOS `open` command. The prompt text is still written to `inbox/last-prompt.txt` when that hand-off is attempted.

## Tests

`tests/test_adapter_studio_verification.py` covers the verification column. It does not run the Curbpack extract pipeline.
