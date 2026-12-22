# Data pro Hokejového manažera

`datapack.json` = soupisky (extraliga, 1. liga, 2. liga 2026/27) pro hru Hokejový manažer.
Hra si odsud stahuje aktualizace (tlačítko „Zkontrolovat aktualizace“ na úvodní obrazovce).

Zdroj soupisek je ve složce `zdroj/` (textové soubory klubů). Postup úpravy je v `zdroj/JAK-AKTUALIZOVAT.md`: uprav soubory, v `zdroj/` spusť `python3 build.py`, commitni a pushni.
Hra si nový balík stáhne sama při spuštění a ukáže seznam změn.
Hra bere balík jen tehdy, když je jeho `version` novější než ten, co už má.

Zdroj údajů: eliteprospects.com (soupisky, zápasy a body hráčů za klub). Hodnocení hráčů počítá hra sama.
