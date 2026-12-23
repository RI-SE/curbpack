# CLN-09 — Check-beskrivning, lookup och --add-check

**Story:** [CLN-09](../epics/21-config-file-cleanup/stories/CLN-09-check-description-with-program.md)  
**Epic:** [EP-21](../epics/21-config-file-cleanup/EPIC.md)  
**Status:** båda frågorna beslutade. Väntar på CLN-08.

CLN-09 krockar med EP-16, som är DONE. EP-16 säger att extra beskrivningar ligger i produktrepot och listas i `curbpack.json` `check_configs`. `--add-check` skriver dit. CLN-09 säger att beskrivningen ligger i `~/.curbpack/check_configs/<id>.json`, att produktrepot inte har `check_configs/<id>.json`, och att `curbpack.json` inte listar beskrivningen.

De fem fälten är oförändrade: `format_version`, `id`, `command`, `args_schema`, `remediation_hint`. En Claim vars beskrivning saknas ska öppnas, inte bli pass, inte starta något program, och Claim-filen skrivs inte om.

---

## Fråga 1 — Hur hittar en körning extra Check-beskrivningar?

### Kontext

Idag läser curbcheck det skickade registret `checks/available_checks.json` och därefter filerna som `curbpack.json` `check_configs` listar. En listad id ersätter inte en skickad id. En ogiltig listad fil stoppar körningen innan resultatfil.

CLN-09 säger var filen ligger efter installationen. Den säger inte om körningen läser hela katalogen `~/.curbpack/check_configs/`, eller om något annat pekar ut vilka id:n som gäller.

### Problemet

Utan lookup-regel kan agenten antingen behålla EP-16:s repo-lista, eller uppfinna en ny lista. Båda ändrar observerbart körbeteende.

### Alternativ

**A. Läs det skickade registret, därefter varje giltig fil i `~/.curbpack/check_configs/`.**  
Ingen lista i `curbpack.json`. En Claim som namnger ett installerat id kan köras. En ogiltig fil i den katalogen stoppar körningen innan resultatfil, samma hårda regel som idag för listade filer. En installation gäller alla repon på den maskinen.

**B. `curbpack.json` listar id:n, och filen hämtas från `~/.curbpack/check_configs/<id>.json`.**  
Repot väljer vilka extra Checks som gäller. Det kräver en ny mening i CLN-09, eftersom storyn säger att `curbpack.json` inte listar beskrivningen.

**C. Behåll EP-16: repo-filer och `check_configs`-sökvägar.**  
Det bryter CLN-09.

### Rekommenderat beslut

**A.** curbcheck läser det skickade registret och därefter `~/.curbpack/check_configs/`. Ingen lista i `curbpack.json`. En ogiltig fil i användarkatalogen stoppar körningen innan resultatfil.

---

## Fråga 2 — Vad gör `--add-check`, och vad händer med gamla repo-filer?

### Kontext

Idag validerar `curbcheck --add-check <descriptor.json> --repo <product-repo>` beskrivningen, skriver `check_configs/<id>.json` i repot, och lägger sökvägen i `curbpack.json`. Studio sparar `curbpack.json` från en fast nyckellista och tappar `check_configs` redan idag.

CLN-09 säger att beskrivningen installeras med programmet. Den säger inte vad `--add-check` skriver, och inte om gamla filer i produktrepot ska läsas, flyttas eller lämnas.

Låsta CC-02-tester kräver dagens repo-sökväg. Om kontraktet byts är de testerna ett ersatt kontrakt, inte en regression att laga tillbaka.

### Problemet

Om `--add-check` fortsätter skriva i repot uppfylls inte CLN9-R01. Om gamla filer tyst flyttas ändras produktrepon utan att storyn säger det. Om `check_configs` i `curbpack.json` tas bort vid nästa sparning är det en kontraktsändring.

### Alternativ

**A. `--add-check` skriver `~/.curbpack/check_configs/<id>.json` och rör inte `curbpack.json`.**  
`--repo` behövs inte för att hitta beskrivningen. Gamla `check_configs/<id>.json` i produktrepot läses inte och flyttas inte. Nyckeln `check_configs` i `curbpack.json` ignoreras vid läsning och lämnas orörd.

**B. Samma skrivregel som A, men nästa Studio-sparning tar bort `check_configs` ur `curbpack.json`.**  
Filen städas. Det är en tyst kontraktsändring för repon som redan har nyckeln.

**C. `--add-check` skriver användarkatalogen och flyttar befintliga repo-filer dit.**  
Maskinen får beskrivningarna. Två repon med olika filer för samma id kan krocka.

**D. Behåll `--add-check` som idag.**  
Det bryter CLN-09.

### Rekommenderat beslut

**A.** `--add-check` skriver `~/.curbpack/check_configs/<id>.json` och rör inte `curbpack.json`. Befintliga repo-filer läses inte och flyttas inte. Nyckeln `check_configs` ignoreras och lämnas orörd i den här storyn. En senare städning kan ta bort nyckeln om du vill.

Konsekvens: EP-16:s körbeteende för extra Checks ersätts. Living pages som CLN-09 namnger följer den nya installationen. CC-02-tester som kräver repo-sökväg hanteras som ersatt kontrakt.

## Ditt beslut

```text
Ditt beslut fråga 1:
Alternativ A. Läs först det distribuerade registret checks/available_checks.json, därefter ~/.curbpack/check_configs/. Ett extra id ersätter inte ett distribuerat id. Fingerprint och liknande hör till en senare version.

Ditt beslut fråga 2:
Alternativ A. Custom Checks installeras på maskinen: ~/.curbpack/check_configs/<id>.json. De ska inte in i projektet. curbpack.json har inget med detta att göra. --add-check skriver användarkatalogen och rör inte curbpack.json. Gamla repo-filer läses inte och flyttas inte. Projektspecifika Checks är en senare uppdatering.
```
