# TL-05 — Compile a report from a command

**Status:** Updated 2026-12-11 against the code. The rows marked Already are in the code. A question replaces Still. This story is not authorization to implement.

The PDF command exists. The JSON review report is written by the Review page.

**Epic:** [EP-09 Headless CLI interfaces](../EPIC.md)

**As a report preparer**, I want to build a report from a recorded result without the Studio pages, so that the same compile function runs from a command.

### TL5-R01 — The PDF command

**Already.** The command is `python3 compile-pdf.py --report <report.json> --out <report.pdf>`. It is not in `scripts/bin`. There is no `compile/__main__.py`. The Makefile has no compile target. `compile-pdf.py` calls `compile.cli`, which calls `studio.compile.cli`, which calls `compile_pdf` in `studio/compile/impl/pdf.py`. `--report` and `--out` are required. An existing PDF is left in place. The JSON file is not modified. The command does not run Checks, does not record a Review decision, and does not start `app.server`.

**Still.** Nothing.

**Decided 2026-12-11.** CI needs a review-report JSON and a PDF. `compile-pdf.py` stays the PDF command. A later command calls `compile_report` and `write_report` so CI can write the JSON without the Review page. Compile stays `studio/compile/`. curbcheck writes the run result. A later export format is another Compile output. This story does not add the JSON command or that format. The command does not record a Review decision and does not sign the report.

A Compile REST router is no longer relevant. There is no `studio/compile/router.py`. The Review page writes the JSON report through `compile_report` and `write_report` in `studio/compile/impl/report.py`, called from `app/review_model.py`. This story does not add a second PDF renderer.
