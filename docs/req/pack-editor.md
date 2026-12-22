# Pack Editor — derived system requirements

**Status:** Draft for review, **not** an approved implementation contract.  
**Source:** [EP-01 Pack Editor](../agile/epics/01-pack-editor/EPIC.md) and its [PE-01–PE-11 stories](../agile/epics/01-pack-editor/stories/).  
**External contract:** `docs/reference/packs2.md` in this repository. That specification, not this document, defines persistent Pack and Requirement schemas.

These are testable behavior contracts derived from the agreed stories. Where behavior has not been decided, it stays open rather than being filled in by an agent.

| Requirement | Required observable behavior | Derived from |
| --- | --- | --- |
| **REQ-PE-001** | The start page offers Pack Editor and still links to Discovery, Check, and Review. Opening the pack list shows the current editable Packs. That open does not change an existing catalog file or any Pack file. A missing catalog may still be created with the pilot's default rows. The link label and the source-page heading stay as they are. Status accepted for PE-01. Evidence: `test_opening_an_existing_catalog_shows_the_pack_and_does_not_change_it` locks the existing catalog, the cover links, and the pack list. `test_empty_workspace_requirement_link_is_explained` locks the missing-catalog seed and the source-page heading. | PE-01 |
| **REQ-PE-002** | Each Pack row shows the Pack name, which is the namespace, its official document and selected adapter; **Edit Sections** opens the selected Pack. Reviewed 2026-10-28 by danielfl. | PE-02 |
| **REQ-PE-003** | **Add Pack** accepts a Pack name, official document name, document URL and a configured adapter. The namespace prefix is `namespace_base` from `curbpack.json` and is not editable. A Pack name whose namespace or id is already listed there is refused. Saving creates an editable Pack entry; it must not start extraction or publication. Reviewed 2026-10-28 by danielfl. No delete on this card. | PE-03 |
| **REQ-PE-004** | Opening a Pack shows that pack's `sections`. The heading displays document and adapter. Each section row retains the existing **Extract** and **Edit** operations. Opening makes no Requirement changes. Opening a pack does not show registered sources from the workspace catalog. Do not silently change how source rows relate to adapter-enumerated sections. Reviewed 2026-10-28 by danielfl. Sparse available sections are out of this card. | PE-04 |
| **REQ-PE-005** | **Add Source** records the source and its applicable section/reference and URL under the selected Pack using the existing configuration flow; it does not start extraction. The Pack-level document and adapter are reused, not independently chosen for every source. | PE-05 |
| **REQ-PE-006** | **Extract** for a selected source invokes its configured adapter with the source URL and applicable section, retains the existing display of supported/remaining sections where available, reports progress, output and errors, and produces unsigned Requirement candidates referencing the regulatory text. Existing accepted Requirements remain unchanged on failure. Reviewed 2026-10-28 by danielfl for the extraction window and abort only. | PE-06 |
| **REQ-PE-007** | Closed 2026-12-11. The behavior is [PE-07](../agile/epics/01-pack-editor/stories/done/PE-07-review-first-extraction.md). This row does not restate it. | PE-07 |
| **REQ-PE-008** | Re-extraction presents existing versus proposed content, including additions and possible removals, **before** modifying accepted Requirements. Cancel/discard is non-destructive. The empty-choice controls are PE-08 PE8-R01 and PE8-R02, reviewed 2026-10-28 by danielfl, and are not accepted yet. | PE-08 |
| **REQ-PE-009** | The comparison supports explicit choices for supported differences. Apply changes only selected values; preserve unselected fields and unrelated Requirements. A changed signed payload must no longer verify as previously signed. | PE-08 |
| **REQ-PE-010** | Editing a Requirement updates only explicitly edited supported fields; unchanged legal references and other Requirements remain intact. Editing a signed payload invalidates the previous signature. Reviewed 2026-10-28 by danielfl. Law text is read-only. A save writes that Requirement's file only. | PE-09 |
| **REQ-PE-011** | Requirement signing and verification operate on the actual saved payload according to Packs v2; a modified payload cannot retain a valid previous signature. Reviewed 2026-10-28 by danielfl: an unsaved edit shows unsigned immediately, and Cancel restores the signed editor. | PE-10 |
| **REQ-PE-012** | Export, not Publish. The behavior is PE-11 PE11-R01–PE11-R15. Do not implement a release from this row. | PE-11 |
| **REQ-PE-013** | Each persisted Requirement preserves its regulatory source identity and edition and the supporting passages in `references[].locator` and `references[].law_text`, including multiple references where necessary. Neither comparison nor editing may silently discard them. | PE-06–PE-11 |
| **REQ-PE-014** | The editor's adapter configuration and extraction run diagnostics do not become invented normative Packs v2 fields. Use `origin` only for a working copy derived from a published Pack, as defined by Packs v2. | PE-03–PE-11 |

## Not yet specified — do not implement by assumption

- How the editable Requirements workspace relates to Git, branches and the current Working copy UI. Git is intended as the versioned working environment; the UI and workflow have not been decided.
- Whether the source rows correspond one-to-one to sections, or select a section/range when starting extraction. Decided 2026-12-11 in [PE-05](../agile/epics/01-pack-editor/stories/done/PE-05-add-source.md). This row does not restate it.
- Whether multiple sections can be extracted in one operation. Decided 2026-12-11 in [PE-08](../agile/epics/01-pack-editor/stories/done/PE-08-re-extract-and-compare.md). One section. This row does not restate it.
- Exact controls for accepting or refusing a Requirement *removed* by a new extraction. Decided 2026-12-11 in [PE-08](../agile/epics/01-pack-editor/stories/done/PE-08-re-extract-and-compare.md). This row does not restate it.
- Whether publication includes all reviewed Requirements in a Pack or a user-selected subset. Decided 2026-12-11 in [PE-12](../agile/epics/01-pack-editor/stories/done/PE-12-remove-legacy-publish.md). This row does not restate it.

## Test mapping

When implementing, map each REQ-PE ID to an executable test or recorded manual acceptance test in `docs/test/`, including success, cancellation and failure paths. REQ-PE-002 and later are not asserted by this draft. REQ-PE-001 is evidenced by the two tests named on that row. Import the fresh PoC2 tests and establish their baseline first.

## SYS-02 — cybersecurity suite stays

**Status:** Withdrawn 2026-12-10. `tests/cs/` stays. Do not implement these rows.
**Source:** [SYS-02](../agile/epics/01-pack-editor/stories/done/SYS-02-one-test-suite.md).

| ID | Status | Required observable behavior | Derived from |
| --- | --- | --- | --- |
| **SYS-R01** | WITHDRAWN | The draft said `tests/cs/` would be absent. The decision is the opposite: the directory stays, and `make test` does not have to collect it. | SYS-02, 2026-12-10 |
| **SYS-R02** | WITHDRAWN | CI presentation for `make ci-tests` was tied to deleting the side suite. That deletion is withdrawn. | SYS-02, 2026-12-10 |
| **SYS-R03** | WITHDRAWN | The pack-id assertion was to be moved into `tests/test_*.py` and `tests/cs/workspace_selector.py` deleted. The case stays in `tests/cs/`. | SYS-02, 2026-12-10 |
