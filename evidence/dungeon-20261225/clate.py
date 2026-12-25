"""模擬「照我們的選卡方式一路拿到第 120 關」的持牌，對第 120 關以後的敵陣找最佳隊，存下隊伍本身，
用來估：之後每張新卡、每個銘文放在哪張手牌上，對後段最有用。用法：python clate.py run <片> <秒數上限> [每組秒數] | stat"""
import collections, glob, json, random, sys, time
import rogsim as R, opt, brain as B, libd
C = R.conflicts(); LATE = json.load(open(R.WORK / 'late.json', encoding='utf-8')); INS = json.load(open(R.WORK / 'fp125ins.json', encoding='utf-8'))
S56 = [R.INAME[i] for i, r in R.INS.items() if r in (5, 6) and i in R.INAME]


def future_cards(rng, have, stage):
    """之後每次選卡：第 100 關前 8 選 2（池 2），之後 5 選 1（池 3）；照長期價值加一點雜訊挑。"""
    got = []
    for s in range((stage // 5) * 5 + 6, 121, 5):
        p, k, n = (2, 8, 2) if s <= 100 else (3, 5, 1); L = sorted(i for i in R.POOL[p] if R.NAME[i] not in have and R.NAME[i] not in got)
        q = sorted(rng.sample(L, k), key=lambda i: -(LATE.get(R.NAME[i], .05) + rng.random() * .12))[:n]; got += [R.NAME[i] for i in q]
    return got


def give(rng, n):
    """新卡的銘文：看過 5 個隨機五／六階銘文後拿最合適的一個（合適程度＝全卡池好隊裡的使用占比）。"""
    v = [x for x in rng.sample(S56, 7) if R.IID[x] not in C[R.CID[n]]]; w = INS.get(n, {})
    return max(v, key=lambda x: w.get(x, 0) + .001 * rng.random())


if __name__ == '__main__' and sys.argv[1] == 'run':
    part, limit = int(sys.argv[2]), float(sys.argv[3]); secs = float(sys.argv[4]) if len(sys.argv) > 4 else 24; rng = random.Random(time.time_ns() + part); t0 = time.time()
    f = open(R.WORK / ('clate-%d.jsonl' % part), 'a', encoding='utf-8'); ids = [x for x in R.level_ids(124) if x >= 300]; rng.shuffle(ids); k = 0
    while time.time() - t0 < limit:
        b = R.WORK / 'busy'
        while b.exists() and time.time() - b.stat().st_mtime < 420: time.sleep(1)
        d = B.load(); own = [tuple(x) for x in d['owned']]; st = libd.stage_now(d); ext = [(n, give(rng, n)) for n in future_cards(rng, {n for n, _ in own}, st)]; l = ids[k % len(ids)]; k += 1
        o = opt.Opt(own + ext, 124, [l], tag='cl%d' % part); o.rng.seed(time.time_ns())
        r = o.search(seeds=libd.seeds(o, l, 10), iters=99, wide=260, per0=8, secs=secs, final=200, quiet=True); p = r[0][0]; near = [x for q, x in r if q >= p - .06][:6]
        f.write(json.dumps(dict(l=l, p=p, st=st, ext=ext, own=own, teams=[[[list(o.owned[i]) for i in c[0]], c[1], q] for q, c in r if q >= p - .06][:6]), ensure_ascii=False) + '\n'); f.flush()
elif __name__ == '__main__':
    S = [json.loads(x) for g in glob.glob(str(R.WORK / 'clate-*.jsonl')) for x in open(g, encoding='utf-8')]; by = collections.defaultdict(list)
    for s in S: by[s['l']].append(s['p'])
    print(len(S), '組；', ' '.join('%s%d %.0f%%(%d)' % (R.ROG[l].get('name'), l, 100 * sum(v) / len(v), len(v)) for l, v in sorted(by.items(), key=lambda z: sum(z[1]) / len(z[1]))))
    a, n, o, m = collections.Counter(), collections.Counter(), collections.Counter(), 0.
    for s in S:
        w = .2 + s['p']; m += w; u = collections.Counter(x[0] for t in s['teams'] for x in t[0]); k = len(s['teams']); e = {x for x, _ in s['ext']}
        for c in e: n[c] += w; a[c] += w * u[c] / k
        for c, v in u.items():
            if c not in e: o[c] += w * v / k
    print('新卡（有它時被用上的比例）：', ' '.join('%s%.0f(%.0f)' % (c, 100 * a[c] / n[c], n[c]) for c in sorted(n, key=lambda c: -a[c] / n[c]) if n[c] > .5)[:900])
    print('手上的：', ' '.join('%s%.0f' % (c, 100 * v / m) for c, v in o.most_common()))
