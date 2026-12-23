# CLN-06 — Nyckel för repolistan

**Story:** [CLN-06](../epics/21-config-file-cleanup/stories/CLN-06-repo-list-in-user-file.md)  
**Epic:** [EP-21](../epics/21-config-file-cleanup/EPIC.md)  
**Status:** beslutad. Samma formatuppdatering som CLN-05.

## Frågan

Vilken JSON-nyckel i `~/.curbpack/curbpack-studio.json` ska hålla listan över produktrepon?

## Kontext

CLN-06 är accepterad. Hemmet är användarfilen. Radformen är redan vald: `id`, `name`, `path`, `last_status`. En tom lista skannar fortfarande workspace efter en barnkatalog med `curbpack.json`, och den skanningen skriver användarfilen.

Idag ligger listan i `workspace/product_repos.json` som `{"repos": [ ... ]}`. `studio/claim/impl/repos.py` läser och skriver den filen. En gammal `product_repos.json` ska inte vara källan och migreras inte.

Samma sak som i CLN-05: användarfilen avvisar okända nycklar. Namnet måste låsas innan planen skrivs.

## Problemet

Storyn säger att projektsidan läser användarfilen och att tillägg skriver användarfilen. Den säger inte vad listnyckeln heter. Utan namn kan testerna inte skriva en Given-fil.

## Alternativ

**A. Toppnivånyckel `repos`, samma radform som idag.**  
Matchar dagens `product_repos.json`. Saknad nyckel betyder tom lista, och då gäller skanningen.

**B. Toppnivånyckel `product_repos`.**  
Tydligare att det är produktrepon, inte git-repon i allmänhet. Ny läsare måste använda det nya namnet överallt.

**C. Toppnivånyckel `repositories`.**  
Längre engelskt namn. Samma beteende som A.

**D. Samma nästlade block som ett eventuellt `workspace`-block i CLN-05.**  
Bara meningsfullt om CLN-05 valde alternativ C.

## Rekommenderat beslut

**A.** Nyckeln heter `repos`. Varje rad är `id`, `name`, `path`, `last_status`. Saknad nyckel betyder tom lista.
 Formatversion 1 behålls. Produktfilen håller inte listan.

Konsekvens: CLN-06 kan köras direkt efter CLN-05. Living pages namnger `repos` i användarfilen.

## Ditt beslut

```text
Ditt beslut:
toppnivå/target_repo/repos. Varje objekt i listan är `id`, `name`, `path`, `last_status`
{
  "target_repo": {
    "open_repository": "product",
    "repos": [{ "id": "product", "name": "...", "path": "...", "last_status": "..." }]
  }
}
formatet hanteras en våra rutiner men CLN-06 och CLN-05 är samma formatuppdatering. 
Produktens curbpack-studio.json ska inte tillåta nyckeln.
```
