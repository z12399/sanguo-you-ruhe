"""挑銘文（第 107 關起）：看真正會卡住的那段。200 系列敵陣用第 T2 關、300 系列（含第 200 關後的 18 組）用第 T3 關評估，
按「之後大約會遇到幾次」加權，只對勝率在中間、會被銘文影響的敵陣細算。
每個（銘文, 卡, 位置）都同時打一隊「同樣位置但用舊銘文」當對照，排隊帶來的進步不會算成銘文的功勞。
用法：python inslate.py <關數> "<五個銘文>" """
import collections, json, sys, time
import rogsim as R, libd, brain as B, draft


def choose(owned, options, stage, tag='il', nw=16, quiet=True):
    t0 = time.time(); have = dict(owned); T2, T3 = min(199, max(draft.MID, stage + 14)), draft.FAR; wt = {l: w for l, w in draft.weights(stage).items() if w > .05}
    TL = {l: T2 if l < 300 else max(draft.TL(l), stage + 15) for l in wt}; CAP = {l: R.cap(TL[l]) for l in wt}; mean = lambda q: 1 - sum(wt[l] * draft.use(q[l]) for l in q) / sum(wt[l] for l in q); fights = 0      # 1－平均每關消耗次數
    enc = {n: R.deck([(n, i)])[0] for n, i in owned}; cost = {n: R.cost([enc[n]]) for n in enc}; dk = lambda t: tuple(enc[n] for n in t)

    def run(items, k, seed0):
        """items＝[(deck, sid, lid)] → [(勝率, 剩餘卡差)]"""
        nonlocal fights; u = list(dict.fromkeys(items)); fights += len(u) * k; res = R.run([(d, s, 0, TL[l], l) for d, s, l in u], k, seed0=seed0, tag=tag) if u else []
        m = {x: (o['win'] / o['n'], o['left_down'] - o['left_up']) for x, o in zip(u, res)}; return [m[x] for x in items]
    # 1. 現在每組敵陣最好的幾隊
    J = []
    for l in wt:
        for r in draft.own_rows(owned, l, 9, TL[l]) + [r for r in libd.rows(l) if all(n in have for n in r[0])][:4]:
            t = list(r[0])
            while sum(cost[n] for n in t) > CAP[l]: t.pop()
            J.append((l, tuple(t), r[1]))
    J = list(dict.fromkeys(J)); by = collections.defaultdict(list)
    for (l, t, s), z in zip(J, run([(dk(t), s, l) for l, t, s in J], 50, 11)): by[l].append((z[0] + .02 * z[1], t, s))
    K = [(l, t, s) for l, x in by.items() for _, t, s in sorted(x, key=lambda z: -z[0])[:4]]; L = collections.defaultdict(list)
    for (l, t, s), z in zip(K, run([(dk(t), s, l) for l, t, s in K], 200, 12)): L[l].append((z[0], t, s))
    for l in L: L[l].sort(key=lambda z: -z[0])
    base = {l: L[l][0][0] for l in L}; weak = sorted((l for l in L if .04 <= base[l] <= .975), key=lambda l: -wt[l] * base[l] * (1 - base[l]))[:nw]
    use = collections.Counter(); [use.update({n: wt[l] for n in t}) for l in L for _, t, _ in L[l][:3]]; cards = [n for n, _ in use.most_common(26)]                  # 只看好隊常用的卡

    def variants(op, n, t, cap):
        """[(裝新銘文的隊, 同位置舊銘文的隊)]"""
        new = R.deck([(n, op)])[0]; nc = R.cost([new]); c0 = sum(cost[x] for x in t); d = dk(t)
        if n in t:
            i = t.index(n); e = d[:i] + (new,) + d[i + 1:]
            return [(e, d)] if c0 - cost[n] + nc <= cap else [(e[:j] + e[j + 1:], d) for j in range(len(e)) if j != i and R.cost(e[:j] + e[j + 1:]) <= cap]
        out = [(d[:i] + (new,) + d[i + 1:], d[:i] + (enc[n],) + d[i + 1:]) for i in range(len(t)) if c0 - cost[t[i]] + nc <= cap]
        return out + ([(d[:i] + (new,) + d[i:], d[:i] + (enc[n],) + d[i:]) for i in range(len(t) + 1)] if len(t) < 8 and c0 + nc <= cap else [])
    # 2. 粗篩：先只看每組最好的一隊，前 40 個再加第二隊
    keys = [(op, n) for op in dict.fromkeys(options) for n in cards if R.IID[op] not in B.C[R.CID[n]] and op != have[n] and B.ALLOW[0](op, n)]; C = collections.defaultdict(dict)
    keep = lambda k, l: max((p for p, t, s in L[l] if k[1] not in t), default=0.)              # 不含這張卡的舊隊照樣能用
    rough = lambda k: sum(wt[l] * max(keep(k, l), min(1, max((q for q, _ in C[(k, l)].values()), default=0) - .2)) for l in weak)
    top = keys
    for q, cut in ((0, 50), (1, 20)):
        A = [(k, l, v, L[l][q][2]) for k in top for l in weak if len(L[l]) > q for v in variants(*k, L[l][q][1], CAP[l])]
        for (k, l, v, s), z in zip(A, run([(v[0], s, l) for k, l, v, s in A], 5, 21)): C[(k, l)][(v, s)] = (z[0] + .02 * z[1], 0)
        top = sorted(top, key=lambda k: -rough(k))[:cut]
    # 3. 複篩與定案：新舊銘文用同一組種子對打
    ctl = dict(base); found = {}; E = {}                                                     # E＝每個（銘文, 卡）在各敵陣目前量到的勝率
    for m, q, n, sd, slack in ((4, 50, 10, 31, .15), (2, 300, 5, 41, .05), (1, 1000, 5, 71, 0)):
        A = [(k, l, v, s) for k in top for l in weak for (v, s), _ in sorted(C[(k, l)].items(), key=lambda z: -z[1][0])[:m]]
        x = run([(v[0], s, l) for k, l, v, s in A] + [(v[1], s, l) for k, l, v, s in A], q, sd); D = collections.defaultdict(dict); e = {}
        for i, (k, l, v, s) in enumerate(A):
            a, b = x[i], x[i + len(A)]; D[(k, l)][(v, s)] = (a[0] + (.02 * a[1] if q < 100 else 0), b[0]); found[(l, v[0], s)] = (a[0], k); e[(k, l)] = max(e.get((k, l), 0), a[0])
            if q >= 200: ctl[l] = max(ctl[l], b[0]); found[(l, v[1], s)] = (b[0], None)
        E.update(e); f = (lambda p: p) if q < 200 else (lambda p: -draft.use(p)); g = lambda k, l: max((p for p, _ in D[(k, l)].values()), default=0) if q < 200 else E.get((k, l), 0)
        val = {k: sum(wt[l] * f(max(keep(k, l), g(k, l))) for l in weak) for k in top}; top = sorted(top, key=lambda k: -val[k])[:n]
        C = collections.defaultdict(dict, {z: v for z, v in D.items() if e.get(z, 0) > ctl[z[1]] - slack})      # 明顯比現在差的敵陣不再細算，沿用這次的數字
    # 4. 其他敵陣：隊裡有這張卡時，換掉舊銘文會不會變差
    st = [l for l in L if l not in weak]; A = [(k, l, v, s) for k in top for l in st for _, t, s in L[l][:3] if k[1] in t for v in variants(*k, t, CAP[l])[:2]]; D = collections.defaultdict(float)
    for (k, l, v, s), z in zip(A, run([(v[0], s, l) for k, l, v, s in A], 200, 12)): D[(k, l)] = max(D[(k, l)], z[0])
    rows = []; b = mean({**base, **ctl})
    for k in top:
        w = {l: max(ctl[l] if not any(k[1] in t for _, t, _ in L[l][:1]) else keep(k, l), E.get((k, l), 0)) for l in weak}
        w.update({l: base[l] if k[1] not in L[l][0][1] else max(keep(k, l), D[(k, l)]) for l in st}); rows.append((mean(w), k[0], k[1], have[k[1]], w))
    # 5. 五個都沒有明顯幫助（進步在誤差內）時，丟給沒在用的卡，不蓋掉主力的銘文；優先給還沒有銘文、而且這個銘文在好隊裡常配給它的卡
    try: ins = json.load(open(R.WORK / 'fp125ins.json', encoding='utf-8'))
    except Exception: ins = {}
    idle = [(op, n) for op in dict.fromkeys(options) for n in have if not use[n] and op != have[n] and R.IID[op] not in B.C[R.CID[n]] and B.ALLOW[0](op, n)]
    if idle: k = max(idle, key=lambda k: (not have[k[1]], ins.get(k[1], {}).get(k[0], 0) + .02 * draft.LATE.get(k[1], 0))); rows.append((b + .002, k[0], k[1], have[k[1]], {}))
    rows.sort(key=lambda r: -(r[0] + (.002 if not r[3] and r[4] and r[0] >= b else 0)))                       # 差不多時優先給還沒有銘文的主力
    nm = {i: n for n, i in R.CID.items()}; T = collections.defaultdict(list); win = rows[0][1:3] if rows else None
    b0 = {**base, **ctl}; up = sorted(((w - b0[l], l, w) for l, w in rows[0][4].items() if w - b0[l] >= .015), reverse=True)[:4] if rows else []
    choose.why = '五個都沒有明顯幫助，先給沒在用的卡，不蓋掉主力的銘文' if rows and not rows[0][4] else '幫到' + '、'.join('%s隊 %.0f→%.0f%%' % (R.ROG[l].get('name'), 100 * b0[l], 100 * w) for _, l, w in up) if up else '各隊差不多，選平均略好的'
    for (l, d, s), (p, k) in found.items():                                                     # 好隊存進規劃隊庫（新銘文的只存這次選中的）
        if (k is None or k == win) and p >= base[l] - .02: T[l].append([[[R.NAME[c[0]], R.INAME.get(c[2], '')] for c in d], s, round(p, 3)])
    draft.save(T, TL)
    if not quiet:
        print('200 系列第 %d 關／300 系列第 %d 關，基準 %.1f%%，細算 %d 組，%d 萬場 %.0f 秒' % (T2, T3, 100 * b, len(weak), fights // 10000, time.time() - t0), ' '.join('%s%d %.0f' % (R.ROG[l].get('name'), l, 100 * ctl[l]) for l in weak))
        for p, op, n, old, w in rows: print('  %.2f%% %s→%s（原%s） %s' % (100 * p, op, n, old or '無', ' '.join('%s%+.0f' % (R.ROG[l].get('name'), 100 * (w[l] - {**base, **ctl}[l])) for l in sorted(w, key=lambda l: -abs(w[l] - {**base, **ctl}[l])) if abs(w[l] - {**base, **ctl}[l]) > .03)[:150]))
    choose.info = '基準 %.1f%%，細算 %d 組，%d 萬場 %.0f 秒' % (100 * b, len(weak), fights // 10000, time.time() - t0)
    return T3, [r[:4] for r in rows] + [(b, '-', '-', '')]


if __name__ == '__main__':
    d = B.load(); st = int(sys.argv[1]); B.limit(d, st); choose([tuple(x) for x in d['owned']], sys.argv[2].split(), st, tag='ilt', quiet=False)
