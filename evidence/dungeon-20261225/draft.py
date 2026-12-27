"""後段（第 100 關後 5 選 1）的選卡規劃。
run：對後段難隊（200 系列看第 MID 關、300～328 看第 FAR 關；第 300 關後才出現的 329～338 目前不規劃）找「現有持牌＋最多 3 張後段卡（新卡不算銘文）」的好隊，存成隊庫 draft-<片>.jsonl。
value：用隊庫模擬之後的 5 選 1，算這一次先拿哪張，之後整段的平均勝率最高。
用法：python draft.py run <片> <秒數上限> [每組秒數] | value <現在關數> [候選 候選 …]"""
import collections, glob, json, os, random, sys, time
import numpy as np
import rogsim as R, opt, brain as B, libd
FAR, LAST, MID, MAXNEW, WAIT = 318, 318, 186, 3, False                # WAIT＝True：推關程式在算的時候也照跑。2026-12-26 11:40 由 295／312 後移：次數大多用在第 301～345 關，而且有的隊會在 310～318 之間斷崖（呂綺玲308 93→43%）


def TL(l): return MID if l < 300 else FAR if l < 329 else LAST


SOFT = .4                                                  # 低於 45% 的敵陣：每進步 1% 記一點分數（累積潛力）。曹節隊就是「絕殺!」26→53%、再拿卑彌呼 →81%，分兩步解開的


def use(p):
    """勝率 p 的敵陣平均要用掉幾次重置或刷新：直接打是 (1-p)/p 次，太低就刷新（約 1.2 次）。比平均勝率更貼近「還能過幾關」：
    30%→50% 眼前幾乎沒幫助（反正會刷新），50%→90% 幫助最大。SOFT＝0 就是純粹的次數。"""
    return min((1 - p) / max(p, 1e-3), 1.2) + .02 * (1 - p) + SOFT * max(0, .45 - p)


END = 365                                                  # 規劃看到第幾關（2026-12-26 14:10：把「#」銘文算進計畫後，期望終點約第 365 關）
TOP = 339                                                  # 規劃到哪個敵陣編號為止（329～338 第 301 關才出現）


def ahead(stage):
    """從現在到公式第 END 關（同樣敵方等級）之前的每一關：[(實際關數, 難度折扣)]。公式第 200 關算 0、第 FAR 關以上算 1，中間平均約 0.3。
    敵方等級量到變陡時（rogsim.virtual），關數和難度都跟著變。"""
    out = []
    for s in range(stage, 999):
        v = R.virtual(s)
        if v > END: break
        out.append((s, 1 if v >= FAR else (max(0, v - 200) / (FAR - 200)) ** 1.7))
    return out


def segs(stage):
    """還有幾關（難度加權後）：(第 200 關前, 第 201～300 關, 第 301 關後)。"""
    A = ahead(stage); return .6 * sum(s <= 200 for s, _ in A), sum(g for s, g in A if 200 < s <= 300), sum(g for s, g in A if s > 300)


def weights(stage):
    """之後每組敵陣大約還會遇到幾次（難度加權後）。第 200 關前也會遇到 300～310，但那時比規劃關數 FAR 容易很多，只算一點點。"""
    w = {l: 0. for l in list(range(200, 214)) + list(range(300, TOP))}
    for s, g in ahead(stage):
        ids = [l for l in R.level_ids(s) if l in w]
        for l in ids: w[l] += ((.6 if l < 300 else .06) if s <= 200 else g) / len(ids)
    return w


LATE = json.load(open(R.WORK / 'late.json', encoding='utf-8'))


class New(opt.Opt):
    """限制新卡（owned 清單第 m0 張以後）最多 MAXNEW 張。"""
    m0 = 0
    def ok(s, t): return sum(i >= s.m0 for i in t) <= MAXNEW and super().ok(t)


def pool(have): return [R.NAME[i] for i in sorted(R.POOL[4]) if R.NAME[i] not in have]      # 第 301 關起改用池 4（多關平、黃舞蝶、曹植、魔*孟獲；2026-12-27 10:53 實際看到關平和曹植），之前是池 3


def lib(own, T=None):
    """隊庫：{敵陣: {新卡集合: (勝率, 隊伍, 兵法)}}；隊裡的舊卡都還在手上才算（銘文換過也算，影響小）。"""
    have = {n for n, _ in own}; G = collections.defaultdict(dict)
    for s in samples():
        if s.get('T', 114) != (T or TL(s['l'])): continue
        for t, sid, p in s['teams']:
            u = frozenset(n for n, _ in t if n not in have)
            if p > G[s['l']].get(u, (0,))[0]: G[s['l']][u] = (p, t, sid)
    return G


_C = {}


def samples():
    """所有隊庫檔的內容（檔案沒變就用上次讀的）。"""
    out = []
    for g in sorted(glob.glob(str(R.WORK / 'draft-*.jsonl'))):
        k = os.path.getsize(g)
        if _C.get(g, (0,))[0] != k: _C[g] = (k, [json.loads(x) for x in open(g, encoding='utf-8') if x.endswith('\n')])
        out += _C[g][1]
    return out


def save(T, TL):
    """T＝{敵陣: [[隊, 兵法, 勝率]]} 寫進隊庫；TL＝各敵陣的評估關數。"""
    with open(R.WORK / 'draft-7.jsonl', 'a', encoding='utf-8') as f:
        for l, v in T.items(): f.write(json.dumps(dict(l=l, T=TL[l], A=[], teams=v), ensure_ascii=False) + '\n')


def own_rows(own, l, k=16, T=None):
    """同 libd.rows 的格式 [[卡名順序, 兵法, 勝率, 評估關數]]：隊庫裡現在就湊得齊的隊；評估關數離 T（預設 FAR）近的優先。"""
    have = {n for n, _ in own}; Q = {}; T = T or TL(l)
    for s in samples():
        if s['l'] == l:
            t0 = s.get('T', 114)
            for t, sid, p in s['teams']:
                if all(n in have for n, _ in t):
                    q = (tuple(n for n, _ in t), sid)
                    if (t0, p) > Q.get(q, (0, 0)): Q[q] = (t0, p)
    return [[list(t), sid, p, t0] for (t, sid), (t0, p) in sorted(Q.items(), key=lambda z: (z[1][0] < T - 27, -(z[1][1] + .008 * min(0, z[1][0] - T))))[:k]]


def own_teams(own, l, k=12): return [(tuple(t), sid) for t, sid, _, _ in own_rows(own, l, k)]


BASE = {}


def bases(own, tag='drb', at=None, k=9, n=250):
    """只用手上的牌：把隊庫裡湊得齊的隊拿到各敵陣的評估關數重打，回傳 {敵陣: 勝率}。at＝{敵陣: 關數} 可另外指定。"""
    at = at or {l: TL(l) for l in weights(150)}; key = json.dumps([sorted(own), sorted(at.items())])
    if key in BASE: return BASE[key]
    have = {n for n, _ in own}; enc = {n: R.deck([(n, i)])[0] for n, i in own}; J = []
    for l, T in at.items():
        for r in own_rows(own, l, k, T) + [r for r in libd.rows(l) if all(n in have for n in r[0])][:4]:
            t = list(r[0])
            while R.cost(tuple(enc[n] for n in t)) > R.cap(T): t.pop()
            J.append((tuple(enc[n] for n in t), r[1], 0, T, l))
    J = list(dict.fromkeys(J)); by = collections.defaultdict(list)
    for j, r in zip(J, R.run(J, 50, seed0=4400, tag=tag)): by[j[4]].append((r['win'] + .02 * (r['left_down'] - r['left_up']), j))
    K = [j for l in by for _, j in sorted(by[l], key=lambda z: -z[0])[:3]]; out = {l: 0. for l in at}
    for j, r in zip(K, R.run(K, n, seed0=5500, tag=tag)): out[j[4]] = max(out[j[4]], r['win'] / r['n'])
    BASE[key] = out; return out


def run(part, limit, secs):
    t0 = time.time(); rng = random.Random(time.time_ns() + part); f = open(R.WORK / ('draft-%d.jsonl' % part), 'a', encoding='utf-8'); seen = collections.Counter()
    while time.time() - t0 < limit:
        b = R.WORK / 'busy'
        while not WAIT and b.exists() and time.time() - b.stat().st_mtime < 420: time.sleep(1)
        d = B.load(); own = [tuple(x) for x in d['owned']]; P = pool({n for n, _ in own}); bs = bases(own); wt = weights(libd.stage_now(d))
        l = max(wt, key=lambda l: wt[l] * use(bs[l]) / (1 + seen[l])); seen[l] += 1; T = TL(l)      # 越難、越常遇到的多找
        A = []; q = {n: .12 + LATE.get(n, 0) for n in P}
        while len(A) < min(13, len(P)): n = rng.choices(list(q), list(q.values()))[0]; A.append(n); del q[n]
        import fast; o = fast.Few(own + [(n, '') for n in A], T, [l], tag='dr%d' % part, mix=.5); o.m0 = len(own); o.rng.seed(time.time_ns()); pos = {n: i for i, (n, _) in enumerate(o.owned)}; seeds = libd.seeds(o, l, 6)
        Q = [(p, t, sid) for G in (lib(own), lib(own, 260), lib(own, 235)) for p, t, sid in G.get(l, {}).values()]
        for g in glob.glob(str(R.WORK / ('ceil-%d-*.json' % l))): Q += [(p, [(R.NAME[x[0]], '') for x in c[0]], c[1]) for p, c in json.load(open(g, encoding='utf-8'))[str(l)]['good'][:25]]
        rng.shuffle(Q); Q.sort(key=lambda z: -z[0] * (.5 + .5 * sum(n in pos for n, _ in z[1]) / len(z[1]))); s2 = []
        for p, t, sid in Q[:60]:                                # 有的卡留下，缺的跳過
            c = (tuple(pos[n] for n, _ in t if n in pos), sid, 0)
            if len(c[0]) >= 3: s2.append(c)
        o.search(seeds=[c for c in dict.fromkeys(seeds + s2)], wide=150, secs=secs, final=200); best = {}
        for c in o.top(400):                                    # 每種新卡組合留最好的一隊，再補打一次定勝率
            u = frozenset(i for i in c[0] if i >= o.m0)
            if u not in best and o.stat[c][1] >= 40: best[u] = c
        L = list(best.values())[:24]; o.eval(L, 250, 17); rows = [[[list(o.owned[i]) for i in c[0]], c[1], round(o.stat[(c, 17)][0] / o.stat[(c, 17)][1], 3)] for c in L]
        if not rows: time.sleep(5); continue
        f.write(json.dumps(dict(l=l, T=T, A=A, teams=rows), ensure_ascii=False) + '\n'); f.flush(); z = max(rows, key=lambda z: z[2]); have = {n for n, _ in own}; z0 = max([r[2] for r in rows if all(n in have for n, _ in r[0])] + [bs[l]])
        print(time.strftime('%H:%M:%S'), l, R.ROG[l].get('name'), '現有 %.0f%%' % (100 * z0), '最好 %.0f%%' % (100 * z[2]), '＋'.join(n for n, _ in z[0] if n not in have) or '（只用現有）', flush=True)
        bat = libd.battery() or 0; time.sleep(3 if bat > 50 else 8 if bat > 40 else 30 if bat > 32 else 120)


def migrate(name='mig8', n=100, most=60, keep=16, old=(186, 260, 218)):
    """改了評估關數以後，把舊關數的隊庫拿到現在的評估關數重打，存成 draft-<name>.jsonl：現在就湊得齊的隊每組敵陣最多 keep 隊，
    需要新卡的隊每種新卡組合留最好的一隊（最多 most 種）。old＝舊的（200 系列、300～328、329～338）評估關數。"""
    own = [tuple(x) for x in B.load()['owned']]; ins = dict(own); K = {}
    for l in weights(150):
        src = old[0] if l < 300 else old[1] if l < 329 else old[2]; g = dict(lib(own, src).get(l, {}))
        for u, q in (lib(own, 207).get(l, {}) if l >= 329 else {}).items():
            if u not in g or q[0] > g[u][0]: g[u] = q
        b = max((q[0] for u, q in g.items() if not u), default=0)
        C = [(t, sid) for t, sid, _, _ in own_rows(own, l, keep, src)] + [([a for a, _ in t], sid) for u, (p, t, sid) in sorted(g.items(), key=lambda z: -z[1][0])[:most] if u and p >= max(.1, b - .06)]
        for t, sid in C:
            t = [(a, ins.get(a, '')) for a in t]
            while R.cost(R.deck(t)) > R.cap(TL(l)): t.pop()
            K[(l, tuple(t), sid)] = 1
    K = list(K); w = R.run([(R.deck(t), sid, 0, TL(l), l) for l, t, sid in K], n, seed0=7700, tag='mig'); by = collections.defaultdict(list)
    for (l, t, sid), r in zip(K, w): by[l].append([[list(x) for x in t], sid, round(r['win'] / r['n'], 3)])
    with open(R.WORK / ('draft-%s.jsonl' % name), 'w', encoding='utf-8') as f:
        for l, v in by.items(): f.write(json.dumps(dict(l=l, T=TL(l), A=[], teams=v), ensure_ascii=False) + '\n')
    print('搬了 %d 隊' % len(K), ' '.join('%s%d:%.0f' % (R.ROG[l].get('name'), l, 100 * max(x[2] for x in v)) for l, v in sorted(by.items(), key=lambda z: max(x[2] for x in z[1]))))


def value(stage, opts, sims=400, extra=()):
    """每個候選：從現在到第 END 關預期用掉幾次重置＋刷新（越少越好）。之後的 5 選 1 用隊庫模擬，每次挑讓後面消耗最少的。
    extra：這次候選直接搜到的結果 [{l, pool: [[要的新卡], 勝率]}]。回傳 ({候選: (總消耗, 只加它的話 200 關前、200～299 關、300 關後的每關消耗)}, 現有勝率, 隊庫)。"""
    more = {r['l']: [(frozenset(need), p) for need, p in r['pool']] for r in extra}
    own = [tuple(x) for x in B.load()['owned']]; have = {n for n, _ in own}; P = pool(have); ix = {n: i for i, n in enumerate(P)}; G = lib(own); ids = list(weights(150)); M = {}; bs = bases(own, 'drv')
    for l in ids:
        L = [(u, p) for u, (p, _, _) in G.get(l, {}).items()] + more.get(l, []); b = max([bs[l]] + [p for u, p in L if not u])
        it = [(sum(1 << ix[n] for n in u), p) for u, p in L if u and all(n in ix for n in u) and p > b]; it.sort(key=lambda z: -z[1])
        M[l] = (use(b), [m for m, _ in it], [use(p) for _, p in it])
    memo = {}; grp = [[l for l in ids if l < 311], [l for l in ids if 300 <= l < 329], [l for l in ids if l >= 300]]; dot = lambda x, w: sum(a * b for a, b in zip(x, w))

    def V(S):                                                   # (第 199 關前, 第 200～299 關, 第 300 關後) 平均每關消耗
        if S not in memo:
            c = {}
            for l in ids: b, ms, us = M[l]; c[l] = next((u for m, u in zip(ms, us) if m & ~S == 0), b)
            memo[S] = tuple(sum(c[l] for l in g) / len(g) for g in grp)
        return memo[S]
    s0 = (stage // 5) * 5 + 1; picks = list(range(s0 + 5, END, 5)); W = [segs(s) for s in [s0] + picks] + [(0, 0, 0)]
    lv = [LATE.get(n, 0) for n in P]; rng = random.Random(5); D = [[rng.sample(range(len(P)), 5) for _ in picks] for _ in range(sims)]; out = {}
    for c in [None] + list(opts):
        tot = 0.
        for d in D:
            S = (1 << ix[c]) if c else 0
            for i in range(len(picks) + 1):
                tot += dot(V(S), [p - q for p, q in zip(W[i], W[i + 1])])
                if i < len(picks):
                    cand = [q for q in d[i] if not S >> q & 1]
                    if cand: S |= 1 << min(cand, key=lambda q: dot(V(S | 1 << q), W[i + 1]) - .5 * lv[q])
        out[c or '（不拿）'] = (tot / sims, *V((1 << ix[c]) if c else 0))
    return out, {l: max([bs[l]] + [p for u, p in [(u, q[0]) for u, q in G.get(l, {}).items()] + more.get(l, []) if not u]) for l in ids}, G


if __name__ == '__main__':
    if sys.argv[1] == 'migrate': migrate()
    elif sys.argv[1] == 'run': run(int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]) if len(sys.argv) > 4 else 16)
    else:
        st = int(sys.argv[2]); own = B.load()['owned']; opts = sys.argv[3:] or sorted(pool({n for n, _ in own}), key=lambda n: -LATE.get(n, 0))[:30]; t0 = time.time(); r, b, G = value(st, opts, 400 if len(sys.argv) > 3 else 120)
        print('隊庫 %s；現有 %s' % (' '.join('%d:%d' % (l, len(G[l])) for l in sorted(G)), ' '.join('%s%d %.0f' % (R.ROG[l].get('name'), l, 100 * p) for l, p in sorted(b.items(), key=lambda z: z[1])[:10])))
        for c, (t, x, y, z) in sorted(r.items(), key=lambda z: z[1][0]): print('  %s 到第 %d 關預期用 %.1f 次｜只加它：每關 200 前 %.3f、200～299 %.3f、300 後 %.3f' % (c, END, t, x, y, z))
        print('%.0f 秒' % (time.time() - t0))
