# PE-08 — Extract again and compare

**Status:** DONE, 2026-12-11. Evidence and completed plan: `impl/PE-08.md`. Every row below is Already. Nothing is left. The `retired?` button was clicked on the restarted Studio against `cyberready-test-product`, section VII of `cra-baseline`, on 2026-12-11. The 28 October Save popup is no longer relevant.

Extract on a pack section writes the repository extract directory, `.curbpack/extract/<pack>/<section>` by default. The requirement files beside `pack.json` stay until Apply. A later Extract of that section replaces the slot. The same list and form also compare a proposal timestamp with a destination timestamp.

Decided 2026-12-11. Extract takes one section. The operation is `extract_section` in `studio/pack/impl/workspace.py`, called from `studio/pack/impl/jobs.py`. A later command calls that function. This story does not add the command.

A requirement that is in the Pack and absent from the extract stays on the list. Decided 2026-12-11: the Changes cell is a button labeled `retired?`. The button opens a dialog that says the requirement can no longer be found in the legal text. The requirement file stays beside `pack.json`.

**Epic:** [EP-01 Complete Functional Pilot](../../EPIC.md)

**As a Pack author**, I want to run extraction again and compare it with the Requirements already in the Pack, so that I can keep an old value or take the new one.

### PE8-R01 — Extract again leaves the Pack

**Already.** Extract writes the section slot and leaves the pack version directory unchanged. A later Extract of the same section replaces that slot. Requirements already saved beside `pack.json` stay. When the run finishes, the Requirements list opens for that pack, repository, and section. Drop Extracted Data removes only the slot. The saved requirements stay.

**Still.** Nothing.

### PE8-R02 — The list names New and Updates

**Already.** While an extract is present, the list has a Changes column. A requirement that is only in the extract is New, and its id opens the compare form. A requirement whose supported fields differ is Updates, and that link opens the same form. A requirement that is the same in both has an empty Changes cell. A requirement that is in the Pack and absent from that extract stays on the list. Its `extraction_review` entry names that id under `kept`, and its Changes cell is a button labeled `retired?`. The button opens a dialog that says the requirement can no longer be found in the legal text. Close closes the dialog and writes nothing. The button does not open the compare form. The requirement file stays beside `pack.json`. In `cyberready-test-product`, `CRA-ANNEX-VII-MANUAL`, `CRA-ANNEX-VII-RISK`, and `CRA-ANNEX-VII-SUPPORT` show `retired?` against the latest extraction of section VII.

**Still.** Nothing.

### PE8-R03 — The compare form chooses old or new

**Already.** The form reads the current requirement and the extract and writes nothing while it is open. Each changed field shows the old value and the new value. The choice starts on old. Select all old and Select all new set every choice. An unchanged field is text and is not a choice. The fields are references, note, remediation hint, strength, responsible, applicability, exceptions, scope, and the leaves of source and discovery hints. A New requirement is one choice, old or new, for the whole requirement. The Review extraction address opens this list.

**Still.** Nothing.

### PE8-R04 — Apply writes the chosen new values

**Already.** Apply writes a field only when it is chosen new, then opens the editor. A field left old stays, including a source or discovery-hints sibling that was not chosen new. Choosing old for a New requirement returns to the list and does not add a file. Choosing new writes that requirement beside `pack.json` and opens the editor. A written change drops `signed`. The editor shows unsigned and offers Sign. An added requirement is written without `signed`. A Pack outside the target namespace shows Take ownership of this Pack? and writes nothing until that is confirmed. Cancel is a button. It returns to the same Requirements list and writes nothing.

**Still.** Nothing.

The 28 October review is no longer relevant. It asked for a Save popup when nothing was chosen, and for OK and Cancel to return to the Sections page. The compare form is the review. Do not restore that popup.
