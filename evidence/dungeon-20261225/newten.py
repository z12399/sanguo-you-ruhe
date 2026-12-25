"""第 300 關後才出現的敵陣（329～338）：用現有的牌在第 312 關搜好隊，存進規劃隊庫。用法：python newten.py <每組秒數> [敵陣 …]"""
import json, sys, time
from concurrent.futures import ThreadPoolExecutor
import rogsim as R, brain as B, draft, fast

own = [tuple(x) for x in B.load()['owned']]; secs = float(sys.argv[1]); L = [int(x) for x in sys.argv[2:]] or list(range(329, 339)); T = draft.LAST
pool = [(tuple(n for n in t), s) for l in list(range(300, 339)) for t, s in draft.own_teams(own, l, 2)]


def one(l, k):
    o = fast.Fast(own, T, [l], tag='nt%d' % k); o.rng.seed(time.time_ns() + k); pos = {n: i for i, (n, _) in enumerate(own)}
    s = [(tuple(pos[n] for n in t), sid, 0) for t, sid in draft.own_teams(own, l, 16) + (pool if k == 0 else [])]; s = [c for c in dict.fromkeys(s) if o.ok(c[0])] if k < 2 else []
    r = o.search(seeds=s, wide=(150, 250, 350)[k], secs=secs, final=400); return [(p, [list(o.owned[i]) for i in c[0]], c[1], o.text(c)) for p, c in r[:5]]


for l in L:
    with ThreadPoolExecutor(3) as ex: V = list(ex.map(lambda k: one(l, k), range(3)))
    r = sorted((x for v in V for x in v), key=lambda z: -z[0])
    with open(R.WORK / 'draft-9.jsonl', 'a', encoding='utf-8') as f: f.write(json.dumps(dict(l=l, T=T, A=[], teams=[[t, sid, round(p, 3)] for p, t, sid, _ in r[:8]]), ensure_ascii=False) + '\n')
    print(time.strftime('%H:%M:%S'), '%s%d %.0f%%（各起點 %s）' % (R.ROG[l].get('name'), l, 100 * r[0][0], '/'.join('%.0f' % (100 * v[0][0]) for v in V)), r[0][3], flush=True)
