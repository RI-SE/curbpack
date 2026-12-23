# SEC-01 — SSDF-kartan

**Story:** [SEC-01](../epics/03-ssdf-security/stories/SEC-01-security-evidence-baseline.md)  
**Epic:** [EP-03](../epics/03-ssdf-security/EPIC.md)  
**Status:** delvis klar. Resten är mänsklig observation, inte autonom kod.

## Frågan

Ska SEC-01 schemaläggas nu, och vem fyller `docs/ssdf/harness.md` med datum, ägare och status?

## Kontext

De fem skripten i `tests/cs/` är körda. SEC-02 är DONE. SEC-01:s rest är kartan:

Given `docs/ssdf/harness.md`, när PO.1, PO.4, PO.5, PS.1, PW.1, PW.2, PW.5, PW.7, PW.8 och RV.1 läses, då ska varje rad namnge kontrollen, filen eller testet, datumet 2026-12-11, gapet, en ägare, och en status: Verified, Gap, Not applicable eller Not assessed. En rad vars kontroll storyn inte körde står kvar som Not assessed. Kartan säger inte att repot följer SSDF.

SEC-04, SEC-05 och SEC-06 saknar storyfiler. Epicen säger att de skrivs när de schemaläggs.

## Problemet

En agent kan fylla i tabellrader. Den kan inte själv vara den mänskliga observationen som sätter Verified eller Gap. Om kartan fylls utan den observationen blir status påhittad.

## Alternativ

**A. Schemalägg inte EP-03 nu.**  
SEC-01:s karta väntar på en mänsklig sittning. SEC-04–SEC-06 får stories när de schemaläggs. En bekräftad säkerhetsblockerare går före.

**B. Gör sittningen nu.**  
Du, eller den ägare du namnger, går igenom kartan. Agenten kan skriva in det du observerat. Agenten sätter inte Verified på egen hand.

**C. Låt agenten fylla kartan från befintliga skriptresultat.**  
Då blir datum och status en skrivbordsövning. Storyn kräver observation.

## Rekommenderat beslut

**A.** Schemalägg inte EP-03 nu, utom om en bekräftad säkerhetsblockerare dyker upp. När kartan ska fyllas är det en mänsklig sittning.

## Ditt beslut

```text
Ditt beslut:
```
