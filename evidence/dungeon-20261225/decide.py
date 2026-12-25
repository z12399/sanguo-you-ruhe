"""眼前這組敵陣要打還是刷新：依陣容庫的各敵陣勝率算期望再過幾關。
用法：python decide.py <關數> <這組的勝率> <剩重置> <剩刷新>"""
import functools, json, math, sys
import rogsim as R, libd, brain as B
sys.setrecursionlimit(100000)


def future():
    """第 120 關以後敵陣的估計勝率：condlate.py 抽樣（目前持牌＋隨機補牌）的平均，樣本少就往 35% 收。"""
    import glob
    S = [json.loads(x) for g in glob.glob(str(R.WORK / 'clt-*.jsonl')) for x in open(g, encoding='utf-8')]
    out = {}
    for l in {s['l'] for s in S if s['l'] >= 300}:
        v = [s['p'] for s in S if s['l'] == l and s['T'] == 122]; out[l] = (sum(v) + .35 * 2) / (len(v) + 2)
    return out


def dist(stage, drift=0.0):
    """第 stage 關遇到各敵陣的 (機率, 勝率)。drift＝每關 logit 下降量（卡變強會抵銷）。沒有陣容庫資料的用 future()，再沒有就 35%。"""
    have = dict(B.load()['owned']); ids = R.level_ids(stage); P = {}; F = future()
    for l in ids:
        r = [x for x in libd.rows(l) if all(n in have for n in x[0])]
        if r and l < 300 or r and max(x[3] for x in r) >= 110:
            T = max(x[3] for x in r); p = min(.995, max(.005, max(x[2] for x in r if x[3] == T))); z = math.log(p / (1 - p)) - drift * max(0, stage - T); P[l] = 1 / (1 + math.exp(-z))
    return tuple((1 / len(ids), round(P.get(l, F.get(l, .35)), 2)) for l in ids)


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
