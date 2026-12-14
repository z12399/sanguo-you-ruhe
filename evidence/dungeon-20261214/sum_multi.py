"""彙整 export_rog_multi 的手機結果：變體×關數 的整體勝率、各敵陣勝率。
用法: python sum_multi.py <匯出目錄> [--by-enemy]"""
import collections, json, sys
rows = [json.loads(l) for l in open(sys.argv[1] + '/phone-results.jsonl', encoding='utf-8') if l.startswith('{')]
g = collections.defaultdict(lambda: [0, 0, 0])
for r in rows:
    name, stage, lid = r['label'].rsplit('/', 1)[0].split('@')
    k = (name, int(stage), lid)
    if 'error' in r: g[k][2] += 1; continue
    g[k][0] += r['down_win']; g[k][1] += 1
names = sorted({k[0] for k in g}); stages = sorted({k[1] for k in g}); lids = sorted({k[2] for k in g}, key=int)
for st in stages:
    print(f'== 第 {st} 關 ==')
    res = []
    for n in names:
        per = {l: g[(n, st, l)] for l in lids}
        tot = sum(v[0] for v in per.values()) / max(1, sum(v[1] for v in per.values()))
        res.append((tot, n, per))
    for tot, n, per in sorted(res, reverse=True):
        line = f'{tot*100:5.1f}% {n}'
        if '--by-enemy' in sys.argv:
            line += '  ' + ' '.join(f'{l}:{per[l][0]*100//max(1,per[l][1]):3d}' for l in lids)
        err = sum(v[2] for v in per.values())
        print(line + (f'  錯{err}' if err else ''))
