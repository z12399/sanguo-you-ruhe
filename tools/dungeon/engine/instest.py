"""選銘文每一輪要打幾場才划算：在「每隊真正勝率已知」的假世界裡出題，比不同配置（picks.INS_RUN）挑得準不準、打了幾場。不連手機，也不碰正式的隊庫。
用法：python instest.py <種子> <最多幾秒> '{"now": {}, "more300": {"last": [300, 0]}}'　可以同時開好幾個種子，再用 python instest.py sum <第一個設定的名字> 合起來看。
假世界只用來比「場數和誤差」：卡和銘文的強弱是亂編的，不能拿來看哪張卡好。同一種效果的高階銘文一定比低階強一點（每升一級加 UP），和遊戲一樣；環境變數 SG_LIFT=1＝每題都放一個升級版；SG_REPS=4＝同一題換亂數重打 4 次取平均。
比新舊兩版選法一定要設 SG_REPS：只打一次的話，同一題差 0.1 次也可能只是運氣（2027-01-02 就被騙過一次）。"""
import collections, glob, json, math, os, random, sys, tempfile, time, zlib
OUT = os.path.join(tempfile.gettempdir(), 'sg-instest'); os.makedirs(OUT, exist_ok=True)
UP = .12; STAGES, GOALS = (30, 60, 90, 150, 215, 260, 352), (.95, .97, .98, .987, .993, .997); REPS = int(os.environ.get('SG_REPS', 1))      # 出題的關數；隊庫最好的隊平均勝率調到多少


def summary(ref):
    O = [x for f in glob.glob(OUT + '/*.json') for x in json.load(open(f, encoding='utf-8'))]
    for name, P in (('全部', O), ('平均勝率 98% 以上', [x for x in O if x['avg'] >= .98]), ('98% 以下', [x for x in O if x['avg'] < .98])):
        n = len(P)
        if n < 3: continue
        print('%s %d 題，最好的選擇平均省 %.3f 次' % (name, n, sum(x['best'] for x in P) / n))
        for k in P[0]['by']: d = [x['by'][k][0] - x['by'][ref][0] for x in P]; m = sum(d) / n; print('  %-10s 離最好差 %.3f；比 %s 多省 %+.3f±%.3f；%.0f 場' % (k, sum(x['best'] - x['by'][k][0] for x in P) / n, ref, m, (sum((y - m) ** 2 for y in d) / (n - 1) / n) ** .5, sum(x['by'][k][1] for x in P) / n))


def world(own, pts, r, rng, goal, old):
    """替每組敵陣爬山找一批隊當隊庫，整體難度調到平均勝率＝goal。old＝隊庫已經打過很多場（True）或剛建好（False）。回傳 (隊庫, 真正勝率的函式)。"""
    H, KIN = {}, {}

    def h(*a):
        if a not in H: H[a] = (zlib.crc32(repr(a).encode()) % 100000) / 100000 - .5
        return H[a]

    def kin(i):
        """(這個銘文那一種效果最低階的是誰, 比它高幾級)"""
        if i not in KIN: a = R.INAME[i]; low = [x for x, u in FINER.items() if a in u]; KIN[i] = (R.IID[min(low, key=lambda x: N.INS[x]['tier'])] if low else i, len({N.INS[x]['tier'] for x in low}))
        return KIN[i]

    def gift(i, c, l): r, n = kin(i); return (h('i', r, c) + .25) * .9 + h('il', r, l) * .3 + UP * n

    def score(d, sid, l, T): return sum(R.COST[c] * .10 + h('c', c) * .5 + h('cl', c, l) * .9 + h('pos', c, q) * .25 + (gift(i, c, l) if i else 0) for q, (c, _, i) in enumerate(d)) + h('s', sid, l) * .8 - T / 160
    L = list(own.items()); E, C = [know.enc(x) for x in L], [know.cost(x) for x in L]; lib = {}
    for l, T in pts:
        cap, got = R.cap(T), {}; val = lambda t, s: got.setdefault((t, s), score([E[i] for i in t], s, l, T))
        for _ in range(3):
            t = []
            for i in r.sample(range(len(L)), len(L)):
                if len(t) < 8 and sum(C[k] for k in t) + C[i] <= cap: t.append(i)
            t, sid = tuple(t), r.randint(1, 16); v = val(t, sid)
            for _ in range(260):
                u, s, x = list(t), sid, r.random()
                if x < .72:
                    k = r.randrange(len(L))
                    if k in u: continue
                    u[r.randrange(len(u))] = k
                elif x < .92: a, b = r.sample(range(len(u)), 2); u[a], u[b] = u[b], u[a]
                else: s = r.randint(1, 16)
                if sum(C[k] for k in u) <= cap and val(tuple(u), s) > v: t, sid, v = tuple(u), s, val(tuple(u), s)
        lib[(l, T)] = sorted(got.items(), key=lambda z: -z[1])[:45]
    lo, hi = -5., 25.; p = lambda v, x: 1 / (1 + math.exp(-2.2 * (v - x)))
    for _ in range(40):
        x = (lo + hi) / 2
        if sum(w * p(lib[q][0][1], x) for q, w in pts.items()) / sum(pts.values()) > goal: lo = x
        else: hi = x
    T0 = {}
    for q, G in lib.items():
        T0[q] = {}
        for k, ((t, sid), v) in enumerate(G): n = r.choice((700, 1000, 1600, 3000) if k < 2 else (160, 250, 400, 700) if k < 12 else (60, 90, 160)) if old else r.choice((160, 280)) if k < 12 else 60; T0[q][(tuple(L[i] for i in t), sid)] = [int(rng.binomial(n, p(v, x))), n, 9 * p(v, x) - 4, set()]
    return T0, lambda d, sid, l, T: p(score(d, sid, l, T), x)


def main(seed, secs, cfg):
    import numpy as np
    V = table.value(table.load()); rng = np.random.default_rng(seed); out, t0, fights, base = [], time.time(), [0], dict(picks.INS_RUN); picks.ready = lambda *a, **k: None; picks.late_ins = lambda c, i: 0.; true = None      # 只比打出來的部分，不算後段常用搭配的加分

    def run(jobs, n, **k):
        P = np.array([true(d, sid, l, T) for d, sid, _, T, l in jobs]); fights[0] += len(jobs) * n; return [dict(win=int(a), n=n, left_down=5 * p + rng.normal(0, 3 / n ** .5), left_up=4 * (1 - p)) for a, p in zip(rng.binomial(n, P), P)]
    R.run = run; K = know.Know()
    for q in range(10 ** 6):
        if time.time() - t0 > secs: break
        s = STAGES[(q + seed) % len(STAGES)]; r = random.Random(seed * 1000 + q); own = table.future(r, s - 1, V[min(V, key=lambda x: abs(x - s))]); pts = know.points(s, picks.horizon(s)); T0, true = world(own, pts, r, rng, GOALS[q % len(GOALS)], q % 2)
        opts = r.sample([i for i in offer.off_names(min(s, 400)).values() if i in R.IID], 5); top = {p: [(t, sid) for (t, sid), _ in sorted(D.items(), key=lambda z: -true([know.enc(x) for x in z[0][0]], z[0][1], *p))[:25]] for p, D in T0.items()}

        if os.environ.get('SG_LIFT'):                       # 每題都放一個「常用卡身上銘文的升級版」進去，專門看升級選得對不對
            ok = set(offer.off_names(min(s, 400)).values()); U = sorted({k for D in top.values() for t, _ in D[:4] for c, i in t for k in FINER.get(i, ()) if k in ok and R.IID[k] not in B.C[R.CID[c]]})
            if U: opts[0] = r.choice(U); opts = list(dict.fromkeys(opts))

        def spend(o):
            z = 0.
            for p, w in pts.items():
                b = 0.
                for t, sid in top[p]:
                    u = tuple((c, o[c]) for c, _ in t); b = max([b] + [true([know.enc(x) for x in y], sid, *p) for y in ([u] if sum(map(know.cost, u)) <= R.cap(p[1]) else [u[:k] + u[k + 1:] for k in range(len(u))]) if sum(map(know.cost, y)) <= R.cap(p[1])])
                z += w * know.use(b)
            return z
        now = spend(own); used = {c for D in top.values() for t, _ in D[:8] for c, _ in t}; row = dict(stage=s, best=max((now - spend({**own, c: i}) for i in opts for c in used if own[c] != i and R.IID[i] not in B.C[R.CID[c]]), default=0.), by={})
        keep = rng                                          # 出題和打架的亂數分開：不同配置、不同版本拿到的題目和隊庫才會一模一樣
        for name, c in cfg.items():
            got = []
            for n in range(REPS):
                rng = np.random.default_rng([seed, q, n]); K.T.clear(); K.eff.clear(); [K.T[p].update({k: [*v[:3], set()] for k, v in D.items()}) for p, D in T0.items()]; row['avg'] = picks.avg(K, pts, own); fights[0] = 0; picks.INS_RUN = {**base, **{k: tuple(v) if isinstance(v, list) else v for k, v in c.items()}}
                z = picks.pick_ins(job.Job('ins', '', picks.INS_STEPS), K, own, opts, s)['rows'][0]; got.append([round(now - spend({**own, z['to']: z['ins']}), 4) if z['to'] else 0., fights[0], z['gain'], bool(z.get('old'))])
            row['by'][name] = [round(sum(x[i] for x in got) / REPS, 4) for i in range(3)] + [any(x[3] for x in got)]
        rng = keep
        out.append(row); json.dump(out, open('%s/%d.json' % (OUT, seed), 'w', encoding='utf-8'))
    print('種子 %d：%d 題，%.0f 秒' % (seed, len(out), time.time() - t0))


if __name__ == '__main__':
    if sys.argv[1] == 'sum': summary(sys.argv[2])
    else:
        os.environ['SG_FAKE'] = '1'; os.environ['SG_WORK'] = tempfile.mkdtemp(prefix='sg-instest-')      # 要在載入其他模組之前設好
        import rogsim as R, brain as B, job, know, offer, picks, table, names as N
        FINER = json.loads(os.environ['SG_FINER']) if os.environ.get('SG_FINER') else {k: sorted(v) for k, v in picks.FINER.items()}
        main(int(sys.argv[1]), float(sys.argv[2]), json.loads(sys.argv[3]) if len(sys.argv) > 3 else {'now': {}})
