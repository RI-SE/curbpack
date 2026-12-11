# TL-06 — Review from a command, if one is useful

**Status:** Updated 2026-12-11 against the code. The rows marked Already are in the code. A question replaces Still. This story is not authorization to implement.

Review is a page in the one Studio app. There is no Review command.

**Epic:** [EP-09 Headless CLI interfaces](../EPIC.md)

**As a reviewer**, I want a Review operation from a command only when that operation is useful headless, so that a decision stays a Review decision.

### TL6-R01 — The command

**Already.** `scripts/bin` contains `curbcheck` only. There is no `python -m` entry for review. The Makefile has no review target. `/review` is served by `app/server.py` and rendered from `studio/review/review_page.py`. Decisions and signatures stay in `studio/review`. The PDF command is [TL-05](TL-05-start-compile.md). It does not record a decision.

**Still.** Nothing.

**Decided 2026-12-11.** No command. Decisions and signatures stay on the Review page. The PDF command and the later JSON compile command stay Compile. They do not record a decision and do not sign the report.

A Review server and a `pilot_app` process are no longer relevant. Waiting on VL-05 is no longer relevant. That story is done. This story does not add a report schema.
