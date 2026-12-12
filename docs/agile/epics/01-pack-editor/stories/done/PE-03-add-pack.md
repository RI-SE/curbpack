# PE-03 — Add a Pack

**Status:** Reviewed 2026-10-28 by danielfl.

**Epic:** [EP-01 Pack Editor](../EPIC.md)

**As a Pack author**, I want to add a Pack for a regulatory document so that I can start working with its sections.

**Accept when:** I can enter a Pack name, official document name and document URL and select an available adapter. The namespace prefix is `namespace_base` from `curbpack.json` and is not editable. A Pack name whose namespace or id is already listed there is refused. Saving adds the Pack to the list; saving does not extract or publish Requirements. A Pack corresponds to one document and its chosen adapter in the editor.

**Human review:** 2026-10-28, danielfl. Add Pack does this. There is no delete. That was noted and is not a problem for this card. How to add an adapter for another document is [DOC-05](../../../done/13-developer-guides/stories/done/DOC-05-document-regulation-adapter.md), not this card.
