# CLN-05 — Nyckel för öppet repo

**Story:** [CLN-05](../epics/21-config-file-cleanup/stories/CLN-05-open-repo-in-user-file.md)  
**Epic:** [EP-21](../epics/21-config-file-cleanup/EPIC.md)  
**Status:** beslutad. Samma formatuppdatering som CLN-06.

## Frågan

Vilken JSON-nyckel i `~/.curbpack/curbpack-studio.json` ska hålla id:t för det öppna produktrepot?

## Kontext

CLN-05 är accepterad. Hemmet är redan valt: användarens studiofil, inte `workspace/open-repo.json`.

Storyn säger:

- packlistan läser det öppna repot från användarfilen
- byte av repo skriver användarfilen
- en gammal `open-repo.json` är inte källan och migreras inte
- Studio skapar, läser och skriver inte `open-repo.json`

Idag skriver `discovery/door.py` `{"id": "product"}` till `~/curbpack-studio/workspace/open-repo.json`. Användarfilen har redan nycklar som `bind`, `model`, `installation` och `releases`. `validate_user_studio_config` avvisar en nyckel som inte står i den listan. Därför kan implementationen inte hitta på namnet själv.

`CurbpackStudioConfig` / `UserStudioFile` äger användarfilen. Nuvarande klassversion är 1. Formathanteringen står i [policies/serialized-data.md](../../../policies/serialized-data.md). En ny nyckel höjer formatversionen. Convert lägger bara till den nya versionens fält. Load skriver inte. Save skriver senaste format.

CLN-05 och CLN-06 är samma formatuppdatering av användarfilen. De accepterade storyfilerna står kvar. Planen har två steg, ett för öppet repo och ett för repolistan. Convert från version 1 till version 2 lägger till båda nycklarna.

## Problemet

Storyns Given säger "a user studio file whose open repository id is `product`". Den säger inte vad nyckeln heter. Om agenten väljer namnet blir det ett nytt konfigurationskontrakt i `workspace.md` och `configuration.md`. Det valet hör till dig.

## Alternativ

**A. Toppnivånyckel `open_repository`, sträng.**  
Samma id som `open-repo.json` har idag. Saknad nyckel betyder inget öppet repo, samma som saknad fil idag. Produktfilen får inte sätta nyckeln.

**B. Toppnivånyckel `open_repo`, sträng.**  
Kortare namn, närmare dagens filnamn. Samma beteende som A.

**C. Nästlad nyckel, till exempel `workspace.open_repository`.**  
Samlar senare workspace-värden under ett block. Kräver ett nytt block i användarfilen och mer ändring i läsare och skrivare.

**D. Behåll `open-repo.json` tills vidare.**  
Det bryter den accepterade storyn. Inte ett giltigt val utan att storyn ändras.

## Rekommenderat beslut

**A.** Nyckeln heter `open_repository`. Värdet är repo-id som sträng, samma id som `open-repo.json` håller idag. Saknad nyckel betyder inget öppet repo. Produktfilens allow-list utökas inte med den här nyckeln.

Formatet följer `policies/serialized-data.md`. CLN-05 och CLN-06 höjer användarfilen en gång, från version 1 till version 2. `convert_1_to_2` lägger till både `open_repository` och listnyckeln från CLN-06. Convert skriver ingenting. Nästa save skriver version 2 efter uppgraderingsfrågan.

Konsekvens: planen kan skrivas när båda nyckelnamnen och värdeformen för öppet repo är låsta. Living pages namnger de nya nycklarna och formatversion 2.

## Ditt beslut

```text
Ditt beslut:
Beslut D1: Alternativ A.

Nyckeln heter open_repository och ligger på toppnivå/target_repo i användarens ~/.curbpack/curbpack-studio.json.
{
  "target_repo": {
    "open_repository": "product",
    "repos": [{ "id": "product", "name": "...", "path": "...", "last_status": "..." }]
  }
}
Värdet är produktrepositoryts id som sträng.

Saknad nyckel betyder inget öppet repository.

formatet hanteras en våra rutiner men CLN-06 och CLN-05 är samma formatuppdatering. 

Produktens curbpack-studio.json ska inte tillåta nyckeln.

```
