# SYS-01 sitting checklist (Sprint C)

**Story:** `docs/agile/epics/done/01-pack-editor/stories/done/SYS-01-end-to-end-pilot.md`  
**Product:** `../cyberready-test-product`  
**Rule:** This sitting is not authorization to add product behavior.

**Closed 2026-12-15.** Maintainer accepted the sitting recorded under **Sitting 2026-12-11**. No fresh sitting required.

## Checklist

1. Open project is `../cyberready-test-product` (paths from that repo's `curbpack.json`).
2. One Claim passes (example from the 2026-12-11 record: `HOUSE-SECURITY-TXT`).
3. One Claim fails because its evidence file is absent (`SECURITY.md is absent` for `exist` / `contents`).
4. One Claim is skipped with a reason via  
   `scripts/bin/curbcheck -j --repo ../cyberready-test-product --skip <claim-id>=<reason>`  
   (2026-12-11 used `HOUSE-ANTI-PLACEHOLDER=SYS-01 sitting`).
5. Exit code is non-zero when any fail or skip is present; Checks performed lists the run.
6. Review opens from that run; Sign writes a signed report kept with the run  
   (`-j` → under `reports_dir`).
7. Put any moved evidence file back after the run.

## After maintainer OK

Done: SYS-01 Status DONE, story in `stories/done/`, EP-01 FINISHED, `xmas-todo.md` updated. No product code under SYS-01.
