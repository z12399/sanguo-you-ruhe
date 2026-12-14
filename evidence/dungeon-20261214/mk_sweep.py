"""單卡價值掃描：以參考核心（上一輪群雄隊，無銘文）為底，把卡池每張卡分別換進每個位置，
另加「拿掉某張」的消融。統率超過該關上限的組合略過。輸出 4 份 SPEC 供平行匯出。
用法: python mk_sweep.py <關數> <種子數> <兵法id> <輸出前綴>"""
import csv, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / 'pool-lv56.csv', encoding='utf-8')))
pool = {r['名稱']: r for r in rows}
stage, nseed, sid, prefix = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
cap = 124 + 2 * (stage // 5)
CORE = ['兀突骨', '汉献帝', '孟获', '鞠义', '张让', '马腾', '黄忠']
cands = [r['名稱'] for r in rows if ('0' in r['卡池'] or '1' in r['卡池']) and r['稀有'] in ('S', 'A', 'B') and r['名稱'] not in CORE]
def card(n): r = pool[n]; return [int(r['id']), int(r['星']), 0]
def cost(ns): return sum(int(pool[n]['統率']) for n in ns)
variants = {'核心': [card(n) for n in CORE]}
for i, n in enumerate(CORE):
    variants[f'去{n}'] = [card(m) for j, m in enumerate(CORE) if j != i]
skipped = 0
for c in cands:
    for i, n in enumerate(CORE):
        ns = CORE[:i] + [c] + CORE[i + 1:]
        if cost(ns) > cap: skipped += 1; continue
        variants[f'{c}換{n}'] = [card(m) for m in ns]
    ns = CORE + [c]
    if cost(ns) <= cap: variants[f'{c}加第8張'] = [card(m) for m in ns]
names = list(variants)
print(len(cands), '張候選', len(names), '個變體', '略過超統率', skipped, '上限', cap)
for k in range(4):
    sub = {n + f'-s{sid}': {'cards': variants[n], 'sid': sid} for n in names[k::4]}
    json.dump({'stages': [stage], 'level_ids': list(range(100, 113)), 'seeds': list(range(1, nseed + 1)), 'variants': sub},
              open(f'{prefix}{k}.json', 'w', encoding='utf-8'), ensure_ascii=False)
