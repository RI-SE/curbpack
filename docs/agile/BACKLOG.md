# Remaining backlog

Working sort of open work, 2026-12-23. Each story is listed once. Implementation authorization is [AUTHORIZATION.md](AUTHORIZATION.md). A sprint story starts when its acceptance criteria are approved, its product decisions are recorded, and its prerequisites are met.

Columns: epic, story, short description, what must be ready before.

## sprint1 config-homes

Active sprint. Authorization: [AUTHORIZATION.md](AUTHORIZATION.md). Format rule: [policies/serialized-data.md](../../policies/serialized-data.md). CLN-05 and CLN-06 are one user-file format update. The accepted story files stay. The plan has two steps. Decisions are recorded: `target_repo.open_repository` is the open repository id, and `target_repo.repos` is the repository list. CLN-07 has no extra product question.

```
EPIC   STORY    DESCRIPTION                                              BEFORE
-----  -------  -------------------------------------------------------  ------------------------------------------
EP-21  CLN-05   Open repository id lives in the user studio file         one format update with CLN-06
EP-21  CLN-06   Repository list lives in the user studio file            same format update as CLN-05
EP-21  CLN-07   Remembered adapter_id lives in the product studio file   CLN-05 and CLN-06 format update
```

## sprint2 selection-and-checks

CLN-08 has no extra product question. CLN-09 decisions are recorded: shipped registry first, then `~/.curbpack/check_configs/`; an extra id does not replace a shipped id; `curbpack.json` is not involved. No chosen repository still means the project page. The agent takes these stories after CLN-07.

```
EPIC   STORY    DESCRIPTION                                              BEFORE
-----  -------  -------------------------------------------------------  ------------------------------------------
EP-21  CLN-08   selection.json is gone; packs come from curbpack.json    CLN-07
EP-21  CLN-09   Check description is installed with its program          CLN-08
```

## sprint ready

No remaining story is free of questions and free of a predecessor, outside the active sprint.

```
EPIC   STORY    DESCRIPTION                                              BEFORE
-----  -------  -------------------------------------------------------  ------------------------------------------
--     --       none                                                     --
```

## Questions-Remains

These need a human decision before an agent can run them. The Swedish decision files are in [questions/](questions/README.md).

```
EPIC   STORY    DESCRIPTION                                              BEFORE
-----  -------  -------------------------------------------------------  ------------------------------------------
EP-19  --       Read a Pack from a publisher checkout                    D11-D22; Pack is already format version 2
EP-15  UP-01    Identify local, origin, and newer Pack snapshots         D7: start now, or wait for EP-19
EP-18  --       Read a saved tool report as Check evidence               D8-D10: Check reads report, location, pass
EP-03  SEC-01   Date and status the SSDF map in docs/ssdf/harness.md     human sitting; not autonomous code
EP-12  DEV-01   Build and start one Studio container with Make           still deferred? Make names and mount OPEN
--     DISC-01  Load interchangeable Discovery providers                 open a Discovery epic, or leave draft
```

## Later, after Questions-Remains

These wait on the decisions above. They are not the next agent chain.

```
EPIC   STORY    DESCRIPTION                                              BEFORE
-----  -------  -------------------------------------------------------  ------------------------------------------
EP-15  UP-02    Compare origin, local, and newer requirements            UP-01; D7
EP-15  UP-03    Show the smallest requirement impact of chosen updates   UP-02
EP-15  UP-04    Preview and selectively apply upstream fields            UP-03
EP-15  UP-05    List Claims whose requirement digest would change        UP-04
EP-15  UP-06    Check declared origin against a nominated source         UP-01
EP-15  UP-07    Update Pack page and the end-to-end walk                 UP-05; UP-06
EP-03  SEC-04   Add independent SAST, secrets, and vulnerability scripts schedule; write the story first
EP-03  SEC-05   Verify CI permissions, secrets, and artifact provenance  schedule; write the story first
EP-03  SEC-06   Record one vulnerability through intake, fix, and retest schedule; write the story first
```

## Paused

```
EPIC   STORY    DESCRIPTION                                              BEFORE
-----  -------  -------------------------------------------------------  ------------------------------------------
EP-02  ARCH-01  FastAPI shell and component REST routers                 parked until after Christmas
EP-02  ARCH-03  Move remaining pages and operations to their owners      ARCH paused
EP-02  ARCH-04  Convert verified Python pages to thin TypeScript         ARCH-01; ARCH paused
EP-02  ARCH-05  Baseline and gate every remaining migration step         ARCH paused
EP-24  --       Name the pack list, sections, and requirements routes    parked
```
