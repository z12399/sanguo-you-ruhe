"""眼前這組敵陣要打還是刷新：依陣容庫的各敵陣勝率算期望再過幾關。
用法：python decide.py <關數> <這組的勝率> <剩重置> <剩刷新>"""
import functools, json, math, sys
import rogsim as R, libd, brain as B
sys.setrecursionlimit(100000)


def nowfar():
    """只用現有持牌，各敵陣在幾個關數的最佳勝率 {敵陣: {關數: 勝率}}（draft.py 的隊庫＋背景隊庫重打）；同一批牌一小時內用快取。"""
    import draft, time
    own = [tuple(x) for x in B.load()['owned']]; f = R.WORK / 'nowfar.json'; key = json.dumps(sorted(own), ensure_ascii=False)
    try: c = json.load(open(f, encoding='utf-8'))
    except Exception: c = {}
    if c.get('key') != key or time.time() - c.get('t', 0) > 3600:
        P = {}
        for T in (186, 200, 201, 225, 250, 275, 300, 301, 320, 340):
            for l, p in draft.bases(own, 'dc', {l: T for l in R.level_ids(T)}, 6, 200).items(): P.setdefault(str(l), {})[str(T)] = p
        c = dict(key=key, t=time.time(), st=libd.stage_now(B.load()), p=P); json.dump(c, open(f, 'w', encoding='utf-8'), ensure_ascii=False)
    return {int(l): {int(T): p for T, p in v.items()} for l, v in c['p'].items()}, c['st']


def dist(stage, gain=0.01):
    """第 stage 關遇到各敵陣的 (機率, 勝率)。勝率取實測的幾個關數在 logit 上內插；範圍外用最後兩點的斜率外推（每關 -0.01～-0.12）。
    gain＝之後拿到的新卡、新銘文每關讓 logit 進步多少。第 121 關前的 100 系列用陣容庫；第 300 關後的新敵陣用 300 系列平均。"""
    have = dict(B.load()['owned']); ids = R.level_ids(stage); P = {}; N, st = nowfar(); lg = lambda p: (lambda q: math.log(q / (1 - q)))(min(.995, max(.004, p)))

    def at(v, s):
        T = sorted(v); y = [lg(v[t]) for t in T]
        if len(T) == 1: return y[0] - .05 * (s - T[0])
        i = 0 if s <= T[0] else len(T) - 2 if s >= T[-1] else max(k for k in range(len(T) - 1) if T[k] <= s); k = (y[i + 1] - y[i]) / (T[i + 1] - T[i])
        if s < T[0]: return y[0] + min(.12, max(0, -k)) * (T[0] - s)
        if s > T[-1]: return y[-1] + min(-.01, max(-.12, k)) * (s - T[-1])
        return y[i] + k * (s - T[i])
    known = [l for l in N if l >= 300]; vs = R.virtual(stage)                                          # 敵方等級變陡時換成等價的公式關數
    for l in ids:
        if l in N: z = at(N[l], vs)
        elif l < 300: r = [x for x in libd.rows(l) if all(n in have for n in x[0])]; z = lg(max((x[2] for x in r), default=.98))
        else: z = sum(at(N[q], vs) for q in known) / len(known)
        P[l] = 1 / (1 + math.exp(-(z + gain * max(0, stage - st))))
    return tuple((1 / len(ids), round(P[l], 2)) for l in ids)


def build(start, drift=0.0, end=480, RM=10, FM=10):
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
        print('新卡新銘文每關進步 %.2f：打 %.1f 關、刷新 %.1f 關 → %s（門檻 %.0f%%）；估計最終到第 %.0f 關' % (dr, a, b, '打' if a >= b else '刷新', 100 * th, s - 1 + max(a, b)))
