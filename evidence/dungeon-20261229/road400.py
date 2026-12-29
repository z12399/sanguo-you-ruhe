"""從第 301 關走到第 400 關過得去的機會，不打仗，只用實測勝率算。用法：python road400.py [卡池剩幾張 ...]
win400.json＝39 組敵陣的實測勝率（來自 main 的 evidence/rare7-20261228/dungeon.txt：2026-12-27 那輪的牌，有七階銘文）：no330／no400＝沒有魔孟獲時第 330／400 關，yes400＝有魔孟獲時第 400 關。
假設：每次選卡從卡池剩下的卡等機率抽 5 張；看到魔孟獲就拿；拿到之前勝率在 no330、no400 之間內插，拿到之後用 yes400；39 組敵陣等機率。
三種打或刷新的算法：現在＝往後看 60 關再外推 80 關、比期望還能過幾關；截到 400＝同樣的比法，只算到第 400 關；直接算＝比過第 400 關的機率。"""
import json, os, sys, numpy as np
W = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'win400.json'), encoding='utf-8')); M = 11      # 重置、刷新各 0～10 次
clip = lambda p: np.clip(np.array(p, float), .004, .996); lg = lambda p: np.log(clip(p) / (1 - clip(p))); ex = lambda z: 1 / (1 + np.exp(-z)); drift = lambda p, d: ex(lg(p) + d)
a3, a4, st = (lg([v[k] for v in W.values()]) for k in ('no330', 'no400', 'yes400'))
no = lambda x: clip(ex(a3 + (a4 - a3) * (x - 330) / 70)) if x <= 400 else clip(ex(a4 - .012 * (x - 400)))
yes = lambda x: clip(ex(st))


def step(p, N, one, how=None):
    """一關：N＝過關後的價值。how＝None 就自己挑最好的（回傳刷新表），否則照 how。"""
    v = np.zeros((M, M)); H = np.zeros((M, M, len(p)), bool) if how is None else how; prev = None
    for a in range(M):
        c = []
        for b in range(M):
            w = p * (one + N[a, b]) + ((1 - p) * prev[b] if a else 0)
            if b:
                if how is None: H[a, b] = v[a, b - 1] > w
                w = np.where(H[a, b], v[a, b - 1], w)
            v[a, b] = w.mean(); c.append(w)
        prev = c
    return v, H


def back(Q, passing=False):
    N = np.ones((M, M)) if passing else np.zeros((M, M)); out = []
    for p in reversed(Q): N, H = step(p, N, 0 if passing else 1); out.append(H)
    return out[::-1]


def tables(f):
    P = [f(x) for x in range(301, 401)]; now = []
    for x in range(301, 401): Q = [f(y) for y in range(x, x + 60)]; now.append(back(Q + [drift(Q[-1], -.04 * k) for k in range(1, 81)])[0])
    return P, now, back(P), back(P, True)


def walk(N, Y, i, pool):
    U = [np.ones((M, M))] * 2
    for k in range(99, -1, -1):
        V = [step(T[0][k], U[h], 0, T[i][k])[0] for h, T in enumerate((N, Y))]
        if k % 5 == 0: q = min(1., 5 / max(5, pool - k // 5)); V[0] = q * V[1] + (1 - q) * V[0]
        U = V
    return U[0]


if __name__ == '__main__':
    N, Y = tables(no), tables(yes)
    for pool in map(int, sys.argv[1:] or ('33', '24')):
        R = [walk(N, Y, i, pool) for i in (1, 2, 3)]
        for a, b in ((1, 5), (3, 9), (6, 9), (10, 10)): print('第 301 關前卡池剩 %d 張、剩重置 %d 刷新 %d：現在 %.1f%%　截到 400 %.1f%%　直接算過關率 %.1f%%' % (pool, a, b, *(100 * r[a, b] for r in R)))
