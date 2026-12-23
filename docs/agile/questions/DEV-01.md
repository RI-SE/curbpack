# DEV-01 — Utvecklingscontainer

**Story:** [DEV-01](../epics/12-development-environment/stories/DEV-01-build-and-start-container.md)  
**Epic:** [EP-12](../epics/12-development-environment/EPIC.md)  
**Status:** uppskjuten 2026-12-11. Inte tillstånd att implementera.

## Frågan

Ska EP-12 förbli uppskjuten? Om den schemaläggs: vilka Make-namn gäller, och hur kommer workspace in i containern?

## Kontext

Det finns ingen container i trädet. Epicen vill att Make bygger och startar en Studio-container, och att CI kör samma bygge. Studio lyssnar på `127.0.0.1` port 8770, så en container nås från värden bara om den lyssnar på en adress som den publicerade porten kan nå.

Två punkter är OPEN i epicen:

- Make-namn. Förslag: `make docker-dev` anropar `scripts/build/docker-dev.sh`, och `make run-docker-dev` anropar `scripts/run/docker-dev.sh`.
- Workspace. Förslag: startskriptet mountar en workspace-katalog och bakar inte in `~/curbpack-studio/workspace` i imagen. Data behöver inte överleva `docker rm`.

DEV-01:s statusrad säger "Still. Nothing." Epicen säger samtidigt att det väntar om DEV-01 fortfarande kräver en container. Den motsägelsen måste du reda ut om epicen schemaläggs.

## Problemet

Om agenten startar DEV-01 nu bryter den uppskjutningen. Om epicen schemaläggs utan låsta Make-namn och mount-regel hittar implementationen på dem.

## Alternativ

**A. Behåll EP-12 uppskjuten.**  
Ingen container i nästa svep.

**B. Schemalägg DEV-01 och lås epicens förslag.**  
`make docker-dev` och `make run-docker-dev`. Workspace mountas. Containern lyssnar så att `http://127.0.0.1:8770/` svarar från värden.

**C. Schemalägg, men stryk containerkravet.**  
Då måste epicen och DEV-01 skrivas om innan någon plan.

**D. Schemalägg med andra Make-namn eller annan mount-regel som du skriver.**

## Rekommenderat beslut

**A.** Behåll EP-12 uppskjuten. Om den senare schemaläggs: lås **B** innan Task 0.

## Ditt beslut

```text
Ditt beslut:
```
