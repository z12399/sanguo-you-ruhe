"""5 選 1 的評估：把每張候選卡放進「各敵陣目前最強隊」的每個位置，好的再往下局部搜尋（隊裡一定要有這張卡），
比較加了它之後各敵陣的最佳勝率。評估關數同 draft.py（200 系列第 185 關、300 系列第 210 關）。
用法：python pickone.py <關數> 候選 候選 …（只印結果，不點選）"""
import collections, json, sys, time
from concurrent.futures import ThreadPoolExecutor
import rogsim as R, libd, brain as B, draft, fast, goals


class Must(fast.Fast):
    """隊裡一定要有第 must 張卡。"""
    must = None
    def ok(s, t): return (s.must is None or s.must in t) and super().ok(t)
    def rand(s):
        if s.must is None: return super().rand()
        r = s.rng; w = {i: s.pw[i] for i in range(len(s.owned)) if i != s.must}; t = [s.must]
        while w and len(t) < 8:
            i = r.choices(list(w), list(w.values()))[0]; del w[i]
            if s.ok(tuple(t + [i])): t.append(i)
        r.shuffle(t); return (tuple(t), r.choices(s.sids, s.sw)[0], s.gates[0])


def gains(cards, stage, secs=9., nw=16, tag='po', quiet=True, plan=False):
    """回傳 (現有各敵陣勝率, {卡: {敵陣: 勝率}}, 權重)；找到的隊存進規劃隊庫。
    plan＝True：假設全局計畫的銘文都到齊了再評估（新卡主要是第 301 關後才用得到，那時銘文大多已經換好）；找到的隊另外存給 plan.py。"""
    own = [tuple(x) for x in B.load()['owned']]; own, PS = goals.final(own) if plan else (own, {}); have = dict(own); cards = [c for c in cards if c not in have]; wt = {l: w for l, w in draft.weights(stage).items() if w > .05}; TL = {l: draft.TL(l) for l in wt}; TT = None
    if plan: import plan as PL; wt = PL.weights(stage); TL = {l: PL.TP for l in wt}; TT = PL.TPS                      # 和全局計畫看同樣的關數、同樣的權重（2026-12-26 21:55：第 355 關，精算看第 330、380 關）
    al = own + [(c, '') for c in cards]; enc = {n: R.deck([(n, i)])[0] for n, i in al}; cost = {n: R.cost([enc[n]]) for n in enc}; dk = lambda t: tuple(enc[n] for n in t); pos = {n: i for i, (n, _) in enumerate(al)}

    def run(items, k, seed0):                              # items＝[(卡名順序, 兵法, 敵陣)]
        u = list(dict.fromkeys(items)); m = collections.defaultdict(list); two = lambda l: (TT or (TL[l] - 6, TL[l] + 8)) if k >= 50 and l >= 300 else (TL[l],)      # 有的隊會在某一關突然斷崖，後段看前後兩關的平均（同 inslate.py）
        for c in (1, 2):
            v = [(x, T) for x in u for T in two(x[2]) if len(two(x[2])) == c]
            for (x, _), o in zip(v, R.run([(dk(x[0]), x[1], 0, T, x[2]) for x, T in v], k // c, seed0=seed0, tag=tag) if v else []): m[x].append((o['win'] / o['n'], o['left_down'] - o['left_up']))
        return [(PL.eff([p for p, _ in m[x]]) if TT else sum(p for p, _ in m[x]) / len(m[x]), sum(q for _, q in m[x]) / len(m[x])) for x in items]
    J = []
    for l in wt:
        for r in draft.own_rows(own, l, 9) + [r for r in libd.rows(l) if all(n in have for n in r[0])][:4] + PS.get(l, []):
            t = list(r[0])
            while sum(cost[n] for n in t) > R.cap(TL[l]): t.pop()
            J.append((tuple(t), r[1], l))
    J = list(dict.fromkeys(J)); by = collections.defaultdict(list)
    for x, z in zip(J, run(J, 50, 11)): by[x[2]].append((z[0] + .02 * z[1], x))
    K = [x for l in by for _, x in sorted(by[l], key=lambda z: -z[0])[:4]]; L = collections.defaultdict(list)
    for x, z in zip(K, run(K, 250, 12)): L[x[2]].append((z[0], x))
    for l in L: L[l].sort(key=lambda z: -z[0])
    base = {l: L[l][0][0] for l in L}; ids = [l for l in L if base[l] < (.97 if plan else .985)]; nw = min(nw, 12) if plan else nw      # 2026-12-27：省時間，已經 97% 的敵陣新卡最多也只多 3 個百分點

    def slots(t, c, cap):
        c0 = sum(cost[x] for x in t); a = [t[:i] + (c,) + t[i + 1:] for i in range(len(t)) if c0 - cost[t[i]] + cost[c] <= cap]
        return a + ([t[:i] + (c,) + t[i:] for i in range(len(t) + 1)] if len(t) < 8 and c0 + cost[c] <= cap else [])
    C = {(c, l): [(v, s, l) for _, (t, s, _) in L[l][:3] for v in slots(t, c, R.cap(TL[l]))] for c in cards for l in ids}
    for m, q, sd in ((10, 6, 21), (3, 50, 31), (2, 250, 41)):
        A = [(k, x) for k, v in C.items() for x in v]; D = collections.defaultdict(list)
        for (k, x), z in zip(A, run([x for _, x in A], q, sd)): D[k].append((z[0] + (.02 * z[1] if q < 100 else 0), x))
        S = {k: sorted(set(v), key=lambda z: -z[0]) for k, v in D.items()}; C = {k: [x for _, x in v[:m]] for k, v in S.items()}
        if q == 6: seeds = dict(C)
    G = {c: {l: max([S[(c, l)][0][0]] if S.get((c, l)) else [0.]) for l in ids} for c in cards}; found = collections.defaultdict(list)
    for (c, l), v in S.items(): found[l] += [[[[n, have.get(n, '')] for n in x[0]], x[1], round(p, 3)] for p, x in v[:1]]
    # 局部搜尋：最有價值的弱勢敵陣，每張卡各搜幾秒
    hard = sorted((l for l in ids if base[l] < .95), key=lambda l: -wt[l] * draft.use(base[l]))[:nw]

    def one(j):                                             # c＝None 是對照組：不拿任何新卡，用同樣時間搜
        i, (c, l) = j; o = Must(own + ([(c, '')] if c else []), TL[l], [l], tag='%s%d' % (tag, i % 3)); o.must = len(own) if c else None; ix = {n: q for q, (n, _) in enumerate(o.owned)}
        sd = [(tuple(ix[n] for n in x[0]), x[1], 0) for x in seeds.get((c, l), [])] + [(tuple(ix[n] for n in x[0]), x[1], 0) for x in C.get((c, l), [])] + ([(tuple(ix[n] for n in x[0]), x[1], 0) for _, x in L[l]] if not c else [])
        r = o.search(seeds=[x for x in dict.fromkeys(sd) if o.ok(x[0])], wide=60, secs=secs, final=400); return c, l, r[0][0], [[list(o.owned[q]) for q in r[0][1][0]], r[0][1][1], round(r[0][0], 3)]
    W = list(enumerate((c, l) for l in hard for c in [None] + [c for c in sorted(cards, key=lambda c: -G[c][l])[:2 if plan else 3] if G[c][l] > base[l] - (.08 if plan else .15)]))      # 每組只深搜對照組和最有希望的 2～3 張
    V = []
    for i in range(0, len(W), 3):
        with ThreadPoolExecutor(3) as ex:
            for c, l, p, row in ex.map(one, W[i:i + 3]): found[l].append(row); V.append((c, l, (tuple(n for n, _ in row[0]), row[1], l)))
    for (c, l, _), (p, _) in zip(V, run([x for _, _, x in V], 600, 51)):      # 深搜只看一關，這裡再用兩關平均、另一組種子重打，候選和對照組才公平
        if c: G[c][l] = max(G[c][l], p)
        else: base[l] = max(base[l], p)
    for l in L: found[l] += [[[[n, have[n]] for n in x[0]], x[1], round(p, 3)] for p, x in L[l][:2]]
    if plan:
        with open(R.WORK / 'pickteams.jsonl', 'a', encoding='utf-8') as f:
            for l, v in found.items(): f.write(json.dumps([l, [[[n for n, _ in t], s] for t, s, _ in v]], ensure_ascii=False) + '\n')
    else: draft.save(found, TL)
    if not quiet:
        cost = lambda c: sum(wt[l] * draft.use(max(base[l], G[c].get(l, 0) if c else 0)) for l in L); b0 = cost(None); print('現有：平均勝率 %.1f%%，到第 %d 關預期用 %.1f 次' % (100 * sum(wt[l] * base[l] for l in L) / sum(wt.values()), draft.END, b0))
        for c in sorted(cards, key=cost): print('  %s 少用 %.1f 次' % (c, b0 - cost(c)), ' '.join('%s%d %.0f→%.0f' % (R.ROG[l].get('name'), l, 100 * base[l], 100 * G[c][l]) for l in sorted(ids, key=lambda l: base[l] - G[c][l]) if G[c][l] > base[l] + .03)[:260])
    return base, G, wt


if __name__ == '__main__':
    t0 = time.time(); gains(sys.argv[2:], int(sys.argv[1]), quiet=False); print('%.0f 秒' % (time.time() - t0))
