"""挑銘文（計畫版，2026-12-26 18:00）：直接用「全局計畫湊齊以後的配置」評分。
原本的 inslate.py 看的是現在這套半成品配置，每次約 40 萬場；但真正會輸的是第 300 關以後，那時計畫多半已經湊齊，看現在的配置會挑到之後用不到的東西。
1. 五個裡有計畫在等的：值幾次就是 plan.json 的 need，不必再模擬。
2. 沒有的：每個（銘文, 卡）放進計畫配置，和原本的配置用同一組種子成對比（只試不會動到關鍵銘文的卡），前幾名換種子複驗。
3. 都要扣掉「近處代價」：蓋掉的舊銘文如果是接下來 40 關現有隊伍在靠的，會多用幾次。
4. 省不到 MIN 次就給沒在用的卡。
用法：python planpick.py <關數> "<五個銘文>" """
import collections, json, sys, time
import rogsim as R, brain as B, draft, goals, plan, plansearch

MIN = .03


def near(owned, ks, stage, tag, q=160):
    """蓋掉舊銘文以後，接下來 40 關會多用幾次：{(銘文, 卡): 次數}。只看目前每組敵陣最好的幾隊（現在的銘文），不含這張卡的隊不受影響。"""
    T = R.virtual(stage) + 12; ids = [l for l in R.level_ids(T)]; w = 40 / len(ids); cap = R.cap(T); have = dict(owned); D = {}
    enc = lambda n, i: D.setdefault((n, i), R.deck([(n, i)])[0]); need = {k[1] for k in ks}; H = {}
    for l in ids:
        v = [r for r in draft.own_rows(owned, l, 5, T)]; H[l] = [(tuple(r[0]), r[1]) for r in v]
    def deck(t, ch):
        d = tuple(enc(n, ch.get(n, have[n])) for n in t)
        while R.cost(d) > cap: d = d[:-1]
        return d
    J = [(None, l, t, s) for l in ids for t, s in H[l] if need & set(t) or t == H[l][0][0]] + [(k, l, t, s) for k in ks for l in ids for t, s in H[l] if k[1] in t]
    # 沒含這張卡的隊沿用原本的數字，所以每組敵陣也把第一支不含它的隊打一次
    J += [(None, l, *x) for k in need for l in ids for x in [next((x for x in H[l] if k not in x[0]), None)] if x]; J = list(dict.fromkeys(J))
    z = {j: o['win'] / o['n'] for j, o in zip(J, R.run([(deck(t, {k[1]: k[0]} if k else {}), s, 0, T, l) for k, l, t, s in J], q, seed0=61, tag=tag))} if J else {}; out = {}
    for k in ks:
        c = 0
        for l in ids:
            old = max((z[(None, l, *x)] for x in H[l] if (None, l, *x) in z), default=None)
            if old is None: continue
            new = max([z[(k, l, *x)] for x in H[l] if k[1] in x[0]] + [z[(None, l, *x)] for x in H[l] if k[1] not in x[0] and (None, l, *x) in z], default=0); c += w * max(0, draft.use(plan.shrink(new, old, q)) - draft.use(old))
        out[k] = c
    return out


def choose(owned, options, stage, tag='pp', quiet=True):
    t0 = time.time(); R.STAT = getattr(R, 'STAT', 0); s = plansearch.load(); s.tag = tag; have = dict(owned); options = list(dict.fromkeys(options)); say = lambda *x: quiet or print(*x, '%.0f 秒' % (time.time() - t0), flush=True)
    tot = sum(s.wt.values()); o = s.cur(); base = 1 - sum(s.wt[l] * draft.use(o[l][0] if l in o else 0) for l in s.wt) / tot; ok = lambda op, n: n in have and op != have[n] and R.IID[op] not in B.C[R.CID[n]] and B.ALLOW[0](op, n)
    G = {(x[1], x[2]): v for x, v in (goals.plan(owned) or {}).items() if x[0] == '銘' and x[1] in options and ok(x[1], x[2])}; rows = {k: (v[0] / goals.PD, {l: g / goals.PD for l, g in v[1].items()}, '計畫') for k, v in G.items()}; best = max((v[0] for v in rows.values()), default=0); hurt = {n: sum(v.values()) for n, v in s.dep.items()}
    if best < .6:                                           # 有值 0.6 次以上的計畫缺件就直接拿；沒有才花時間找別的用法
        use = collections.Counter(n for l in s.p for x in s.p[l][:3] for n in x[1] if n in have); cards = [n for n, _ in use.most_common(60) if hurt.get(n, 0) < 1.2 or s.a[n] != have[n]]; ids = [l for l in s.p if .03 < s.p[l][0][0] < .985]
        keys = [(n, op) for n in cards for op in options if ok(op, n) and op != s.a[n]]; first = {(n, l): next((x for x in s.p[l] if n in x[1]), None) for n in cards for l in ids}; acc = collections.defaultdict(lambda: [0, 0., 0.])
        for q, sd, cut in ((16, 1, 36), (100, 2, 8), (400, 3, 4)):
            A = [(k, l) for k in keys for l in ids if first[(k[0], l)]]; C = list({(k[0], l) for k, l in A}); item = lambda n, l, a: (l, first[(n, l)][1], first[(n, l)][2], a)
            z = s.win([item(k[0], l, {**s.a, k[0]: k[1]}) for k, l in A] + [item(n, l, s.a) for n, l in C], q, sd); c = dict(zip(C, z[len(A):])); g = collections.defaultdict(float)
            for (k, l), p in zip(A, z): m = acc[(k, l)]; m[0] += q; m[1] += q * p; m[2] += q * c[(k[0], l)]
            for k, l in A:
                m = acc[(k, l)]; b = o[l][0]; p, c0 = m[1] / m[0], m[2] / m[0]; x = first[(k[0], l)]; alt = max((y[0] for y in s.p[l] if k[0] not in y[1]), default=0); e = min(1, max(0, x[0] + (plan.shrink(p, c0, m[0]) - c0 if q > 90 else p - c0))); g[k] += s.wt[l] * ((p - c0) * max(.2, 1 - b) if q < 90 else draft.use(b) - draft.use(max(e, alt)))
            keys = sorted(keys, key=lambda k: -g[k])[:cut]; say('  剩 %d 個搭配：' % len(keys), ' '.join('%s[%s]%+.2f' % (n, op, g[(n, op)]) for n, op in keys[:6]))
        for n, op in [k for k in keys if g[k] > MIN][:3]:
            g1, a, r = s.trial({n: op})
            if g1 < MIN: continue
            g2, W = s.confirm(a, r, 1200)
            if g2 > MIN: rows[(op, n)] = (g2, {l: s.wt[l] * (draft.use(x) - draft.use(y)) for l, (x, y) in W.items()}, '計畫配置裡 ' + '、'.join('%s隊 %.0f→%.0f%%' % (R.ROG[l % 1000].get('name'), 100 * x, 100 * y) for l, (x, y) in sorted(W.items(), key=lambda z: -s.wt[z[0]] * (draft.use(z[1][0]) - draft.use(z[1][1])))[:3] if y > x + .01))
            say('  %s[%s] 省 %.2f → 複驗 %.2f' % (n, op, g1, g2))
    N = near(owned, list(rows), stage, tag) if rows else {}; val = {k: v[0] - N.get(k, 0) for k, v in rows.items()}; X = sorted(val, key=lambda k: -val[k])
    out = [(base + val[k] / tot, k[0], k[1], have[k[1]]) for k in X if val[k] > MIN]
    if out:
        k = X[0]; choose.why = ('全局計畫在等這一樣（%s），湊齊能省 %.2f 次' % ('、'.join('%s隊' % R.ROG[l % 1000].get('name') for l in sorted(rows[k][1], key=lambda l: -rows[k][1][l])[:5]), rows[k][0]) if rows[k][2] == '計畫' else rows[k][2] + '，省 %.2f 次' % rows[k][0]) + ('；近處多用 %.2f 次' % N[k] if N.get(k, 0) > .01 else '')
    # 沒有幫助的：給計畫和現有好隊都沒在用的卡；優先給還沒有銘文、而且這個銘文在好隊裡常配給它的卡
    try: ins = json.load(open(R.WORK / 'fp125ins.json', encoding='utf-8'))
    except Exception: ins = {}
    busy = {n for l in s.p for x in s.p[l][:3] for n in x[1]} | {n for l in R.level_ids(R.virtual(stage) + 12) for r in draft.own_rows(owned, l, 3, R.virtual(stage) + 12) for n in r[0]}
    I = [(op, n) for op in options for n in have if ok(op, n) and (n not in busy)] or [(op, n) for op in options for n in have if ok(op, n) and hurt.get(n, 0) < .02]
    if I: k = max(I, key=lambda k: (not have[k[1]], ins.get(k[1], {}).get(k[0], 0) + .02 * draft.LATE.get(k[1], 0))); out.append((base + .0002, k[0], k[1], have[k[1]]))
    if not X or val[X[0]] <= MIN: choose.why = '計畫沒有在等的，放進計畫配置也都省不到 %.2f 次，給沒在用的卡' % MIN
    choose.info = '（計畫配置）基準 %.1f%%，%.0f 秒' % (100 * base, time.time() - t0); return plan.TP, out + [(base, '-', '-', '')]


def quick(owned, options, stage):
    """求快版（WORK/quick 存在時用，2026-12-27 13:20 使用者：盡快到第 400 關就好）：五個裡有計畫在等的就拿值最多次的，沒有就給沒在用的卡，完全不模擬。"""
    P = json.load(open(plan.F, encoding='utf-8')); have = dict(owned); ok = lambda op, n: n in have and op != have[n] and R.IID[op] not in B.C[R.CID[n]] and B.ALLOW[0](op, n)
    G = {(x[1], x[2]): v[0] / goals.PD for x, v in (goals.plan(owned) or {}).items() if x[0] == '銘' and x[1] in options and ok(x[1], x[2])}; X = sorted(G, key=lambda k: -G[k])
    busy = {n for v in P['p'].values() for n in (v[1] if v else [])} | {n for v in P['sh'].values() for t, _ in v for n in t}; last = {n for e in B.load()['log'][-150:] if 'deck' in e for n in e['deck']}
    try: ins = json.load(open(R.WORK / 'fp125ins.json', encoding='utf-8'))
    except Exception: ins = {}
    out = [(1 + G[k], k[0], k[1], have[k[1]]) for k in X if G[k] > MIN]
    for no in (busy | last, busy, set()):                   # 先挑計畫和最近都沒上場的卡，真的沒有才放寬
        I = [(op, n) for op in options for n in have if ok(op, n) and n not in no]
        if I: k = max(I, key=lambda k: (not have[k[1]], ins.get(k[1], {}).get(k[0], 0) + .02 * draft.LATE.get(k[1], 0))); out.append((1., k[0], k[1], have[k[1]])); break
    choose.why = '計畫在等這一樣，值 %.2f 次' % G[X[0]] if out and X and G[X[0]] > MIN else '五個都不是計畫在等的，給沒在用的卡'; choose.info = '（求快：不模擬）'; return plan.TP, out + [(1., '-', '-', '')]


if __name__ == '__main__':
    d = B.load(); st = int(sys.argv[1]); B.limit(d, st); T, r = choose([tuple(x) for x in d['owned']], sys.argv[2].replace('、', ' ').split(), st, tag='ppt', quiet=False); print(choose.info, '｜', choose.why)
    for x in r[:6]: print('  %.2f%% %s→%s（原%s）' % (100 * x[0], x[1], x[2], x[3] or '無'))
