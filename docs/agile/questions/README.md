# Öppna frågor

Beslutsunderlag för återstående backlog, 2026-12-23. Skrivet på svenska så att du kan gå igenom det själv eller tillsammans med agenten.

Varje fil har samma delar: frågan, begriplig kontext, problemet, alternativen, och ett rekommenderat beslut. Rekommendationen är ett förslag. Den blir beslut först när du skriver ja, eller skriver ett annat val.

När ett beslut är skrivet under **Ditt beslut**, och storyn ligger i aktiv sprint, gäller [AUTHORIZATION.md](../AUTHORIZATION.md). En rekommendation är inte ett beslut. CLN-04 är DONE och har ingen fil här. ARCH och EP-24 är parkerade.

## Läsordning för nästa leverans

Börja här om målet är att agenten ska kunna köra sprint1 och sedan sprint2.

CLN-05 och CLN-06 har beslut. [CLN-05.md](CLN-05.md) och [CLN-06.md](CLN-06.md): användarfilen får ett `target_repo`-block med `open_repository` och `repos`. Samma formatuppdatering.

CLN-07 har ingen egen fråga. Storyn namnger redan `adapter_id`. Den väntar bara på CLN-06.

CLN-08 har ingen egen fråga. [CLN-08.md](CLN-08.md) säger bara den befintliga dörren: inget valt repo betyder projektsidan, och pack kommer från det öppna repots `curbpack.json`.

CLN-09 har beslut. [CLN-09.md](CLN-09.md): läs först det distribuerade registret, därefter `~/.curbpack/check_configs/`. Beskrivningen ligger på maskinen. `curbpack.json` har inget med detta att göra.

`provisions.json` och `coverage.json` lämnas oförändrade. [EP-21-scratch.md](EP-21-scratch.md): de är tillfälliga extract-filer.

## Senare frågor

| Fil | Story eller epic | Fråga |
| --- | --- | --- |
| [EP-19.md](EP-19.md) | EP-19 | Var läses en Pack, och vilken formatversion gäller? |
| [UP-01.md](UP-01.md) | UP-01 / EP-15 | Ska Update Pack startas nu, eller vänta på EP-19? |
| [EP-18.md](EP-18.md) | EP-18 | Ska en Check läsa en sparad rapport, var ligger den, och vad betyder pass? |
| [SEC-01.md](SEC-01.md) | SEC-01 | Ska SSDF-kartan fyllas nu, och vem gör den mänskliga observationen? |
| [DEV-01.md](DEV-01.md) | DEV-01 | Är containern fortfarande uppskjuten, och vilka Make-namn gäller? |
| [DISC-01.md](DISC-01.md) | DISC-01 | Ska Discovery-providers öppnas som epic, eller ligga kvar som utkast? |

EP-24 är parkerad. [EP-24.md](EP-24.md) ligger kvar som underlag och är ingen öppen fråga nu.

## Hur du svarar

Skriv under **Ditt beslut** i filen, till exempel:

```text
Ditt beslut: ja till rekommendationen
```

eller

```text
Ditt beslut: alternativ B. Nyckeln heter open_repo.
```

CLN-05 och CLN-06 har beslut. De två storyfilerna står kvar. Planen har två steg och en formatversion. CLN-08 och CLN-09 hör till sprint2 och har inga öppna produktfrågor. Formathanteringen står i [policies/serialized-data.md](../../../policies/serialized-data.md).
