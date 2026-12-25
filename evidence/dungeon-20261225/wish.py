"""願望清單：還沒拿到的卡各自能讓哪些後段難隊變好打。
每組敵陣：把每張還沒拿到的卡放進現有最強 4 隊的每個位置（替換或加入），逐級淘汰，剩下的再局部搜尋（隊裡一定要有這張卡），
同時用一樣的時間搜「不拿新卡」當對照。好隊存進規劃隊庫，之後 5 選 1 的評估（draft.value）會自動用到。
用法：python wish.py <秒數上限> [敵陣 敵陣 …]（不給敵陣就從最耗次數的開始）"""
import collections, json, sys, time
from concurrent.futures import ThreadPoolExecutor
import rogsim as R, libd, brain as B, draft
from pickone import Must
from deepown import idle


def one(l, own, P, secs=8., top=9):
    """回傳 (不拿新卡的勝率, [(勝率, 卡)…])，並存隊庫。"""
    T, cap = draft.TL(l), R.cap(draft.TL(l)); have = dict(own); enc = {n: R.deck([(n, i)])[0] for n, i in own + [(c, '') for c in P]}; cost = {n: R.cost([enc[n]]) for n in enc}

    def run(items, k, sd):
        u = list(dict.fromkeys(items)); return dict(zip(u, R.run([(tuple(enc[n] for n in t), s, 0, T, l) for t, s in u], k, seed0=sd, tag='ws')))
    sc = lambda z: z['win'] / z['n'] + .02 * (z['left_down'] - z['left_up']) + .1 * (z['wall_down'] / R.my_wall(T) - z['wall_up'] / R.enemy_wall(T)); J = []
    for r in draft.own_rows(own, l, 12) + [r for r in libd.rows(l) if all(n in have for n in r[0])][:5]:
        t = list(r[0])
        while sum(cost[n] for n in t) > cap: t.pop()
        J.append((tuple(t), r[1]))
    z = run(J, 60, 11); z = run(sorted(z, key=lambda x: -sc(z[x]))[:6], 300, 12); L = sorted(z, key=lambda x: -sc(z[x]))[:4]

    def slots(t, c):
        c0 = sum(cost[x] for x in t); a = [t[:i] + (c,) + t[i + 1:] for i in range(len(t)) if c0 - cost[t[i]] + cost[c] <= cap]
        return a + ([t[:i] + (c,) + t[i:] for i in range(len(t) + 1)] if len(t) < 8 and c0 + cost[c] <= cap else [])
    C = {c: [(v, s) for t, s in L for v in slots(t, c)] for c in P}
    for m, q, sd in ((3, 12, 21), (2, 60, 31)):
        idle(); w = run([x for v in C.values() for x in v], q, sd); C = {c: sorted(v, key=lambda x: -sc(w[x]))[:m] for c, v in C.items() if v}
    best = sorted(C, key=lambda c: -sc(w[C[c][0]]))[:top * 2]; idle(); w = run([x for c in best for x in C[c]], 300, 41); best.sort(key=lambda c: -max(sc(w[x]) for x in C[c])); rows, G = [], []

    def go(j):
        i, c = j; o = Must(own + ([(c, '')] if c else []), T, [l], tag='ws%d' % (i % 3)); o.must = len(own) if c else None; ix = {n: q for q, (n, _) in enumerate(o.owned)}
        sd = [(tuple(ix[n] for n in t), s, 0) for t, s in (C[c] if c else L)]; r = o.search(seeds=[x for x in sd if o.ok(x[0])], wide=60, secs=secs * (1 if c else 2), final=400)
        return c, r[0][0], [[[list(o.owned[q]) for q in x[0]], x[1], round(p, 3)] for p, x in r[:2]]
    W = list(enumerate([None] + best[:top - 1]))
    for i in range(0, len(W), 3):
        idle()
        with ThreadPoolExecutor(3) as ex:
            for c, p, r in ex.map(go, W[i:i + 3]): rows += r; G.append((p, c))
    draft.save({l: rows}, {l: T}); b = max([p for p, c in G if not c] + [z[x]['win'] / z[x]['n'] for x in L]); return b, sorted(((p, c) for p, c in G if c), key=lambda x: -x[0])


def main(limit, ids=()):
    t0 = time.time(); F = R.WORK / 'wish.json'; res = {}
    while time.time() - t0 < limit:
        idle(); d = B.load(); own = [tuple(x) for x in d['owned']]; P = draft.pool({n for n, _ in own}); wt = draft.weights(libd.stage_now(d)); bs = draft.bases(own, 'dob'); todo = [l for l in (ids or sorted(wt, key=lambda l: -wt[l] * draft.use(bs[l]))) if l not in res and (ids or wt[l] * draft.use(bs[l]) > .04)]
        if not todo: break
        l = todo[0]; b, G = one(l, own, P); res[l] = [b, G]; json.dump(res, open(F, 'w', encoding='utf-8'), ensure_ascii=False)
        print(time.strftime('%H:%M:%S'), '%s%d 第%d關 不拿新卡 %.0f%%｜' % (R.ROG[l].get('name'), l, draft.TL(l), 100 * b), ' '.join('%s%.0f' % (c, 100 * p) for p, c in G), flush=True)
    V = collections.Counter()                                                              # 每張卡單獨能省下的次數
    for l, (b, G) in res.items():
        for p, c in G: V[c] += max(0, wt[l] * (draft.use(b) - draft.use(p)))
    print('單獨拿它能少用幾次刷新或重置：', '、'.join('%s %.1f' % x for x in V.most_common(25)), flush=True)


if __name__ == '__main__': main(float(sys.argv[1]), [int(x) for x in sys.argv[2:]])
