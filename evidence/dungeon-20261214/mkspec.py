"""以卡名寫陣容，產生 export_rog_multi 的 SPEC，並檢查統率（基礎統率＋銘文稀有度費用，CommonConfig InscriptionCost）。
用法: python mkspec.py <陣容.json> <輸出spec.json>
陣容.json: {"stages":[45],"level_ids":[...],"seeds":N,"sids":[16,15],"variants":{名:[["马腾",""],["孟获","暴击5"],...]}}
星級一律取該卡 maxstar。"""
import csv, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
pool = {r['名稱']: r for r in csv.DictReader(open(HERE / 'pool-lv56.csv', encoding='utf-8'))}
ins = {}
for line in open(HERE.parent / 'dungeon-20261212/inscriptions.txt', encoding='utf-8'):
    p = line.split(' ', 3)
    if len(p) >= 3: ins.setdefault(p[2], (int(p[0]), int(p[1].replace('rare', '').rstrip('!') or 0)))
INS_COST = [0, 0, 1, 1, 2, 2, 3, 3, 4]
def cap(stage): return 124 + 2 * (stage // 5)
src = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
variants = {}
for name, cards in src['variants'].items():
    out, cost = [], 0
    for cn, iname in cards:
        r = pool[cn]; iid, rare = ins[iname] if iname else (0, 0)
        cost += int(r['統率']) + (INS_COST[rare - 1] if rare else 0)
        out.append([int(r['id']), int(r['星']), iid])
    over = [s for s in src['stages'] if cost > cap(s)]
    print(f'{name}: 統率 {cost}' + (f'  超過上限於第 {over} 關' if over else ''))
    for sid in src['sids']:
        variants[f'{name}-s{sid}'] = {'cards': out, 'sid': sid}
seeds = src['seeds'] if isinstance(src['seeds'], list) else list(range(1, src['seeds'] + 1))
json.dump({'stages': src['stages'], 'level_ids': src['level_ids'], 'seeds': seeds, 'variants': variants},
          open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
