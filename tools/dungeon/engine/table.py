"""算「每張卡早一點拿到，之後大約省幾次重置或刷新」，給開局 20 選 8 和選卡用。整晚跑一次就好，換季（卡池、敵陣改了）再重跑。
做法：照遊戲的規則隨機走很多條路（隨機候選、照價值挑），走到某一關時隨機抽一組敵陣，找最好的隊；再把隊裡的卡一張一張拿掉重找，看要多用幾次。
沒上場的卡算 0。平均起來就是「持有這張卡，每遇到一次敵陣省幾次」。每筆存進 WORK/table.jsonl，可以分很多次跑。
用法：python table.py run <秒數> [每批幾條]；python table.py sum（整理成 table.json，picks.later 會用）"""
import collections, json, math, random, re, subprocess, sys, time
import numpy as np
import rogsim as R, brain as B, draft, offer, job, know, names as N, picks
from know import use

F = R.WORK / 'table.jsonl'
BAND = {15: 450, 25: 700, 45: 900, 75: 900, 110: 800, 140: 700, 175: 700, 215: 600, 260: 500, 310: 250, 360: 150, 410: 120}      # {走到第幾關: 要幾筆}；選卡主要看第 25～260 關的價值，那幾段多抽一點
LATE = draft.LATE


def load():
    try: return [json.loads(x) for x in open(F, encoding='utf-8') if x.endswith('\n')]
    except FileNotFoundError: return []


def value(L):
    """目前估的價值（每次遭遇省幾次），抽樣少的靠 late.json。{段: {卡: 值}}"""
    s, n = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for r in L:
        for c in r['own']: n[r['X']][c] += 1
        for c, v in r['loss'].items(): s[r['X']][c] += v
    out = {}
    for X in BAND:
        a, b, w = collections.Counter(), collections.Counter(), 0
        for Y in BAND:                                        # 鄰近的段一起看，關數越近算越多
            k = math.exp(-abs(math.log(X / Y)) * 3); [a.update({c: k * v}) for c, v in s[Y].items()]; [b.update({c: k * v}) for c, v in n[Y].items()]
        m = sum(a.values()) / max(1, sum(b.values())); out[X] = {c: (a[c] + 4 * m * (.3 + 3 * LATE.get(c, .1))) / (b[c] + 4) for c in set(b) | set(LATE)}
    return out


_P = np.linspace(0, 1, 4001); _U = np.array([use(p) for p in _P])


def net(r, n=350):
    """一筆裡每張卡拿掉後多用的次數，先扣掉「場數不夠多」造成的誤差：差距比誤差小的往 0 收（和 know.shrink 同式）。不扣的話，幾百關加起來雜訊會比真的價值還大。"""
    p = r['p']; v = max(.02, p * (1 - p)) * 1.3 / n; out = {}
    for c, x in r['loss'].items(): d = p - np.interp(-(use(p) + x), -_U, _P) if x > 0 else 0; out[c] = max(0., use(p - d * d * d / (d * d + v)) - use(p)) if d > 0 else 0.
    return out


def worth(L):
    """整理給 picks.later 用的價值：{段: {卡: 每遇到一次敵陣省幾次}}。鄰近的段一起平均，再照抽樣誤差往 0 收（看過很少次、只靠一兩筆撐起來的卡不可信）。"""
    D = collections.defaultdict(lambda: collections.defaultdict(list)); n2 = collections.Counter(r['X'] for r in L if r.get('v') == 2)
    for r in L:
        if r['X'] >= 215 and r.get('v') != 2 and n2[r['X']] >= 60: continue      # 2026-12-27 白天那批銘文裝得很隨便，後段的牌弱很多；有夠多新的就不用舊的
        z = net(r); [D[c][r['X']].append(z.get(c, 0.)) for c in r['own']]
    out = {X: {} for X in BAND}
    for c, G in D.items():
        for X in BAND:
            k = np.concatenate([np.full(len(v), math.exp(-abs(math.log(X / Y)) * 3)) for Y, v in G.items()]); v = np.concatenate(list(G.values())); m = (k * v).sum() / k.sum(); e = ((k * k * (v - m) ** 2).sum() + .05 ** 2) / k.sum() ** 2
            out[X][c] = float(m ** 3 / (m * m + e)) if m > 0 else 0.
    return out


def again(V, runs=300):
    """每個選卡關卡，卡池裡一張還沒拿的卡有多大機會被抽出來：照價值隨機走很多輪，數那時平均還剩幾張沒拿。{第幾關前: 機率}"""
    rng, s = random.Random(7), collections.Counter()
    for _ in range(runs):
        val = {c: v * rng.lognormvariate(0, .7) for c, v in V[75].items()}; pick = lambda L, k: sorted(L, key=lambda c: -val.get(c, 0) - 1e-6 * rng.random())[:k]; own = set(pick([R.NAME[i] for i in rng.sample(R.POOL[0], 20)], 8))
        for x in range(6, 500, 5):
            P = [R.NAME[i] for i in R.POOL[R.poolno(x - 1)] if R.NAME[i] not in own]; k, m = (8, 2) if x <= 100 else (5, 1); s[x] += min(1, k / max(1, len(P))) / runs; own.update(pick(rng.sample(P, min(k, len(P))), m))
    return {x: round(v, 4) for x, v in s.items()}


def fit(c, i):
    """銘文 i 裝在 c 上有多合：後段好隊的配法（picks.LINS）為主，沒有資料的看幾階。"""
    v = picks.LINS.get(c) or {}; return (v.get(i, 0) / max(v.values()) if v else 0.) + (.1 * (R.INS[R.IID[i]] - 3) if i else 0.)


def future(rng, X, val, own=None, s0=1):
    """照規則隨機走到第 X 關開打前。val＝{卡: 價值}（挑的時候加一點雜訊，才不會每條路都一樣）。"""
    pick = lambda L, k: sorted(L, key=lambda c: -(val.get(c, 0) * rng.lognormvariate(0, .7) + 1e-6 * rng.random()))[:k]; own = dict(own) if own else {c: '' for c in pick([R.NAME[i] for i in rng.sample(R.POOL[0], 20)], 8)}
    for s in range(s0 + 1, X + 1):
        if (s - 1) % 5 == 0:
            P = [R.NAME[i] for i in R.POOL[R.poolno(s - 1)] if R.NAME[i] not in own]; k, m = (8, 2) if s <= 100 else (5, 1); own.update({c: '' for c in pick(rng.sample(P, min(k, len(P))), m)})
        else:                                                 # 銘文：裝在價值高、還沒有好銘文的卡上
            O = rng.sample(list(offer.off_names(s).values()), 5); T = sorted(own, key=lambda c: -val.get(c, 0))[:16]; Q = [((fit(c, i) - fit(c, own[c])) * (.02 + val.get(c, 0)) * rng.lognormvariate(0, .5), c, i) for i in O for c in T if R.IID[i] not in B.C[R.CID[c]] and i != own[c]]
            if Q and max(Q)[0] > 0: _, c, i = max(Q); own[c] = i
    return own


def cores(low=45, high=60):
    """看電量決定用哪幾顆核心：夠電用大核心（快，但會掉電），低了改用省電核心（慢三倍，邊算邊充）。讀不到電量就用省電核心。"""
    try: lv = int(re.search(r'^\s*level: (\d+)', subprocess.run([*R.ADB, 'shell', 'dumpsys battery'], capture_output=True, timeout=20).stdout.decode('utf-8', 'replace'), re.M)[1])
    except Exception: lv = 0
    R.CORES = 'big' if lv >= (low if R.CORES == 'big' else high) else 'little'; return lv


def main(limit, n=24):
    K = know.Know(); K.F = R.WORK / 'know-table.json'; t0 = time.time(); L = load(); print('已有', len(L), '筆', flush=True)
    while time.time() - t0 < limit:
        lv = cores(); t1 = time.time(); V = value(L); have = collections.Counter(r['X'] for r in L); rng = random.Random(time.time_ns()); W = []
        for _ in range(n): X = max(BAND, key=lambda X: (1 - have[X] / BAND[X]) * rng.uniform(.6, 1)); have[X] += 1; W.append((X, future(rng, X, V[X]), rng.choice(R.level_ids(X))))
        U = [collections.Counter({c: .05 + V[X].get(c, 0) for c in own}) for X, own, l in W]; best = []
        O = sweep(K, [(own, (l, X), (), u) for (X, own, l), u in zip(W, U)], 14, 80, 150)
        for (X, own, l), o in zip(W, O): c = o.top(1)[0]; best.append((o.stat[c][0] / o.stat[c][1], tuple(o.owned[i] for i in c[0]), c[1], [tuple(o.owned[i] for i in x[0]) for x in o.top(6)], [x[1] for x in o.top(6)]))
        G, key = [], []
        for k, ((X, own, l), (p, t, sid, tt, ss)) in enumerate(zip(W, best)):
            for c, _ in t:
                o2 = {a: i for a, i in own.items() if a != c}; sd = [(tuple(x for x in u if x[0] != c), s) for u, s in zip(tt, ss)]; bench = sorted((a for a in o2 if a not in {x for x, _ in t}), key=lambda a: -U[k][a])[:8]; i = [x for x, _ in t].index(c); sd += [(t[:i] + ((a, o2[a]),) + t[i + 1:], sid) for a in bench]; G.append((o2, (l, X), sd, collections.Counter({a: v for a, v in U[k].items() if a != c}))); key.append((k, c))
        O = sweep(K, G, 3, 40, 40); loss = [{} for _ in W]
        for (k, c), o in zip(key, O): x = o.top(1)[0]; q = o.stat[x][0] / o.stat[x][1]; loss[k][c] = round(max(0, use(min(q, best[k][0])) - use(best[k][0])), 4)
        with open(F, 'a', encoding='utf-8') as f:
            for (X, own, l), (p, t, sid, _, _), z in zip(W, best, loss): r = dict(v=2, X=X, l=l, p=round(p, 3), own=list(own), team=[list(x) for x in t], sid=sid, loss=z); L.append(r); f.write(json.dumps(r, ensure_ascii=False) + '\n')
        print(time.strftime('%H:%M:%S'), '共 %d 筆，這批 %d 條 %.0f 秒，平均勝率 %.0f%%，手機 %d%%（%s）' % (len(L), n, time.time() - t1, 100 * sum(b[0] for b in best) / n, lv, {'big': '大核心', 'little': '省電核心'}.get(R.CORES, R.CORES)), flush=True)


def sweep(K, G, rounds, cand, first):
    """know.Know.sweep 的簡化版：每組有自己的卡片權重，不存進隊庫。"""
    O = []
    for own, p, seeds, u in G:
        L = list(own.items()); pos = {x: i for i, x in enumerate(L)}; o = know.Srch(L, p[1], [p[0]], collections.Counter(u), collections.Counter(), mix=.35, tag='tb'); o.rng.seed(time.time_ns()); O.append(o)
        o.seeds = [x for x in dict.fromkeys((tuple(pos[x] for x in K.fit(t, p[1])), sid, 0) for t, sid in seeds) if o.ok(x[0])]
    done = lambda o: any(o.stat[c][1] >= 200 and o.stat[c][0] / o.stat[c][1] >= .99 for c in o.top(1))
    know.evals([(o, o.seeds + [o.rand() for _ in range(first)]) for o in O], 8, 0, 'tb'); know.evals([(o, o.top(5)) for o in O], 40, 1, 'tb')
    for r in range(rounds):
        A = [o for o in O if not done(o)]
        if not A: break
        X = []
        for o in A: b = o.base(5); X.append((o, set().union(*[o.neighbors(c, max(5, int(cand / (q + 1.6)))) for q, c in enumerate(b)])))
        know.evals([(o, list(v)) for o, v in X], 8, 0, 'tb'); know.evals([(o, o.top(5)) for o in A], 40, 1, 'tb')
        if r % 3 == 2: know.evals([(o, o.top(2)) for o in A], 160, 2, 'tb')
    know.evals([(o, o.top(3)) for o in O], 300, 3, 'tb'); return O


def summary():
    L = load(); V = value(L); n = collections.Counter(r['X'] for r in L); print('筆數', dict(sorted(n.items()))); X = [x for x in sorted(BAND) if n[x]]
    W = worth(L); out = {str(x): {c: round(v, 5) for c, v in W[x].items()} for x in X}; out['again'] = again(V); job.store(R.WORK / 'table.json', out, True); V = W; picks.TAB, picks.AGAIN = picks.table(out); picks.later.cache_clear()
    for x in X: print('第 %d 關（平均勝率 %.0f%%）：' % (x, 100 * sum(r['p'] for r in L if r['X'] == x) / n[x]), '、'.join('%s %.3f' % (N.c(c), v) for c, v in sorted(V[x].items(), key=lambda z: -z[1])[:16]))
    for s, H in ((1, 10), (6, 40), (51, 45), (101, 60), (201, 60)): print('第 %d 關前拿，第 %d 關以後再省：' % (s, s + H), '、'.join('%s %.2f' % (N.c(c), picks.later(c, s, H)) for c in sorted((R.NAME[i] for i in R.POOL[R.poolno(s - 1)]), key=lambda c: -picks.later(c, s, H))[:20]))


if __name__ == '__main__': summary() if sys.argv[1] == 'sum' else main(float(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 24)
