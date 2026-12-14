"""彙整單卡價值掃描：核心、消融、每張卡最佳用法（換哪張或加第 8 張）。
用法: python sum_sweep.py <目錄1> [<目錄2> ...] > 結果.txt"""
import collections, csv, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
pool = {r['名稱']: r for r in csv.DictReader(open(HERE / 'pool-lv56.csv', encoding='utf-8'))}
g = collections.defaultdict(lambda: [0, 0]); per = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
for d in sys.argv[1:]:
    for l in open(Path(d) / 'phone-results.jsonl', encoding='utf-8'):
        if not l.startswith('{'): continue
        r = json.loads(l)
        if 'error' in r: continue
        name, st, lid = r['label'].rsplit('/', 1)[0].split('@')
        name = name.rsplit('-s', 1)[0]
        g[name][0] += r['down_win']; g[name][1] += 1
        per[name][lid][0] += r['down_win']; per[name][lid][1] += 1
rate = {k: w / n for k, (w, n) in g.items()}
base = rate['核心']
def row(k): return ' '.join(f'{l}:{per[k][l][0]*100//per[k][l][1]:3d}' for l in sorted(per[k], key=int))
print(f'核心 {base*100:.1f}%  ' + row('核心'))
print('== 消融（拿掉一張）==')
for k in sorted((k for k in rate if k.startswith('去')), key=lambda k: rate[k]):
    print(f'{rate[k]*100:5.1f}% ({(rate[k]-base)*100:+5.1f}) {k}')
best = {}
for k, v in rate.items():
    if '換' in k or '加第8張' in k:
        c = k.split('換')[0] if '換' in k else k.replace('加第8張', '')
        if c not in best or v > best[c][0]: best[c] = (v, k)
print('== 每張卡最佳用法 ==')
for c, (v, k) in sorted(best.items(), key=lambda x: -x[1][0]):
    r = pool[c]
    print(f"{v*100:5.1f}% ({(v-base)*100:+5.1f}) {k}  [{r['稀有']}{r['星']}★ {r['勢力']} 統率{r['統率']} 卡池{r['卡池']}]  {row(k)}")
