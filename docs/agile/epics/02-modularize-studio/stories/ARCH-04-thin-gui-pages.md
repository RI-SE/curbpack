# ARCH-04 — Convert verified Python pages to thin TypeScript

**Status:** Specified. Updated 2026-12-11 against the pages. The rows marked Already are in the code. The rows marked Still are the rest of this story. This story is not authorization to implement the remaining work.

**Epic:** [EP-02](../EPIC.md)

**As a developer**, I want each previously verified Python page converted individually to a thin subsystem-owned TypeScript page, so that the final UI uses REST without losing existing interactions.

The Studio pages are still Python. This conversion has not started.

### ARCH4-R01 — The pages that are still Python

**Already.** Pack editor HTML is `studio/pack/pages.py`, including `compare_page`. The requirement editor, demo requirement page, Check page, Claims page, Discover page, researcher HTML, try-discovery page, and Review page are Python modules under `studio/`. Home, Studio settings, and Scaffold are Python in `app/`. The old server still returns that HTML. No Python page has been removed for a TypeScript replacement.

The Form Compare document is a separate page from EP-11. `compare_form_document` in `studio/pack/pages.py` is a Python shell. It loads `/requirements/compare/form.js`. The TypeScript source is `studio/pack/pages/compare_form.ts`, and the committed script is `studio/pack/pages/compare_form.js`. The old server serves that script and `/requirements/compare/form.json`. `compare_page` is still the Python Compare page. This document is not the conversion of the Studio pages.

**Still.**

**Given** one Python page whose FastAPI route is already verified
**When** that page is converted
**Then** the TypeScript under `studio/<component>/pages/` performs the same actions, field values, navigation, and error states
**And** the browser calls that route
**And** domain validation, signing, persistence, evidence access, and Check execution stay in the backend
**And** one page is converted at a time
**And** the Python page is removed only after a browser run of that path.

### ARCH4-R02 — Extract and Discovery progress

**Already.** Progress and abort stay on the old server and the Python pages. GET `/requirements/jobs/{id}` and GET `/discover/jobs/{id}` return job JSON. The abort posts stay POST `/requirements/jobs/{id}/abort` and POST `/discover/jobs/{id}/abort`.

**Still.**

**Given** Extract or Discovery work that reports progress and abort
**When** that page is converted
**Then** progress, abort, partial results, and reload stay usable
**And** the TypeScript page does not run the job itself.

### No longer relevant

None. The Form Compare script does not close this story.
