"""對指定敵陣、指定關數，用現有持牌從幾個起點同時深搜，找到的隊存進規劃隊庫。用法：python deep150.py <關數> <敵陣編號,…> <每個起點秒數> [起點數]"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
import rogsim as R, opt, brain as B, libd, draft
T, lids, secs = int(sys.argv[1]), [int(x) for x in sys.argv[2].split(',')], float(sys.argv[3]); K = int(sys.argv[4]) if len(sys.argv) > 4 else 3; own = [tuple(x) for x in B.load()['owned']]


def one(j):
    l, k = j; o = opt.Opt(own, T, [l], tag='dp%d_%d' % (l, k)); o.rng.seed(l * 10 + k * 7919 + len(own)); pos = {n: i for i, (n, _) in enumerate(own)}
    s = [] if k == 0 else libd.seeds(o, l, 14) + [(tuple(pos[n] for n in t), sid, 0) for t, sid in draft.own_teams(own, l, 16)]
    r = o.search(seeds=[c for c in dict.fromkeys(s) if o.ok(c[0])], iters=99, wide=320, per0=8, secs=secs, final=400, quiet=True)
    return l, [(p, [list(o.owned[i]) for i in c[0]], c[1], o.text(c)) for p, c in r[:6]]


J = [(l, k) for l in lids for k in range(K)]; by = {}
with ThreadPoolExecutor(3) as ex:
    for l, r in ex.map(one, J): by.setdefault(l, []).extend(r)
for l, v in by.items():
    v.sort(key=lambda z: -z[0]); print('%d %s 第%d關：' % (l, R.ROG[l].get('name'), T), '／'.join('%.0f%%' % (100 * x[0]) for x in v[:6]));
    for p, t, sid, tx in v[:2]: print('   %.0f%% %s' % (100 * p, tx))
    if T == draft.FAR:
        with open(R.WORK / 'draft-9.jsonl', 'a', encoding='utf-8') as f: f.write(json.dumps(dict(l=l, T=T, A=[], teams=[[t, sid, round(p, 3)] for p, t, sid, _ in v[:10]]), ensure_ascii=False) + '\n')
