"""較省的找隊搜尋：換卡時優先試「好隊裡常出現的卡」，每輪候選少一點、多走幾輪。介面同 opt.Opt.search。"""
import collections, random, time
import rogsim as R, opt, draft


def prior(own, T0=150):
    """每張持牌、每種兵法在各敵陣好隊裡出現的比例（各敵陣等權）。"""
    have = {n for n, _ in own}; best = {}; rows = collections.defaultdict(list)
    for s in draft.samples():
        if s.get('T', 114) < T0: continue
        for t, sid, p in s['teams']:
            if all(n in have for n, _ in t): rows[s['l']].append((p, [n for n, _ in t], sid)); best[s['l']] = max(best.get(s['l'], 0), p)
    C, S = collections.Counter(), collections.Counter()
    for l, v in rows.items():
        g = [x for x in v if x[0] >= .7 * best[l]]
        for p, t, sid in g:
            S[sid] += 1 / len(g)
            for n in t: C[n] += 1 / len(g)
    return C, S


_P = {}


class Fast(opt.Opt):
    """新卡（隊庫裡還沒用過的）給中等權重，免得永遠試不到。"""
    def __init__(s, owned, *a, mix=.3, **k):
        super().__init__(owned, *a, **k); key = tuple(sorted(n for n, _ in s.owned)); t = time.time()
        if key not in _P or t - _P[key][0] > 900: _P[key] = (t, *prior(s.owned))
        s.setup(_P[key][1], _P[key][2], mix)

    def setup(s, C, S, mix=.3):
        for n, _ in s.owned:
            if n not in C: C[n] = draft.LATE.get(n, 0) * 6
        z = sum(C.get(n, 0) for n, _ in s.owned) or 1; s.pw = [mix / len(s.owned) + (1 - mix) * C.get(n, 0) / z for n, _ in s.owned]
        z = sum(S.values()) or 1; s.sw = [.3 / len(s.sids) + .7 * S.get(i, 0) / z for i in s.sids]; return s

    def _nb(s, c, k):
        t, sid, g = c; r = s.rng; out = set(); tries = 0; bench = [i for i in range(len(s.owned)) if i not in t]; bw = [s.pw[i] for i in bench]
        while len(out) < k and tries < k * 20:
            tries += 1; u = list(t); a = r.random(); s2 = sid
            if a < .46: u[r.randrange(len(u))] = r.choices(bench, bw)[0]
            elif a < .62 and len(u) > 1: i, j = r.sample(range(len(u)), 2); u[i], u[j] = u[j], u[i]
            elif a < .76 and len(u) > 1: x = u.pop(r.randrange(len(u))); u.insert(r.randrange(len(u) + 1), x)
            elif a < .87: u.insert(r.randrange(len(u) + 1), r.choices(bench, bw)[0])
            elif a < .91 and len(u) > 4: u.pop(r.randrange(len(u)))
            elif a < .95 and len(u) > 1:                                    # 換一張同時挪位置
                u.pop(r.randrange(len(u))); u.insert(r.randrange(len(u) + 1), r.choices(bench, bw)[0])
            else: s2 = r.choices(s.sids, s.sw)[0]
            u = tuple(u)
            if s.ok(u): out.add((u, s2, g))
        return out

    def rand(s):
        r = s.rng
        while True:
            w = {i: s.pw[i] for i in range(len(s.owned))}; t = []
            while w and len(t) < 8:
                i = r.choices(list(w), list(w.values()))[0]; del w[i]
                if s.ok(tuple(t + [i])): t.append(i)
            if s.ok(tuple(t)): return (tuple(t), r.choices(s.sids, s.sw)[0], s.gates[0])

    def search(s, seeds=(), secs=40, wide=300, final=500, nbase=8, cand=330, **_):
        t0 = time.time(); start = [c for c in seeds if s.ok(c[0])]; s.eval(start + [s.rand() for _ in range(wide)], 8, 0); s.eval(s.top(36), 40, 1); s.eval(s.top(10), 160, 2)
        while time.time() - t0 < secs:
            nb = set(); B = s.base(nbase); w = [1 / (q + 2) for q in range(len(B))]; z = sum(w)
            for c, x in zip(B, w): nb |= s.neighbors(c, max(8, int(cand * x / z)))
            s.eval(list(nb), 8, 0); s.eval(s.top(24), 40, 1); s.eval(s.top(6), 160, 2)
        fin = s.top(8); s.eval(fin, final, 9); return sorted(((s.stat[(c, 9)][0] / s.stat[(c, 9)][1], c) for c in fin), key=lambda x: -x[0])


class Few(Fast):
    """第 m0 張以後是還沒拿到的卡，一隊最多用 maxnew 張。"""
    m0, maxnew, out = 0, 3, frozenset()                      # out＝不准用的卡（逼它找別的結構）
    def ok(s, t): return sum(i >= s.m0 for i in t) <= s.maxnew and not any(i in s.out for i in t) and super().ok(t)


def other(o, sid):
    """這個搜尋物件不准用兵法 sid，逼它走別的打法。"""
    w = dict(zip(o.sids, o.sw)); o.sids = [x for x in o.sids if x != sid]; o.sw = [w[x] for x in o.sids]


def deep(owned, stage, lid, secs, seeds=(), tag='fd', final=1000, alt=()):
    """三個起點各搜 secs 秒，再把各自的好隊放在一起收尾：現有種子／別組敵陣的好隊（alt，cross.py 互試出來的）／同樣用 alt 但不准用目前最好那隊的兵法。
    沒給 alt 時照舊（全部種子／少數種子／從零）。回傳 (物件, [(勝率, 候選)…])，格式同 deepw.deep。"""
    from concurrent.futures import ThreadPoolExecutor
    seeds = [c for c in dict.fromkeys(seeds)]; ban = seeds[0][1] if seeds and alt else None

    def one(k):
        o = Fast(owned, stage, [lid], tag='%s%d' % (tag, k)); o.rng.seed(time.time_ns() + k)
        s = seeds if k == 0 else (list(alt) if alt else seeds[1::2][:6]) if k == 1 else [c for c in alt if c[1] != ban]
        if k == 2 and ban: other(o, ban)
        r = o.search(seeds=s, wide=(120, 200, 300)[k] if not alt else 100, secs=secs, final=300); return r, o.fights, o.top(10)
    with ThreadPoolExecutor(3) as ex: V = list(ex.map(one, range(3)))
    o = Fast(owned, stage, [lid], tag=tag); r = o.search(seeds=[c for r, _, t in V for c in [x[1] for x in r[:4]] + t[:6]] + seeds[:4], wide=20, secs=max(8, secs * .25), final=final)
    o.info = '各起點 %s，共 %d 萬場' % ('/'.join('%.0f' % (100 * r[0][0]) for r, _, _ in V), (sum(f for _, f, _ in V) + o.fights) // 10000); return o, r


if __name__ == '__main__':                                                   # 比較新舊搜尋：同樣起點、同樣時間
    import sys
    from concurrent.futures import ThreadPoolExecutor
    import brain as B
    own = [tuple(x) for x in B.load()['owned']]; C, S = prior(own); print('常用卡', ' '.join('%s%.1f' % x for x in C.most_common(28))); print('兵法', S.most_common(9)); secs = float(sys.argv[2])
    for l in map(int, sys.argv[1].split(',')):
        def one(j):
            m, k = j; o = (Fast if m else opt.Opt)(own, draft.TL(l), [l], tag='ab%d%d' % (m, k)); o.rng.seed(k * 31 + l); m and o.setup(C, S)
            r = o.search(seeds=[], secs=secs, wide=300, final=400) if m else o.search(seeds=[], iters=99, wide=300, per0=8, secs=secs, final=400, quiet=True); return r[0][0], o.fights
        with ThreadPoolExecutor(4) as ex: a = list(ex.map(one, [(m, k) for k in range(2) for m in (0, 1)]))
        print(l, R.ROG[l].get('name'), '舊 %s｜新 %s' % ('/'.join('%.0f%%(%dk)' % (100 * p, f // 1000) for p, f in a[::2]), '/'.join('%.0f%%(%dk)' % (100 * p, f // 1000) for p, f in a[1::2])), flush=True)
