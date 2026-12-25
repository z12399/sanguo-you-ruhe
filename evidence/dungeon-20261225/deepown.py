"""背景深搜：只用現有持牌，對後段最耗次數的敵陣（draft.use × 還會遇到幾次）從 3 個起點各搜一段時間，好隊存進規劃隊庫。
推關程式在算的時候（busy 檔）讓它先跑；電量低於 30% 就停，只用推關剩下的電（libd.power）。用法：python deepown.py <總秒數上限> <每組秒數> [每組之後休息秒數]"""
import collections, json, sys, time
from concurrent.futures import ThreadPoolExecutor
import rogsim as R, brain as B, libd, draft, fast


def idle():
    b = R.WORK / 'busy'
    while (b.exists() and time.time() - b.stat().st_mtime < 420) or not libd.power(30, 34, '-bg'): time.sleep(5)


def one(own, l, T, secs, k):
    o = fast.Fast(own, T, [l], tag='do%d' % k); o.rng.seed(time.time_ns() + k); pos = {n: i for i, (n, _) in enumerate(own)}
    s = [(tuple(pos[n] for n in t), sid, 0) for t, sid in draft.own_teams(own, l, 16)] + libd.seeds(o, l, 10); s = [c for c in dict.fromkeys(s) if o.ok(c[0])]
    s = s if k == 0 else s[1::2][:6] if k == 1 else []                                   # 全部種子／只給一部分／完全從零開始
    r = o.search(seeds=s, wide=(120, 200, 300)[k], secs=secs, final=500); return [(p, [list(o.owned[i]) for i in c[0]], c[1], o.text(c)) for p, c in r[:5]]


def main(limit, secs, rest):
    t0 = time.time(); last = None; bs = None; F = R.WORK / 'deepown-seen.json'                 # 每組搜過幾次，重開程式也記得
    try: seen = collections.Counter({int(k): v for k, v in json.load(open(F, encoding='utf-8')).items()})
    except Exception: seen = collections.Counter()
    while time.time() - t0 < limit:
        idle(); d = B.load(); own = [tuple(x) for x in d['owned']]; wt = draft.weights(libd.stage_now(d))
        if bs is None or sorted(own) != last: bs = dict(draft.bases(own, 'dob')); last = sorted(own); seen = collections.Counter({k: v * .6 for k, v in seen.items()})
        l = max(wt, key=lambda l: wt[l] * draft.use(bs[l]) / (1 + seen[l]) ** 1.5); seen[l] += 1; T = draft.TL(l); a = bs[l]; json.dump(seen, open(F, 'w', encoding='utf-8'))
        with ThreadPoolExecutor(3) as ex: V = list(ex.map(lambda k: one(own, l, T, secs, k), range(3)))
        r = sorted((x for v in V for x in v), key=lambda z: -z[0]); bs[l] = max(a, r[0][0] - .01)
        with open(R.WORK / 'draft-9.jsonl', 'a', encoding='utf-8') as f: f.write(json.dumps(dict(l=l, T=T, A=[], teams=[[t, sid, round(p, 3)] for p, t, sid, _ in r[:8]]), ensure_ascii=False) + '\n')
        print(time.strftime('%H:%M:%S'), '%s%d 第%d關 %.0f%% → %.0f%%（各起點 %s）' % (R.ROG[l].get('name'), l, T, 100 * a, 100 * r[0][0], '/'.join('%.0f' % (100 * v[0][0]) for v in V)), r[0][3], flush=True); time.sleep(rest)


if __name__ == '__main__': main(float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 0)
