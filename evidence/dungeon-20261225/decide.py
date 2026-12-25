"""眼前這組敵陣要打還是刷新：依陣容庫的各敵陣勝率算期望再過幾關。
用法：python decide.py <關數> <這組的勝率> <剩重置> <剩刷新>"""
import functools, json, math, sys
import rogsim as R, libd, brain as B
sys.setrecursionlimit(100000)


def future():
    """第 120 關以後敵陣的估計勝率：clate.py（照實際選卡方式一路拿到第 120 關的持牌）抽樣平均；同名敵陣互相借一點，樣本少就往 40% 收。"""
    import collections, glob
    by = collections.defaultdict(list)
    for g in glob.glob(str(R.WORK / '*clate*.jsonl')):
        for s in map(json.loads, open(g, encoding='utf-8')): by[s['l']].append((s['p'], 1. if 'old' not in g else .5))
    m = lambda v: sum(p * w for p, w in v); n = lambda v: sum(w for _, w in v); same = collections.defaultdict(list)
    for l, v in by.items(): same[R.ROG[l].get('name')] += v
    return {l: (m(v) + 1.5 * (m(same[R.ROG[l].get('name')]) + .4) / (n(same[R.ROG[l].get('name')]) + 1)) / (n(v) + 1.5) for l, v in by.items()}


def dist(stage, drift=0.01):
    """第 stage 關遇到各敵陣的 (機率, 勝率)。drift.py 實測同一隊每往後一關 logit 掉 0.035（200 系列）／0.012（300 系列）；
    扣掉新卡新銘文的補強，淨下降取 drift×1.5／drift×1。沒有陣容庫資料的用 future()，再沒有就 40%。"""
    have = dict(B.load()['owned']); ids = R.level_ids(stage); P = {}; F = future()
    for l in ids:
        r = [x for x in libd.rows(l) if all(n in have for n in x[0])]
        if r and l < 300 or r and max(x[3] for x in r) >= 110: T = max(x[3] for x in r); p, k = max(x[2] for x in r if x[3] == T), 1.5 if l < 300 else 1
        else: T, p, k = 124, F.get(l, .4), 1
        p = min(.995, max(.005, p)); P[l] = 1 / (1 + math.exp(-(math.log(p / (1 - p)) - drift * k * max(0, stage - T))))
    return tuple((1 / len(ids), round(P[l], 2)) for l in ids)


def build(start, drift=0.0, end=320, RM=10, FM=10):
    """由後往前算。V[s][Re][F]＝剛到第 s 關（還沒看到敵陣）期望再過幾關。"""
    V = {end + 1: [[0.0] * (FM + 1) for _ in range(RM + 1)]}; D = {}
    for s in range(end, start - 1, -1):
        k = s // 5
        if k not in D: D[k] = dist(k * 5 + 2, drift)
        d = D[k]; N = V[s + 1]; v = [[0.0] * (FM + 1) for _ in range(RM + 1)]; prev = {}
        for Re in range(RM + 1):
            for F in range(FM + 1):
                t = 0.0
                for q, p in d:
                    w = fight_value(p, N[Re][F], prev.get((Re - 1, F, p), 0.0) if Re else 0.0)
                    if F: w = max(w, v[Re][F - 1])
                    prev[(Re, F, p)] = w; t += q * w
                v[Re][F] = t
        V[s] = v
    return V


def fight_value(p, nxt, again): return p * (1 + nxt) + (1 - p) * again


def advise(s, p, Re, F, drift=0.0):
    """回傳 (打的期望, 刷新的期望, 門檻勝率)。"""
    V = build(s, drift)
    def f(p):
        w = 0.0
        for r in range(Re + 1):
            w2 = fight_value(p, V[s + 1][r][F], w if r else 0.0); w = max(w2, V[s][r][F - 1]) if F and r < Re else w2
        return w
    b = V[s][Re][F - 1] if F else -1
    return f(p), b, next((t / 100 for t in range(1, 101) if f(t / 100) >= b), 1.0)


if __name__ == '__main__':
    s, p, Re, F = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    for dr in (0.0, 0.02):
        a, b, th = advise(s, p, Re, F, dr)
        print('每關變難 %.2f：打 %.1f 關、刷新 %.1f 關 → %s（門檻 %.0f%%）；估計最終到第 %.0f 關' % (dr, a, b, '打' if a >= b else '刷新', 100 * th, s - 1 + max(a, b)))
