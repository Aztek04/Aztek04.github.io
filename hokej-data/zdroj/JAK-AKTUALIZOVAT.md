# Jak aktualizovat soupisky (pro týdenní úlohu i ručně)

Hra si při spuštění stahuje `hokej-data/datapack.json`. Nový balík vznikne takhle:

1. Uprav textové soubory v `zdroj/real/` (jeden soubor = jeden klub).
   - hlavička: `# PCE` (zkratka klubu)
   - hráč: `číslo|Jméno Příjmení|pozice|rok narození|národnost|hůl|zápasy|góly|asistence|příznaky`
     např. `22|Roman Will|G|1992|CZE|L|189|0|0|`
   - přestup mezi českými/slovenskými kluby = přesuň řádek do souboru nového klubu
   - odchod do zahraničí = smaž řádek a přidej hráče do `zdroj/real/abroad/<LIGA>.txt`
     pod blok `@Název týmu` ve tvaru `Jméno Příjmení|G/D/F|rok|NAT|konec smlouvy (26 = 26/27)`
   - konce smluv: `zdroj/ctr/<KLUB>.txt` řádky `Jméno Příjmení|rok narození|27/28`
2. V `zdroj/` spusť `python3 build.py` – zapíše `../datapack.json` a doplní seznam změn (`changes`).
3. Commitni a pushni. Hra novou verzi stáhne sama.

Pravidla: jen oficiálně potvrzené přestupy (klub, liga, ČTK, hokej.cz, nhl.com). Spekulace ne.
Statistiky hráčů se nemění ručně – stačí přesuny, příchody, odchody a konce kariér.
