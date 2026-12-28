"""開局 20 選 8：沒有銘文、還不知道第 1 關是誰，所以對前 10 關會出現的 10 組敵陣全部打過，選「整體最少用掉重置」的 8 張。
1. 20 張全拿時，對每組敵陣各找一批隊（幾千種組合的勝率都留下來）。
2. 用這些結果估每一種 8 張（125,970 種）對 10 組敵陣各有多少勝率（單張＋兩張搭配的影響），再加上這些卡之後的價值（picks.later：有 table.json 就用整晚算的，沒有就用第 120 關後的常用程度），以及擠卡池的價值（picks.squeeze：後段卡池也有的卡先拿走，要等的卡會早一點出現）。
3. 前幾名真的只用那 8 張去排隊、打，留下最好的。"""
import collections, itertools, json, math, time
import numpy as np
import rogsim as R, job, know, names as N, picks
from know import use

STEPS = [('20 張全拿，對前 10 關的 10 組敵陣各找一批隊', 20), ('估 125,970 種選法', 4), ('前 30 種各自只用那 8 張去打', 25), ('前 8 種加深', 30), ('複驗', 6)]


def after(c): return picks.later(c, 1, 10)                   # 第 11 關以後大約再省幾次


def model(o, m=20):
    """一次搜尋裡每個試過的隊 → 勝率的迴歸（單張＋兩兩），回傳 2^20 種組合的估計值。"""
    X, y, w = [], [], []
    for c, v in o.stat.items():
        if len(c) != 3 or not isinstance(c[0], tuple): continue
        g = o.mar.get(c, (0, 1)); x = np.zeros(m); x[list(c[0])] = 1; X.append(x); y.append(v[0] / v[1] + .05 * math.tanh(g[0] / max(1, g[1]) / 3)); w.append(min(v[1], 200) ** .5)
    X, y, w = np.array(X), np.array(y), np.array(w); I, J = np.triu_indices(m, 1); keep = y >= np.quantile(y, .35)      # 排得很差的不拿來估（順序亂排會拉低整組卡的分數）
    X, y, w = X[keep], y[keep], w[keep]; F = np.hstack([np.ones((len(X), 1)), X, X[:, I] * X[:, J]]); A = F * w[:, None]; reg = np.diag(np.r_[1e-6, np.full(m, 3.), np.full(len(I), 12.)]); b = np.linalg.solve(A.T @ A + reg, A.T @ (y * w)); return b, I, J


def predict(b, I, J, M):
    """M＝組合的 0/1 矩陣。"""
    Q = np.zeros((M.shape[1],) * 2); Q[I, J] = b[1 + M.shape[1]:]; return b[0] + M @ b[1:1 + M.shape[1]] + np.einsum('ij,ij->i', M @ Q, M)


def solve(j, K, cards):
    L = list(cards); m = len(L); own = {c: '' for c in L}; pts = know.points(1, 10); P = sorted(pts); cost = np.array([know.cost((c, '')) for c in L]); cap = R.cap(1); C = collections.Counter({c: .3 + picks.late(c) for c in L}); FL = collections.Counter({c: 1 for c in L})
    j.step(0)
    with j.last(): O = K.sweep([(own, p, ()) for p in P], rounds=5, cand=90, first=300, tag='op', C=C, S=collections.Counter(), mix=.75, stop=2)
    obj = dict(zip(P, O)); sid = collections.Counter(c[1] for o in O for c in o.top(8))
    j.best = '20 張全拿時，10 組敵陣的勝率 ' + '、'.join('%s %.0f%%' % (N.foe(p[0]), 100 * K.best(p, own)[0]) for p in P)
    j.step(1); bits = np.array([sum(1 << i for i in q) for k in (6, 7, 8) for q in itertools.combinations(range(m), k)]); M = ((bits[:, None] >> np.arange(m)) & 1).astype(float); ok = M @ cost <= cap; full = np.flatnonzero(M.sum(1) == 8)
    early = np.zeros(len(full)); V = np.full(1 << m, -1.)
    for p in P:
        v = np.clip(predict(*model(obj[p], m), M), .02, .995); V[:] = -1; V[bits] = np.where(ok, v, -1)
        for _ in range(2):                                   # 8 張不一定全上：可以只排其中 6、7 張
            W = V.copy()
            for i in range(m): h = bits[(bits >> i) & 1 == 1]; W[h] = np.maximum(W[h], V[h ^ (1 << i)])
            V = W
        q = np.clip(V[bits[full]], .02, .995); early += pts[p] * (np.minimum((1 - q) / q, 1.2) + .02 * (1 - q))
    far = M[full] @ np.array([after(c) for c in L]); sure = np.clip((1 - early / sum(pts.values()) - picks.SAFE[0]) / (picks.SAFE[1] - picks.SAFE[0]), 0, 1); tot = far - early + picks.thin(1) * sure * (M[full] @ np.array([c in picks.FOREVER for c in L], float)); S = []      # 估的階段用「1－平均用掉幾次」當勝率
    for i in np.argsort(-tot):                               # 前幾名之後至少差兩張，免得名額都是同一套換一張
        s = frozenset(L[k] for k in np.flatnonzero(M[full[i]]))
        if len(S) < 8 or all(len(s - t) >= (1 if len(S) < 18 else 2) for t in S): S.append(s)
        if len(S) == 30: break
    near = lambda s, p: [(tuple(x for x in r[1] if x[0] in s), r[2]) for r in K.top(p, own, 8) if sum(x[0] in s for x in r[1]) >= 5]

    def pool(s, b): return picks.squeeze(s, 1, sum(w * b[p][0] for p, w in pts.items()) / sum(pts.values()))
    def total(s): b = K.base(pts, {c: '' for c in s}); return sum(map(after, s)) - K.spend(pts, b) + pool(s, b), b

    def show(): x = max(S, key=lambda s: total(s)[0]); j.best = '目前最好的 8 張：' + '、'.join(N.c(c) for c in L if c in x)
    try:
        for i, (n, k) in enumerate(((30, 0), (8, 3))):
            j.step(2 + i); G = [({c: '' for c in s}, p, near(s, p)) for s in S[:n] for p in P if K.best(p, {c: '' for c in s})[0] < .985]
            for q in range(0, len(G), 80): K.sweep(G[q:q + 80], rounds=k, cand=30, first=30, tag='oq', C=FL, S=sid, watch=show); show()
            S = sorted(S[:n], key=lambda s: -total(s)[0]) + S[n:]
    except job.Halt: S = sorted(S, key=lambda s: -total(s)[0])
    with j.last():
        j.step(4); K.rate(list(dict.fromkeys((p, r[1], r[2]) for s in S[:5] for p in P for r in K.top(p, {c: '' for c in s}, 2))), 200, None, 'op')
    S = sorted(S[:5], key=lambda s: -total(s)[0]); rows = []
    for s in S[:4]:
        v, b = total(s); rows.append(dict(cards=[c for c in L if c in s], score=round(v, 2), early=round(K.spend(pts, b), 2), later=round(sum(map(after, s)), 2), pool=round(pool(s, b), 2), foes=sorted(([p[0], round(b[p][0], 3)] for p in P), key=lambda x: x[1])))
    a = rows[0]; both = set(a['cards']).intersection(*[r['cards'] for r in rows]); solo = sorted(((round(after(c), 2), c) for c in L), reverse=True)
    a['why'] = '前 10 關的 10 組敵陣，最難的是%s（%.0f%%），平均 %.1f%%' % (N.foe(a['foes'][0][0]), 100 * a['foes'][0][1], 100 * sum(x[1] for x in a['foes']) / len(a['foes'])) + ('；前四名都有的卡：' + '、'.join(N.c(c) for c in L if c in both) if both else '') + '；之後最有用的是' + '、'.join([N.c(c) for _, c in solo if c in a['cards']][:4]) + ('；這 8 張有 %d 張後面卡池也有，先拿走可以擠卡池' % sum(c in picks.FOREVER for c in a['cards']) if a['pool'] > 0 else '')
    return dict(rows=rows, solo=[dict(card=c, later=v) for v, c in solo], all20=[[p[0], round(K.best(p, own)[0], 3)] for p in P])


if __name__ == '__main__':                                   # 這一輪（2026-12-25）的開局 20 張
    import replay
    O = ['华佗', '甘宁', '皇甫嵩', '孟优', '花曼', '孙策', '董卓', '张宝', '朵思大王', '乐进', '貂蝉', '卢植', '太史享', '凌统', '文鸳', '于禁', '张春华', '孙匡', '孙静', '朱俊']; H = ['甘宁', '孟优', '朵思大王', '于禁', '张宝', '卢植', '皇甫嵩', '孙匡']
    K = know.Know(); K.F = R.WORK / 'know-open.json'; K.reset(); r = replay.go('open8', '', STEPS, lambda j: solve(j, K, O)); K.save(True)
    for x in r['rows']: print('  ', '、'.join(map(N.c, x['cards'])), '總分', x['score'], '前 10 關用掉', x['early'], '之後', x['later'], ' '.join('%s%.0f' % (N.foe(l), 100 * p) for l, p in x['foes']))
    print('  ', r['rows'][0]['why']); print('   20 張全拿：', ' '.join('%s%.0f' % (N.foe(l), 100 * p) for l, p in r['all20'])); pts = know.points(1, 10); own = {c: '' for c in H}
    for p in pts: K.grow(own, p, 2.5)
    b = K.base(pts, own); print('   這週人工選的：前 10 關用掉 %.2f、之後 %.2f；' % (K.spend(pts, b), sum(map(after, H))), ' '.join('%s%.0f' % (N.foe(p[0]), 100 * b[p][0]) for p in sorted(b, key=lambda p: b[p][0])))
