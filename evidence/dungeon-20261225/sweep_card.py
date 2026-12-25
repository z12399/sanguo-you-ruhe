"""全卡池 × 常用五階銘文：放進後期骨架隊當第 7 張，看對 60～119 關 20 組敵陣的平均勝率。
骨架只用探地牢 0～2 池拿得到的卡。用法：python sweep_card.py <關數> <每敵場數> <輸出>"""
import json, sys, rogsim as R
st, n, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
BASE = [('童渊','神速'),('庞德','假死5'),('董袭','神速'),('左慈','神速'),('徐庶','神速'),('鞠义','还魂')]
INSC = ['神速','还魂','冥阵','豪气','重生5','假死5','多重5','缓速','城主','潜行5','天罡','花魂']
ids = R.level_ids(st); C = R.conflicts(); b = R.deck(BASE); used = {x[0] for x in b}
pool = [i for i in sorted(set(R.POOL[0]) | set(R.POOL[1]) | set(R.POOL[2])) if i not in used]
cand = [(i, k) for i in pool for k in INSC if R.IID[k] not in C[i]]
J, key = [], []
for sid in (16,):
    for l in ids: J.append((b, sid, 0, st, l))
    key.append(('基準', '', sid))
    for i, k in cand:
        d = b + ((i, R.STAR[i], R.IID[k]),)
        for l in ids: J.append((d, sid, 0, st, l))
        key.append((R.NAME[i], k, sid))
print(len(cand), '組合', len(J) * n, '場', flush=True)
res = []
B = len(ids) * 400
for a in range(0, len(J), B): res += R.run(J[a:a + B], n, tag='sw%d' % st, quiet=False)
rows = []
for q, key_ in enumerate(key):
    x = res[q * len(ids):(q + 1) * len(ids)]
    rows.append([100 * sum(o['win'] for o in x) / sum(o['n'] for o in x), *key_, [o['win'] for o in x]])
rows.sort(key=lambda r: -r[0])
json.dump(rows, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
print('基準', [r[0] for r in rows if r[1] == '基準'])
best = {}
for r in rows: best.setdefault(r[1], r)
for r in list(best.values())[:60]: print('%.1f %s[%s]' % (r[0], r[1], r[2]), end='  ')
