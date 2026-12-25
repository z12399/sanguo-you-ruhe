"""銘文放在哪張手牌上，對第 120 關以後最有用：拿 clate.py 抽樣找到的好隊，逐一把手上那張卡的銘文換成別的，
看該敵陣最佳勝率的變化，平均後存 WORK/lateins.json（{卡: {銘文: 平均多幾個百分點}}）。用法：python lateins.py [每組取幾隊] [最多幾組]"""
import collections, glob, json, sys, time
import rogsim as R, brain as B

T, C = 124, R.conflicts(); S56 = [R.INAME[i] for i, r in R.INS.items() if r in (5, 6) and i in R.INAME]


def main(top=2, most=60, tag='li'):
    t0 = time.time(); S = [json.loads(x) for g in glob.glob(str(R.WORK / 'clate-*.jsonl')) for x in open(g, encoding='utf-8')]; own = dict(map(tuple, B.load()['owned']))
    S = [s for s in S if s['p'] >= .04][-most:]; cap = R.cap(T); q = {}; plan = []                                   # q: (deck, sid, lid) → None
    for k, s in enumerate(S):
        ext = {n for n, _ in s['ext']}; tm = []
        for t, sid, _ in s['teams'][:4]:
            d = [(n, own.get(n, i) if n not in ext else i) for n, i in t]; dk = tuple(R.deck(d))
            if R.cost(dk) <= cap: tm.append((tuple(d), dk, sid))
        for d, dk, sid in tm: q[(dk, sid, s['l'])] = None
        plan.append((k, s['l'], ext, tm))
    def ev(items, n, seed):
        items = list(dict.fromkeys(items)); r = R.run([(d, s, 0, T, l) for d, s, l in items], n, seed0=seed, tag=tag); return {x: o['win'] / o['n'] for x, o in zip(items, r)}
    base = ev(list(q), 200, 5); V = {}
    for k, l, ext, tm in plan:
        for d, dk, sid in tm[:top]:
            for j, (n, old) in enumerate(d):
                if n in ext or n not in own: continue
                for x in S56:
                    if x == old or R.IID[x] in C[R.CID[n]]: continue
                    e = dk[:j] + (R.deck([(n, x)])[0],) + dk[j + 1:]
                    if R.cost(e) <= cap: V.setdefault((k, n, x), []).append((e, sid, l))
    print(len(S), '組樣本', len(V), '種替換', '%.0f 秒' % (time.time() - t0), flush=True)
    r1 = ev([x for v in V.values() for x in v], 24, 5); best = {k: max((base[(dk, s, l)] for d, dk, s in tm), default=0) for k, l, ext, tm in plan}
    keep = {key: max(v, key=lambda x: r1[x]) for key, v in V.items() if max(r1[x] for x in v) >= best[key[0]] - .06}; r2 = ev(list(keep.values()), 160, 105)
    base2 = ev(list(q), 160, 105); bk = {k: (l, ext, tm, max((base2[(dk, s, l)] for d, dk, s in tm), default=0)) for k, l, ext, tm in plan}
    w = collections.Counter(l for _, l, _, _ in plan); g = collections.defaultdict(lambda: collections.defaultdict(float)); W = sum(1 / w[l] for _, l, _, _ in plan)
    for (k, n, x) in V:
        l, ext, tm, b = bk[k]; no = max((base2[(dk, s, l)] for d, dk, s in tm if n not in dict(d)), default=0)      # 不含這張卡的隊不受影響
        p = r2[keep[(k, n, x)]] if (k, n, x) in keep else max(r1[y] for y in V[(k, n, x)]); g[n][x] += (max(no, p) - b) / w[l] / W * 100
    out = {n: {x: round(v, 3) for x, v in q.items()} for n, q in g.items()}; json.dump(dict(st=max(s['st'] for s in S), n=len(S), own=own, gain=out), open(R.WORK / 'lateins.json', 'w', encoding='utf-8'), ensure_ascii=False)
    z = sorted(((v, n, x) for n, q in out.items() for x, v in q.items()), reverse=True)
    print('%.0f 秒；平均多幾個百分點（第 120 關後 11 組敵陣）：' % (time.time() - t0), ' '.join('%s→%s%+.1f' % (x, n, v) for v, n, x in z[:45]))
    for n in sorted(out, key=lambda n: -max(out[n].values()))[:12]: print('  %s（現在 %s）：' % (n, own[n] or '無'), ' '.join('%s%+.1f' % (x, v) for x, v in sorted(out[n].items(), key=lambda z: -z[1])[:9]), '… 最差', ' '.join('%s%+.1f' % (x, v) for x, v in sorted(out[n].items(), key=lambda z: z[1])[:2]))


if __name__ == '__main__': main(*(int(x) for x in sys.argv[1:3]))
