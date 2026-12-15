# Data pro Hokejového manažera

`datapack.json` = soupisky (extraliga, 1. liga, 2. liga 2026/27) pro hru Hokejový manažer.
Hra si odsud stahuje aktualizace (tlačítko „Zkontrolovat aktualizace“ na úvodní obrazovce).

Nová verze: ve zdrojácích hry spusť `python3 scripts/buildRosters.py` a nahraď tímto souborem `hokej-data/datapack.json`.
Hra bere balík jen tehdy, když je jeho `version` novější než ten, co už má.

Zdroj údajů: eliteprospects.com (soupisky, zápasy a body hráčů za klub). Hodnocení hráčů počítá hra sama.
