# TL-07 — Keep one Studio application

**Status:** Updated 2026-12-11 against the code. The rows marked Already are in the code. Nothing is left in this story. This story is not authorization to add a launcher.

Studio starts as one process. The cover is the navigation.

**Epic:** [EP-09 Headless CLI interfaces](../EPIC.md)

**As a Studio operator**, I want the existing application to start with its navigation, so that the commands in this epic do not split Studio into more programs.

### TL7-R01 — Start

**Already.** `make start` starts the `app` module. The entry is `app/__main__.py`, which calls `app.server.main`. One HTTP server listens. The cover links are Pack Editor (`/requirements`), Discovery & Claims (`/discover`), and Verification Workflow (`/check`). The same server also serves `/claims`, `/scaffold`, `/review`, and `/studio`. `make package-studio` builds `curbpack-studio` from `app/__main__.py`. `make stop` runs `scripts/stop_app.py`. There is no `pilot_app` directory. `studio/app.py` is not in the tree.

**Still.** Nothing.

A `pilot_app` product is no longer relevant. A second HTTP shell is no longer relevant. This story creating `studio/app.py` is no longer relevant. That file belongs to EP-02. `make start` stays on `app`.
