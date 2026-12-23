# Převede src/data/real/*.txt -> src/data/real/generated.ts (spouští se při úpravě dat)
import glob, json, os
out = {}
for f in sorted(glob.glob('real/*.txt')):
    team = None; rows = []
    for line in open(f, encoding='utf-8'):
        line = line.strip()
        if not line: continue
        if line.startswith('#'):
            if team is None: team = line[1:].split()[0]
            continue
        p = line.split('|')
        num, name, pos, born, nat, shoots, gp, g, a = p[:9]
        flags = p[9] if len(p) > 9 else ''
        first, last = name.split(' ', 1)
        rows.append([int(num) if num.isdigit() else 0, first, last, pos, int(born), nat, shoots or 'L', int(gp or 0), int(g or 0), int(a or 0), flags.strip()])
    out[team] = rows
# 1) duplicity: hráč na víc soupiskách (hostování, B-tým) – přednost má extraliga (elh_*), pak větší počet zápasů
import unicodedata, re
norm = lambda s: re.sub(r'[^a-z]', '', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower())
order = sorted(out.keys(), key=lambda t: 0 if os.path.exists(f'real/elh_{t.lower()}.txt') else 1)
seen = {}
loans = []
for t in order:
    keep = []
    for r in out[t]:
        k = norm(r[1] + r[2]) + str(r[4])
        if k in seen:
            # hráč je i v jiném (vyšším) klubu: v nižším hraje na hostování
            loans.append([seen[k], t, r[1], r[2], r[4]])
            continue
        seen[k] = t; keep.append(r)
    out[t] = keep
# 1b) skutečné konce smluv z eliteprospects (sloupec CTRCT): scripts/ep/ctr/<TEAM>.txt  'Jméno|rok|27/28'
ctr = {}
for f in glob.glob('ctr/*.txt'):
    t = os.path.basename(f)[:-4]
    for line in open(f, encoding='utf-8'):
        p = line.strip().split('|')
        if len(p) < 3: continue
        m = re.match(r'\s*(\d\d)/(\d\d)', p[2])
        if m: ctr[(t, norm(p[0]) + p[1].strip())] = 2000 + int(m.group(1))
hits = 0
for t, rows in out.items():
    for r in rows:
        end = ctr.get((t, norm(r[1] + r[2]) + str(r[4])), 0)
        if not end:  # hráč mohl změnit klub – zkus podle jména kdekoli
            end = next((v for (tt, k), v in ctr.items() if k == norm(r[1] + r[2]) + str(r[4])), 0)
        if end: hits += 1
        r.append(end)
print('smlouvy z EP:', hits)
# 1c) zahraniční ligy (hráči „naoko“ v zahraničí): src/data/real/abroad/<LIGA>.txt, bloky '@Tým' a řádky 'Jméno|G/D/F|rok|NAT|konec smlouvy (26 = 26/27)'
abroad = {}
for f in sorted(glob.glob('real/abroad/*.txt')):
    lg = os.path.basename(f)[:-4]
    teams = {}; cur = None
    for line in open(f, encoding='utf-8'):
        line = line.strip()
        if not line: continue
        if line.startswith('@'): cur = line[1:].strip(); teams[cur] = []; continue
        p = line.split('|')
        if len(p) < 4 or not p[2].strip().isdigit(): continue
        nat = {'LVA': 'LAT', 'SVN': 'SLO', 'DNK': 'DEN', 'DEU': 'GER', 'CHE': 'SUI', 'NLD': 'NED'}.get(p[3].strip(), p[3].strip())
        end = 2000 + int(p[4]) if len(p) > 4 and p[4].strip().isdigit() else 0
        teams[cur].append([p[0].strip(), p[1].strip(), int(p[2]), nat, end])
    abroad[lg] = teams
print('zahraničí:', {k: sum(len(v) for v in t.values()) for k, t in abroad.items()})
# 2) přeplněné soupisky: max 36, pryč nejdřív hostující s nejméně zápasy
for t, rows in out.items():
    while len(rows) > 36:
        cand = sorted([r for r in rows if 'L' in r[10]] or rows, key=lambda r: r[7])
        g = sum(1 for r in rows if r[3] == 'G')
        victim = next((r for r in cand if not (r[3] == 'G' and g <= 3)), cand[0])
        rows.remove(victim)
src = '// VYGENEROVÁNO scripts/buildRosters.py z src/data/real/*.txt – needitovat ručně\n'
src += '// Zdroj: eliteprospects.com (soupisky 2026/27, zápasy/body hráče za klub v nejvyšší soutěži)\n'
src += '/** [číslo, jméno, příjmení, post, rok nar., národnost, hůl, GP, G, A, příznaky, konec smlouvy (sezóna začínající tímto rokem, 0 = neznámý)] */\n'
src += 'export type GenRow = [number, string, string, string, number, string, string, number, number, number, string, number?];\n'
src += 'export const GENERATED_ROSTERS: Record<string, GenRow[]> = ' + json.dumps(out, ensure_ascii=False) + ';\n'
import datetime
version = datetime.datetime.now().strftime('%Y-%m-%d.%H%M')
src += f"export const DATA_VERSION = '{version}';\n"
src += '/** Hráč vlastněný klubem [0], hostuje v [1] (jméno, příjmení, rok narození). */\n'
src += 'export const GENERATED_LOANS: [string, string, string, string, number][] = ' + json.dumps(loans, ensure_ascii=False) + ';\n'
src += '/** zahraniční ligy: liga → tým → [jméno, post, rok narození, národnost, konec smlouvy] */\n'
src += 'export const GENERATED_ABROAD: Record<string, Record<string, [string, string, number, string, number][]>> = ' + json.dumps(abroad, ensure_ascii=False) + ';\n'
open('generated.ts', 'w', encoding='utf-8').write(src)  # pro zdrojáky hry (src/data/real/generated.ts)
print({k: len(v) for k, v in out.items()}, sum(len(v) for v in out.values()), 'hostování:', len(loans))

# datový balík pro aktualizace ve hře (nahrává se na GitHub Pages: hokej-data/datapack.json)
pack = {'format': 1, 'version': version, 'season': '2026/27', 'source': 'eliteprospects.com – soupisky 2026/27, zápasy a body hráče za klub', 'rosters': out, 'loans': loans, 'abroad': abroad}
# změny proti minulému balíku: kdo kam přešel, kdo přibyl (seznam se ukáže ve hře)
old = {}
try: old = json.load(open('../datapack.json', encoding='utf-8'))
except Exception: pass
def idx(rs):
    m = {}
    for t, rows in (rs or {}).items():
        for r in rows: m[norm(r[1] + r[2]) + str(r[4])] = (t, r[1] + ' ' + r[2])
    return m
def idx_ab(ab):
    m = {}
    for lg, teams in (ab or {}).items():
        for t, rows in teams.items():
            for r in rows: m[norm(r[0]) + str(r[2])] = (f'{t} ({lg})', r[0])
    return m
a, b = idx(old.get('rosters')), idx(out)
# zahraniční ligy taky (jen když je starý balík obsahuje, ať první naplnění ligy nezahltí seznam)
oa, na = idx_ab(old.get('abroad')), idx_ab(abroad)
old_lgs = set((old.get('abroad') or {}).keys())
for k, v in na.items():
    if k in oa: a.setdefault(k, oa[k])
for k, v in oa.items(): a.setdefault(k, v)
for k, v in na.items():
    lg = v[0].rsplit('(', 1)[-1].rstrip(')')
    if lg in old_lgs or k in oa: b.setdefault(k, v)
today = datetime.datetime.now().strftime('%Y-%m-%d')
new_changes = []
for k, (t, name) in b.items():
    if k in a and a[k][0] != t: new_changes.append(f'{name}: {a[k][0]} → {t}')
    elif k not in a and a: new_changes.append(f'{name}: nově v {t}')
for k, (t, name) in a.items():
    if k not in b: new_changes.append(f'{name}: odchází z {t}')
hist = [{'date': today, 'version': version, 'items': new_changes[:200]}] if new_changes else []
pack['changes'] = (hist + (old.get('changes') or []))[:30]
json.dump(pack, open('../datapack.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('../datapack.json', version, 'změn:', len(new_changes))
