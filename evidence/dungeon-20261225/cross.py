"""互相試隊：把別的敵陣的好隊（只用現有持牌）配上幾種兵法，拿來打這組敵陣，找出局部搜尋跳不過去的打法。
2026-12-26：呂綺玲隊（308）一直卡在「復生」74%，換成「禁言」的隊就到 97%，所以加這一步。
用法：python cross.py [敵陣 敵陣 …]（在各敵陣的規劃關數試，好隊存進規劃隊庫）"""
import collections, sys, time
import rogsim as R, brain as B, draft
SIDS = (8, 13, 15, 16, 12, 5, 11, 1, 14, 10, 3, 6)


def decks(own, per=10):
    """隊庫裡現在湊得齊的好隊：{隊: 各兵法出現次數}。"""
    D = {}
    for l in draft.weights(150):
        for t, s, p, T in draft.own_rows(own, l, per): D.setdefault(tuple(t), collections.Counter())[s] += 1
    return D


def cross(own, T, l, tag='cr', keep=12, nsid=6, D=None):
    """回傳 [(勝率, 隊, 兵法)]，由好到壞。約 2～3 萬場。"""
    D = D or decks(own); h = dict(own); enc = {n: R.deck([(n, i)])[0] for n, i in own}; cost = {n: R.cost([enc[n]]) for n in enc}; cap = R.cap(T); X = {}

    def fit(t):
        t = list(t)
        while sum(cost[n] for n in t) > cap: t.pop()
        return tuple(t)
    for t, c in D.items():
        for s in [x for x, _ in c.most_common(2)] + list(SIDS[:nsid]): X[(fit(t), s)] = 1
    X = list(X); f = lambda z: z['win'] / z['n'] + .02 * (z['left_down'] - z['left_up'])

    def ev(X, n, sd): return dict(zip(X, R.run([(tuple(enc[n] for n in t), s, 0, T, l) for t, s in X], n, seed0=sd, tag=tag)))
    z = ev(X, 6, 61); X = sorted(X, key=lambda x: -f(z[x]))[:60]; z = ev(X, 40, 62); X = sorted(X, key=lambda x: -f(z[x]))[:keep * 2]; z = ev(X, 200, 63); X.sort(key=lambda x: -z[x]['win'])
    return [(z[x]['win'] / z[x]['n'], x[0], x[1]) for x in X[:keep]]


if __name__ == '__main__':
    own = [tuple(x) for x in B.load()['owned']]; h = dict(own); D = decks(own); bs = draft.bases(own, 'crb'); wt = draft.weights(156); ids = [int(x) for x in sys.argv[1:]] or sorted((l for l in wt if bs[l] < .95), key=lambda l: -wt[l] * draft.use(bs[l])); print(len(D), '隊', len(ids), '組敵陣')
    for l in ids:
        t0 = time.time(); r = cross(own, draft.TL(l), l, D=D); draft.save({l: [[[[n, h[n]] for n in t], s, round(p, 3)] for p, t, s in r[:6]]}, {l: draft.TL(l)})
        print('%s%d 第%d關 現有 %.0f%% → 互試 %.0f%% 兵法%d（%.0f 秒）%s' % (R.ROG[l].get('name'), l, draft.TL(l), 100 * bs[l], 100 * r[0][0], r[0][2], time.time() - t0, '、'.join(r[0][1])), flush=True)
