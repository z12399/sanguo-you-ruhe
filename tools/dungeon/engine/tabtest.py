"""比較兩種「後段價值」挑出來的牌哪個好：新＝table.json（整晚算的）、舊＝第 120 關後的常用程度粗估。
同一輪給兩邊同樣的候選（同一個洗牌順序），眼前這段的價值也一樣，只有「更後面值多少」不同；走到第 45、110、175、260 關時各對同一組敵陣找最好的隊，比要用掉幾次重置或刷新。
用法：python tabtest.py <秒數> [每批幾輪]；結果累加在 WORK/tabtest.jsonl。換了 table.json 要先把舊的 tabtest.jsonl 改名。"""
import collections, json, math, random, sys, time
import rogsim as R, brain as B, know, names as N, offer, picks, table
from know import use

F = R.WORK / 'tabtest.jsonl'; AT = (45, 110, 175, 260); XS = sorted(picks.TAB)


def v(c, x):
    """表上第 x 關附近每遇到一次省幾次（兩個代表關數之間內插）。"""
    i = next((i for i, y in enumerate(XS) if y >= x), len(XS) - 1)
    if i == 0 or XS[i] <= x: return picks.TAB[XS[i]].get(c, 0)
    a, b = XS[i - 1], XS[i]; q = (x - a) / (b - a); return (1 - q) * picks.TAB[a].get(c, 0) + q * picks.TAB[b].get(c, 0)


_n = {}
def near(c, s, H):
    if (c, s) not in _n: _n[(c, s)] = sum(v(c, x) for x in range(s, s + H))
    return _n[(c, s)]


def old(c, s, H): return (1.8 if s == 1 else picks.kappa(s)) * picks.late(c)


def walk(seed, far):
    """照規則走一輪，far(c, s, H)＝第 s＋H 關以後的價值。回傳 {第幾關: 持牌}。"""
    rng = random.Random(seed); mix = lambda P: rng.sample(P, len(P)); own = {}; out = {}
    for s in [1] + list(range(2, max(AT) + 1)):
        if s == 1 or (s - 1) % 5 == 0:
            H = 10 if s == 1 else picks.horizon(s, True); P = [R.NAME[i] for i in mix(R.POOL[R.poolno(s - 1)] if s > 1 else R.POOL[0])]; k, m = (20, 8) if s == 1 else (8, 2) if s <= 100 else (5, 1)
            O = [c for c in P if c not in own][:k]; own.update({c: '' for c in sorted(O, key=lambda c: -(near(c, s, H) + far(c, s, H)))[:m]})
        else:
            O = mix(sorted(offer.off_names(s).values()))[:5]; Q = [((table.fit(c, i) - table.fit(c, own[c])) * (.02 + v(c, s + 20)), c, i) for i in O for c in own if R.IID[i] not in B.C[R.CID[c]] and i != own[c]]
            if Q and max(Q)[0] > 0: _, c, i = max(Q); own[c] = i
        if s in AT: out[s] = dict(own)
    return out


def show():
    L = [json.loads(x) for x in open(F, encoding='utf-8')]; tot = []
    for X in AT:
        S = [r for r in L if r['X'] == X]
        if not S: continue
        d = [use(r['old']) - use(r['new']) for r in S]; m = sum(d) / len(d); e = (sum((x - m) ** 2 for x in d) / max(1, len(d) - 1) / len(d)) ** .5; tot.append((m, e))
        print('第 %d 關（%d 輪）：平均勝率 舊 %.1f%% 新 %.1f%%；每遇到一次，新的少用 %.3f±%.3f 次；兩邊牌不同 %.1f 張' % (X, len(S), 100 * sum(r['old'] for r in S) / len(S), 100 * sum(r['new'] for r in S) / len(S), m, e, sum(r['dif'] for r in S) / len(S)))
    print('四段平均：新的每關少用 %.4f±%.4f 次' % (sum(m for m, _ in tot) / len(tot), sum(e * e for _, e in tot) ** .5 / len(tot)))


def main(limit, n=6):
    K = know.Know(); K.F = R.WORK / 'know-table.json'; t0 = time.time()
    while time.time() - t0 < limit:
        table.cores(); t1 = time.time(); W = []
        for _ in range(n):
            sd = random.SystemRandom().randrange(10 ** 9); A, Z = walk(sd, picks.later), walk(sd, old)
            for X in AT:
                l = random.Random(sd + X).choice(R.level_ids(X)); W += [(sd, X, l, k, o) for k, o in (('new', A[X]), ('old', Z[X]))]
        O = table.sweep(K, [(o, (l, X), (), collections.Counter({c: .05 + v(c, X) for c in o})) for _, X, l, _, o in W], 14, 80, 150); r = {}
        for (sd, X, l, k, o), z in zip(W, O): c = z.top(1)[0]; r.setdefault((sd, X, l), {})[k] = (z.stat[c][0] / z.stat[c][1], set(o))
        with open(F, 'a', encoding='utf-8') as f:
            for (sd, X, l), q in r.items(): f.write(json.dumps(dict(seed=sd, X=X, l=l, new=round(q['new'][0], 4), old=round(q['old'][0], 4), dif=len(q['new'][1] - q['old'][1]))) + '\n')
        print(time.strftime('%H:%M:%S'), '這批 %d 輪 %.0f 秒' % (n, time.time() - t1), flush=True)
    show()


if __name__ == '__main__': show() if sys.argv[1] == 'show' else main(float(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 6)
