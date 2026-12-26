"""挑銘文（第 107 關起）：看真正會卡住的那段。200 系列敵陣用第 T2 關、300 系列（含第 200 關後的 18 組）用第 T3 關評估，
按「之後大約會遇到幾次」加權，只對勝率在中間、會被銘文影響的敵陣細算。
每個（銘文, 卡, 位置）都同時打一隊「同樣位置但用舊銘文」當對照，排隊帶來的進步不會算成銘文的功勞。
2026-12-26 07:40 加第 1.5 步：直接裝在現有好隊上、不改隊形的成對比較。原本的粗篩每種只打 5 場，「每隊只多 3～5%、但很多隊都有」的銘文會被雜訊蓋掉
（例：于吉[重生5] 到第 340 關能少用 2.5 次，第 147、174 關出現過都沒選到）。
用法：python inslate.py <關數> "<五個銘文>" """
import collections, json, sys, time
import rogsim as R, libd, brain as B, draft, goals


def choose(owned, options, stage, tag='il', nw=13, quiet=True):
    t0 = time.time(); have = dict(owned); say = lambda s: quiet or print('  %s %.0f 秒 %d 萬場' % (s, time.time() - t0, fights // 10000), flush=True); T2, T3 = min(199, max(draft.MID, stage + 14)), max(draft.FAR, R.virtual(stage) + 10); wt = {l: w for l, w in draft.weights(stage).items() if w > .05}
    TL = {l: T2 if l < 300 else max(draft.TL(l), R.virtual(stage) + 10) for l in wt}; CAP = {l: R.cap(TL[l]) for l in wt}; mean = lambda q: 1 - sum(wt[l] * draft.use(q[l]) for l in q) / sum(wt[l] for l in q); fights = 0      # 1－平均每關消耗次數
    enc = {n: R.deck([(n, i)])[0] for n, i in owned}; cost = {n: R.cost([enc[n]]) for n in enc}; dk = lambda t: tuple(enc[n] for n in t)

    def run(items, k, seed0):
        """items＝[(deck, sid, lid)] → [(勝率, 剩餘卡差)]"""
        nonlocal fights; u = list(dict.fromkeys(items)); fights += len(u) * k; two = lambda l: (TL[l] - 6, TL[l] + 8) if k >= 30 and l >= 300 else (TL[l],)      # 同一隊會在某一關突然斷崖（呂綺玲308 第 310 關 93%、第 318 關 43%），所以後段看前後兩關的平均
        J = [(x, T) for x in u for T in two(x[2])]; m = collections.defaultdict(list); G2 = collections.defaultdict(list); [G2[len(two(x[2]))].append((x, T)) for x, T in J]
        for c, v in G2.items():
            for (x, _), o in zip(v, R.run([(x[0], x[1], 0, T, x[2]) for x, T in v], k // c, seed0=seed0, tag=tag)): m[x].append((o['win'] / o['n'], o['left_down'] - o['left_up']))
        m = {x: (sum(p for p, _ in v) / len(v), sum(q for _, q in v) / len(v)) for x, v in m.items()}; return [m[x] for x in items]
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
    GO = {(x[1], x[2]): v for x, v in goals.credit(owned, wt, base).items() if x[0] == '銘' and x[1] in options and x[2] in have and R.IID[x[1]] not in B.C[R.CID[x[2]]] and B.ALLOW[0](x[1], x[2])}      # 目標隊正在等的搭配（goals.py）
    cards += sorted({n for _, n in GO} - set(cards))

    def variants(op, n, t, cap):
        """[(裝新銘文的隊, 同位置舊銘文的隊)]"""
        new = R.deck([(n, op)])[0]; nc = R.cost([new]); c0 = sum(cost[x] for x in t); d = dk(t)
        if n in t:
            i = t.index(n); e = d[:i] + (new,) + d[i + 1:]
            return [(e, d)] if c0 - cost[n] + nc <= cap else [(e[:j] + e[j + 1:], d) for j in range(len(e)) if j != i and R.cost(e[:j] + e[j + 1:]) <= cap]
        out = [(d[:i] + (new,) + d[i + 1:], d[:i] + (enc[n],) + d[i + 1:]) for i in range(len(t)) if c0 - cost[t[i]] + nc <= cap]
        return out + ([(d[:i] + (new,) + d[i:], d[:i] + (enc[n],) + d[i:]) for i in range(len(t) + 1)] if len(t) < 8 and c0 + nc <= cap else [])
    first = {(n, l): next(((t, s) for _, t, s in L[l] if n in t), None) for n in cards for l in L}

    acc = {}                                                                                  # {(搭配, 敵陣): [場數, 新銘文勝場, 舊銘文勝場]}，成對比較的累計

    def pair(ks, q, sd, lo=.01, hi=1.):
        """把銘文直接裝在每組敵陣第一支含這張卡的好隊上（不改隊形），新舊用同一組種子各打 q 場。"""
        A = [(k, l) for k in ks for l in L if first[(k[1], l)] and lo <= base[l] <= hi]; new, old = [], []
        for k, l in A:
            t, s = first[(k[1], l)]; i = t.index(k[1]); d = dk(t); e = d[:i] + (R.deck([(k[1], k[0])])[0],) + d[i + 1:]
            while R.cost(e) > CAP[l]: e = e[:-1] if i < len(e) - 1 else e[1:]                  # 超過統率就少帶一張（第 201 關後上限 180，通常不會發生）
            new.append((e, s, l)); old.append((d, s, l))
        z = run(new + old, q, sd)
        for i, x in enumerate(A): a = acc.setdefault(x, [0, 0., 0.]); a[0] += q; a[1] += q * z[i][0]; a[2] += q * z[i + len(A)][0]

    def worth(k):
        """裝上去以後各敵陣的勝率。隊裡本來就有這張卡：用成對的差距（新－舊）；沒有這張卡：新隊要比現在最好的多一點才算（挑位置、挑隊會偏高）。"""
        w = {**base, **ctl}
        for l in L:
            a = acc.get((k, l)); p, b = (a[1] / a[0], a[2] / a[0]) if a else (0, 0)
            if k[1] in L[l][0][1]: w[l] = max(keep(k, l), min(1, max(0, w[l] + p - b)))
            elif a: w[l] = max(w[l], p - .01)
            w[l] = max(w[l], E2.get((k, l), 0) - .015)
        return w
    # 2. 粗篩：先只看每組最好的一隊，前 40 個再加第二隊
    ctl = dict(base); E, E2 = {}, {}                                                         # E＝每個（銘文, 卡）在各敵陣目前量到的勝率；E2＝只收 300 場以上的
    keys = [(op, n) for op in dict.fromkeys(options) for n in cards if R.IID[op] not in B.C[R.CID[n]] and op != have[n] and B.ALLOW[0](op, n)]; C = collections.defaultdict(dict)
    keep = lambda k, l: max((p for p, t, s in L[l] if k[1] not in t), default=0.)              # 不含這張卡的舊隊照樣能用
    rough = lambda k: sum(wt[l] * max(keep(k, l), min(1, max((q for q, _ in C[(k, l)].values()), default=0) - .2)) for l in weak)
    top = keys
    for q, cut in ((0, 40), (1, 16)):
        A = [(k, l, v, L[l][q][2]) for k in top for l in weak if len(L[l]) > q for v in variants(*k, L[l][q][1], CAP[l])]
        for (k, l, v, s), z in zip(A, run([(v[0], s, l) for k, l, v, s in A], 5, 21)): C[(k, l)][(v, s)] = (z[0] + .02 * z[1], 0)
        top = sorted(top, key=lambda k: -rough(k))[:cut]
    say('粗篩')
    # 3. 複篩與定案：新舊銘文用同一組種子對打
    found = {}
    for m, q, n, sd, slack in ((3, 50, 8, 31, .15), (2, 300, 4, 41, .05), (1, 800, 4, 71, 0)):
        A = [(k, l, v, s) for k in top for l in weak for (v, s), _ in sorted(C[(k, l)].items(), key=lambda z: -z[1][0])[:m]]
        x = run([(v[0], s, l) for k, l, v, s in A] + [(v[1], s, l) for k, l, v, s in A], q, sd); D = collections.defaultdict(dict); e = {}
        for i, (k, l, v, s) in enumerate(A):
            a, b = x[i], x[i + len(A)]; D[(k, l)][(v, s)] = (a[0] + (.02 * a[1] if q < 100 else 0), b[0]); found[(l, v[0], s)] = (a[0], k); e[(k, l)] = max(e.get((k, l), 0), a[0])
            if q >= 200: ctl[l] = max(ctl[l], b[0]); found[(l, v[1], s)] = (b[0], None)
        E.update(e); E2.update(e if q >= 200 else {}); f = (lambda p: p) if q < 200 else (lambda p: -draft.use(p)); g = lambda k, l: max((p for p, _ in D[(k, l)].values()), default=0) if q < 200 else E.get((k, l), 0)
        val = {k: sum(wt[l] * f(max(keep(k, l), g(k, l))) for l in weak) for k in top}; top = sorted(top, key=lambda k: -val[k])[:n]
        C = collections.defaultdict(dict, {z: v for z, v in D.items() if e.get(z, 0) > ctl[z[1]] - slack})      # 明顯比現在差的敵陣不再細算，沿用這次的數字
    # 4. 不改隊形直接裝上去：先掃全部搭配，再和上面的優勝者放在一起定案
    say('複篩'); few = lambda ks, n: sorted(ks, key=lambda k: -mean(worth(k)))[:n]; pair(keys, 30, 22, .01, .99); K = few(keys, 24); pair(K, 120, 32, .01, .99); U = list(dict.fromkeys(top + few(K, 7) + list(GO)))
    pair(U, 500, 42, .01, .985); pair(U, 150, 44, .985001, 1.); pair(few(U, 4), 1200, 43, .01, .985); say('成對')
    b = mean({**base, **ctl}); bb = {**base, **ctl}
    def goal(k, w): return sum(max(0, v - wt[l] * (draft.use(bb.get(l, 0)) - draft.use(w.get(l, 0)))) for l, v in GO[k][1].items()) / sum(wt[l] for l in bb) if k in GO else 0      # 目標隊缺件的分數，扣掉馬上就看得到的進步，不重複算
    KE = {} if not GO and goals.plan(owned) is None else goals.kept(owned); again = .15 + (1 - 5 / 123) ** max(0, .8 * (draft.END - R.virtual(stage)))      # 蓋掉計畫裡已經裝對的銘文：之後多半還會再遇到同一個，所以只扣一部分，越後面扣越多
    def spoil(k, w): return again * sum(max(0, v - wt[l] * (draft.use(w.get(l, 0)) - draft.use(bb.get(l, 0)))) for l, v in KE[k[1]].items() if l in wt) / sum(wt[l] for l in bb) if k[1] in KE else 0
    soft = lambda k, m: b - .3 * (b - m) if k in GO and m < b else m                        # 計畫裡的搭配：其他缺件還沒到齊前會先退步一點，那是暫時的，只算三成
    rows = [(soft(k, mean(w)) + goal(k, w) - spoil(k, w), k[0], k[1], have[k[1]], w) for k in U for w in [worth(k)]]
    # 5. 五個都沒有明顯幫助（進步在誤差內）時，丟給沒在用的卡，不蓋掉主力的銘文；優先給還沒有銘文、而且這個銘文在好隊裡常配給它的卡
    try: ins = json.load(open(R.WORK / 'fp125ins.json', encoding='utf-8'))
    except Exception: ins = {}
    idle = [(op, n) for op in dict.fromkeys(options) for n in have if not use[n] and op != have[n] and R.IID[op] not in B.C[R.CID[n]] and B.ALLOW[0](op, n)]
    if idle: k = max(idle, key=lambda k: (not have[k[1]], ins.get(k[1], {}).get(k[0], 0) + .02 * draft.LATE.get(k[1], 0))); rows.append((b + .002, k[0], k[1], have[k[1]], {}))
    # 計畫在等的那一樣，加完計畫的分數只要不比現在差就算有用，不套「誤差內就丟給閒置卡」（2026-12-26 第 215 關：呂布[飛軍#] 值 0.2 次，被丟給閒置卡的 +0.2% 蓋掉）
    rows.sort(key=lambda r: -(r[0] + (.0025 if (r[1], r[2]) in GO and r[4] and r[0] >= b + .0003 else .002 if not r[3] and r[4] and r[0] >= b else 0)))                       # 差不多時優先給還沒有銘文的主力
    nm = {i: n for n, i in R.CID.items()}; T = collections.defaultdict(list); win = rows[0][1:3] if rows else None
    b0 = {**base, **ctl}; up = sorted(((w - b0[l], l, w) for l, w in rows[0][4].items() if w - b0[l] >= .015), reverse=True)[:4] if rows else []
    choose.why = '五個都沒有明顯幫助，先給沒在用的卡，不蓋掉主力的銘文' if rows and not rows[0][4] else '幫到' + '、'.join('%s隊 %.0f→%.0f%%' % (R.ROG[l].get('name'), 100 * b0[l], 100 * w) for _, l, w in up) if up else '各隊差不多，選平均略好的'
    if win in GO: choose.why = '全局計畫在等這一樣（' + '、'.join('%s隊' % R.ROG[l].get('name') for l in GO[win][1]) + '）；' + choose.why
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
