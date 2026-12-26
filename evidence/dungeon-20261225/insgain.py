"""銘文願望清單：主力卡 × 全部會出現的五、六階銘文，直接裝在各敵陣目前最好的幾隊上（不改隊形），看後段平均能少用多少次刷新或重置。
用來檢查五選一有沒有漏掉該等的銘文。結果存 WORK/insgain.json。用法：python insgain.py [最多幾張卡] [只看這些卡，逗號分隔]"""
import collections, json, sys, time
import rogsim as R, brain as B, draft, auto


def main(top=26, only=()):
    t0 = time.time(); d = B.load(); own = [tuple(x) for x in d['owned']]; have = dict(own); B.limit(d, 188); wt = {l: w for l, w in draft.weights(201).items() if w > .05}; TL = {l: draft.TL(l) for l in wt}
    enc = {n: R.deck([(n, i)])[0] for n, i in own}; J = [(tuple(enc[n] for n in r[0]), r[1], 0, TL[l], l, tuple(r[0])) for l in wt for r in draft.own_rows(own, l, 9)]
    run = lambda js, n, sd: R.run([j[:5] for j in js], n, seed0=sd, tag='ig'); by = collections.defaultdict(list)
    for j, r in zip(J, run(J, 50, 11)): by[j[4]].append((r['win'] + .02 * (r['left_down'] - r['left_up']), j))
    K = [j for l in by for _, j in sorted(by[l], key=lambda z: -z[0])[:3]]; L = collections.defaultdict(list)
    for j, r in zip(K, run(K, 400, 12)): L[j[4]].append((r['win'] / r['n'], j))
    for l in L: L[l].sort(key=lambda z: -z[0])
    base = {l: L[l][0][0] for l in L}; ids = [l for l in L if .02 <= base[l] <= .985]; use = collections.Counter(n for l in ids for _, j in L[l] for n in j[5])
    cards = [n for n in only] or [n for n, _ in use.most_common(top)]; pool = sorted(set(auto.off_names(250).values()))
    keys = [(n, op) for n in cards for op in pool if op != have[n] and R.IID[op] not in B.C[R.CID[n]] and B.ALLOW[0](op, n)]; print(len(ids), '組敵陣', len(cards), '張卡', len(keys), '種搭配', flush=True)
    team = {(n, l): next((j for _, j in L[l] if n in j[5]), None) for n in cards for l in ids}; off = {(n, l): max([p for p, j in L[l] if n not in j[5]] + [0]) for n in cards for l in ids}; val = {}
    for q, cut, sd in ((14, 150, 21), (100, 40, 31), (600, 40, 41)):
        A = [(k, l) for k in keys for l in ids if team[(k[0], l)]]; js, ctl = [], {}
        for (n, op), l in A: j = team[(n, l)]; js.append((tuple(R.deck([(n, op)])[0] if c == enc[n] else c for c in j[0]), *j[1:]))
        C = sorted({(k[0], l) for k, l in A}); w = run(js + [team[c] for c in C], q, sd); f = lambda z: z['win'] / z['n'] + (.02 * (z['left_down'] - z['left_up']) if q < 90 else 0)
        for c, r in zip(C, w[len(js):]): ctl[c] = f(r)
        g = collections.defaultdict(float); det = collections.defaultdict(dict)
        for (k, l), r in zip(A, w):
            p, b = f(r), ctl[(k[0], l)]
            if q < 90: g[k] += wt[l] * (p - b) * max(.2, 1 - base[l])
            else: a = max(b, off[(k[0], l)]); g[k] += wt[l] * (draft.use(a) - draft.use(max(p, off[(k[0], l)]))); det[k][l] = (a, p)
        keys = sorted(keys, key=lambda k: -g[k])[:cut]
    print('%.0f 秒；到第 %d 關少用幾次（不改隊形）' % (time.time() - t0, draft.END))
    for k in keys: print('  %.2f 次 %s[%s]（現在%s） %s' % (g[k], k[0], k[1], have[k[0]] or '無', ' '.join('%s%d %.0f→%.0f' % (R.ROG[l].get('name'), l, 100 * a, 100 * p) for l, (a, p) in sorted(det[k].items(), key=lambda z: -(z[1][1] - z[1][0]))[:5] if p > a + .02)))
    json.dump([[*k, round(g[k], 3)] for k in keys], open(R.WORK / 'insgain.json', 'w', encoding='utf-8'), ensure_ascii=False)


if __name__ == '__main__': main(int(sys.argv[1]) if len(sys.argv) > 1 else 26, sys.argv[2].split(',') if len(sys.argv) > 2 else ())
