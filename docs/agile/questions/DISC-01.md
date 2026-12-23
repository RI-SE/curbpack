# DISC-01 — Discovery-providers

**Story:** [DISC-01](../epics/02-modularize-studio/stories/DISC-01.md)  
**Epic:** TBD — Discovery extensibility  
**Status:** utkast. Inte del av EP-02. Inte tillstånd att implementera.

## Frågan

Ska Discovery få utbytbara providers nu, eller ska DISC-01 ligga kvar som utkast?

## Kontext

Discovery söker idag i `studio/claim/impl/`. Search och assess är redan anropsbara argument. Det finns inget provider-paket. Storyn vill att nya sökmetoder, skannrar och AI-agenter kan lämna evidenskandidater utan att Discovery-flödet skrivs om.

Storyn har ingen epic. EP-02 är arkitekturmigration och är parkerad. DISC-01 säger själv att den inte ingår i EP-02.

## Problemet

Om agenten implementerar DISC-01 nu öppnar den en ny epic och ett nytt plugin-kontrakt utan accept. Om utkastet glöms bort kan det dyka upp som ett falskt Ready-arbete.

## Alternativ

**A. Lämna DISC-01 som utkast.**  
Ingen implementation. Ingen ny epic förrän du öppnar den.

**B. Öppna en Discovery-epic och skriv om storyn till accepterade Given/When/Then.**  
Då kan providers planeras senare. Det är produktarbete, inte nästa config-städning.

**C. Implementera providers inne i nuvarande Discovery utan ny epic.**  
Det saknar accepterad story och epic.

## Rekommenderat beslut

**A.** Lämna DISC-01 som utkast. Öppna ingen Discovery-epic i nästa svep.

## Ditt beslut

```text
Ditt beslut:
```
