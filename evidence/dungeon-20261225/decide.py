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


def nowfar():
    """第 draft.FAR 關（現在 150）各敵陣、只用現有持牌的最佳勝率（draft.py 的隊庫＋背景隊庫重打）；同一批牌 40 分鐘內用快取。"""
    import draft, time
    own = sorted(tuple(x) for x in B.load()['owned']); f = R.WORK / 'nowfar.json'; key = json.dumps(own, ensure_ascii=False)
    try: c = json.load(open(f, encoding='utf-8'))
    except Exception: c = {}
    if c.get('key') != key or time.time() - c.get('t', 0) > 2400:
        c = dict(key=key, t=time.time(), p={str(l): p for l, p in draft.bases([tuple(x) for x in B.load()['owned']], 'dc').items()}); json.dump(c, open(f, 'w', encoding='utf-8'), ensure_ascii=False)
    return {int(l): p for l, p in c['p'].items()}


def dist(stage, drift=0.01):
    """第 stage 關遇到各敵陣的 (機率, 勝率)。以第 draft.FAR 關的實測為準，往後（往前）按 drift.py 實測的變難速度調整：
    同一隊每往後一關 logit 掉 0.035（200 系列）／0.012（300 系列）；扣掉新卡新銘文的補強，淨下降取 drift×1.5／drift×1。
    第 121 關前的 100 系列用陣容庫；第 200 關後才出現的 311 以上沒有資料，用 300 系列平均。"""
    from draft import FAR
    have = dict(B.load()['owned']); ids = R.level_ids(stage); P = {}; N = nowfar(); m3 = [p for l, p in N.items() if l >= 300]
    for l in ids:
        k = 1.5 if l < 300 else 1
        if l in N: T, p = FAR, N[l]
        elif l < 300: r = [x for x in libd.rows(l) if all(n in have for n in x[0])]; T, p = max((x[3] for x in r), default=stage), max((x[2] for x in r), default=.98)
        else: T, p = FAR, sum(m3) / len(m3)
        p = min(.995, max(.002, p)); P[l] = 1 / (1 + math.exp(-(math.log(p / (1 - p)) - drift * k * (stage - T if l >= 200 else max(0, stage - T)))))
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
