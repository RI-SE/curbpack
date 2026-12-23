# CLN-08 — Ingen extra fråga

**Story:** [CLN-08](../epics/21-config-file-cleanup/stories/CLN-08-delete-selection.md)  
**Epic:** [EP-21](../epics/21-config-file-cleanup/EPIC.md)  
**Status:** ingen produktfråga. Väntar på CLN-07.

## Grunden

Om inget repo är valt börjar Studio på projektsidan. Där lägger man till ett repo i listan och väljer det. Först då går det att fortsätta.

När ett repo är öppet kommer packlistan, sektionerna och claims från det repots `curbpack.json`. Det är redan SYS-03. CLN-08 tar bort `selection.json` och koden som skapar, läser och skriver den filen. Storyn hittar inte på en ny pekare.

De daterade katalogerna på disk ligger kvar. Storyn tar inte bort dem.

## Ditt beslut

```text
2026-12-23: Ingen extra fråga. Samma dörr som idag. Inget valt repo betyder projektsidan. Pack kommer från det öppna repots curbpack.json. selection.json ska bort.
```
