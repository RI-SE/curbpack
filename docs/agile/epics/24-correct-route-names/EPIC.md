# EP-24 — Correct route names

**Status:** Parked 2026-12-23. Proposed 2026-12-18. The three route names below are examples to check. They are not the decided names. This page is not authorization to implement. No story is opened until those names are accepted.

FastAPI is not required. `app/server.py` already chooses the page with `if path ==`. [ARCH-01](../02-modularize-studio/stories/ARCH-01-app-http-and-auth.md) stays parked and is not this epic.

## The three pages

A person walks three pages. The route name and the heading disagree with that walk.

| Page | What it shows | Route today | Heading today | Example to check |
| --- | --- | --- | --- | --- |
| Pack list | Packs named in the open repository's `curbpack.json` | `GET /requirements` | Pack Sources | `/pack-list` |
| Sections | Sections of one pack. Edit Sections on the list opens it. | `GET /requirements?document=<pack id>` | Pack Editor | `/pack-sections` |
| Requirements | Requirements of that pack. Edit on a section opens it, with `section` when a section was chosen. | `GET /requirements/copy?repo=<id>&pack=<id>` | Requirements | `/pack-requirements` |

The menu calls the list **Pack Editor** and links to `/requirements`.

## What to check

1. Whether `/pack-list`, `/pack-sections`, and `/pack-requirements` are the route names.
2. How a pack id, a repository id, and a section id are carried. The examples name the page. They do not say whether those values are path segments or query fields. Today the list uses `document`, and the requirement page uses `repo`, `pack`, and `section`.
3. Whether the heading on each page matches the route name.
4. Whether the links between the three pages use the accepted route names. Edit Sections, Edit on a section, and the way back from requirements to sections are the links.

## Out of scope

Every other `/requirements/...` route: export, inspect, compare, consolidate, extract, and `/requirements/requirement/<id>`. Those stay until these three are settled. [EP-25](../done/25-config-cleanup-ii/EPIC.md) still owns what the sections page shows and the Create Pack control. This epic does not change that behavior. A FastAPI router. A new Packs v2 field. Where a Pack's files are read. That is [EP-19](../19-pack-location/EPIC.md).
