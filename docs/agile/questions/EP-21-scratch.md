# EP-21 — provisions.json och coverage.json

**Story:** ingen. Epicen lämnar filerna utan hem.  
**Epic:** [EP-21](../epics/21-config-file-cleanup/EPIC.md)  
**Status:** beslutad. Filerna lämnas oförändrade som extract-scratch.

## Frågan

Ska `provisions.json` och `coverage.json` få ett nytt hem nu, eller ligga kvar som extract-scratch i arbetskatalogen?

## Kontext

Extract skriver båda filerna under extract-arbetskatalogen. `provisions.json` håller de utdragna bestämmelserna. `coverage.json` är diagnostik för körningen: vad som skrevs, uteslöts, misslyckades eller återstår. De är inte Pack, inte Requirement, och inte ett fält i `curbpack.json`.

EP-21 säger att en fil vars hem inte är valt står utanför. EP-23 ger dem ingen klass förrän hemmet är valt. CLN-05–CLN-09 namnger andra filer och rör inte de här två.

## Problemet

Om agenten ger dem ett hem under CLN-05–CLN-09 hittar den på ett kontrakt. Om de glöms bort kan EP-21 se klar ut medan två filer fortfarande saknar beslut.

## Alternativ

**A. Lämna dem som extract-scratch i arbetskatalogen.**  
Ingen klass. Ingen flytt. CLN-05–CLN-09 kan köras. EP-21 stängs inte helt, eller stängs med de två filerna uttryckligen kvar som scratch.

**B. Ge dem ett hem nu, till exempel under `.curbpack/extract/` i produktrepot.**  
Kräver ett eget beslut om sökväg, livslängd och om de är sparade dokument med `format_version`.

**C. Gör dem till fält eller filer som Pack eller Requirement äger.**  
Det är en Packs v2-ändring. Epicen säger att EP-21 inte lägger till ett Packs v2-fält.

## Rekommenderat beslut

**A.** Lämna dem utanför CLN-05–CLN-09. De är extract-scratch. Ett senare beslut kan ge dem hem eller låta dem förbli scratch utan klass.

## Ditt beslut

```text
Ditt beslut:
Alternativ A. provisions.json och coverage.json lämnas oförändrade. De är tillfälliga extract-filer. Ingen flytt, ingen klass, ingen ändring i CLN-05–CLN-09.
```
