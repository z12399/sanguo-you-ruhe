"""後段（第 100 關後 5 選 1）的選卡規劃。
run：對後段難隊（200 系列看第 185 關、300 系列看第 210 關）找「現有持牌＋最多 3 張後段卡（新卡不算銘文）」的好隊，存成隊庫 draft-<片>.jsonl。
value：用隊庫模擬之後的 5 選 1，算這一次先拿哪張，之後整段的平均勝率最高。
用法：python draft.py run <片> <秒數上限> [每組秒數] | value <現在關數> [候選 候選 …]"""
import collections, glob, json, os, random, sys, time
import numpy as np
import rogsim as R, opt, brain as B, libd
FAR, MID, MAXNEW, WAIT = 210, 185, 3, False                # WAIT＝True：推關程式在算的時候也照跑


def TL(l): return MID if l < 300 else FAR


def weights(stage):
    """到第 250 關前每組敵陣大約還會遇到幾次。"""
    a = max(0, 199 - stage) / 25; b = min(50, max(5, 250 - stage)) / 29
    return {l: (a if l < 311 else 0) + (b if l >= 300 else 0) for l in list(range(200, 214)) + list(range(300, 329))}


LATE = json.load(open(R.WORK / 'late.json', encoding='utf-8'))


class New(opt.Opt):
    """限制新卡（owned 清單第 m0 張以後）最多 MAXNEW 張。"""
    m0 = 0
    def ok(s, t): return sum(i >= s.m0 for i in t) <= MAXNEW and super().ok(t)


def pool(have): return [R.NAME[i] for i in sorted(R.POOL[3]) if R.NAME[i] not in have]


def lib(own, T=None):
    """隊庫：{敵陣: {新卡集合: (勝率, 隊伍, 兵法)}}；隊裡的舊卡都還在手上才算（銘文換過也算，影響小）。"""
    have = {n for n, _ in own}; G = collections.defaultdict(dict)
    for s in samples():
        if s.get('T', 126) != (T or TL(s['l'])): continue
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
            t0 = s.get('T', 126)
            for t, sid, p in s['teams']:
                if all(n in have for n, _ in t):
                    q = (tuple(n for n, _ in t), sid)
                    if (t0, p) > Q.get(q, (0, 0)): Q[q] = (t0, p)
    return [[list(t), sid, p, t0] for (t, sid), (t0, p) in sorted(Q.items(), key=lambda z: (z[1][0] < T - 45, -(z[1][1] + .004 * min(0, z[1][0] - T))))[:k]]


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
        l = max(wt, key=lambda l: wt[l] * (1.02 - bs[l]) / (1 + seen[l])); seen[l] += 1; T = TL(l)      # 越難、越常遇到的多找
        A = []; q = {n: .12 + LATE.get(n, 0) for n in P}
        while len(A) < min(13, len(P)): n = rng.choices(list(q), list(q.values()))[0]; A.append(n); del q[n]
        o = New(own + [(n, '') for n in A], T, [l], tag='dr%d' % part); o.m0 = len(own); o.rng.seed(time.time_ns()); pos = {n: i for i, (n, _) in enumerate(o.owned)}; seeds = libd.seeds(o, l, 6)
        Q = [(p, t, sid) for G in (lib(own), lib(own, 150), lib(own, 126)) for p, t, sid in G.get(l, {}).values()]
        for g in glob.glob(str(R.WORK / ('ceil-%d-*.json' % l))): Q += [(p, [(R.NAME[x[0]], '') for x in c[0]], c[1]) for p, c in json.load(open(g, encoding='utf-8'))[str(l)]['good'][:25]]
        rng.shuffle(Q); Q.sort(key=lambda z: -z[0] * (.5 + .5 * sum(n in pos for n, _ in z[1]) / len(z[1]))); s2 = []
        for p, t, sid in Q[:60]:                                # 有的卡留下，缺的跳過
            c = (tuple(pos[n] for n, _ in t if n in pos), sid, 0)
            if len(c[0]) >= 3: s2.append(c)
        o.search(seeds=[c for c in dict.fromkeys(seeds + s2)], iters=99, wide=220, per0=8, secs=secs, final=200, quiet=True); best = {}
        for c in o.top(400):                                    # 每種新卡組合留最好的一隊，再補打一次定勝率
            u = frozenset(i for i in c[0] if i >= o.m0)
            if u not in best and o.stat[c][1] >= 40: best[u] = c
        L = list(best.values())[:24]; o.eval(L, 250, 17); rows = [[[list(o.owned[i]) for i in c[0]], c[1], round(o.stat[(c, 17)][0] / o.stat[(c, 17)][1], 3)] for c in L]
        if not rows: time.sleep(5); continue
        f.write(json.dumps(dict(l=l, T=T, A=A, teams=rows), ensure_ascii=False) + '\n'); f.flush(); z = max(rows, key=lambda z: z[2]); have = {n for n, _ in own}; z0 = max([r[2] for r in rows if all(n in have for n, _ in r[0])] + [bs[l]])
        print(time.strftime('%H:%M:%S'), l, R.ROG[l].get('name'), '現有 %.0f%%' % (100 * z0), '最好 %.0f%%' % (100 * z[2]), '＋'.join(n for n, _ in z[0] if n not in have) or '（只用現有）', flush=True)
        bat = libd.battery(); time.sleep(3 if bat > 50 else 8 if bat > 40 else 30 if bat > 32 else 120)


def migrate(src=(150, 126), n=120):
    """把舊評估關數的隊庫（每組敵陣、每種新卡組合的最好一隊）拿到現在的評估關數重打，存成 draft-mig.jsonl。"""
    own = [tuple(x) for x in B.load()['owned']]; ins = dict(own); K = {}
    for T in src:
        for l, g in lib(own, T).items():
            for u, (p, t, sid) in g.items():
                if p < .25: continue
                t = [(a, ins.get(a, b)) for a, b in t]
                while R.cost(R.deck(t)) > R.cap(TL(l)): t.pop()
                K[(l, tuple(t), sid)] = 1
    K = list(K); w = R.run([(R.deck(t), sid, 0, TL(l), l) for l, t, sid in K], n, seed0=7700, tag='mig'); by = collections.defaultdict(list)
    for (l, t, sid), r in zip(K, w): by[l].append([[list(x) for x in t], sid, round(r['win'] / r['n'], 3)])
    with open(R.WORK / 'draft-mig.jsonl', 'w', encoding='utf-8') as f:
        for l, v in by.items(): f.write(json.dumps(dict(l=l, T=TL(l), A=[], teams=v), ensure_ascii=False) + '\n')
    print('搬了 %d 隊' % len(K), {l: (len(v), round(max(x[2] for x in v), 2)) for l, v in sorted(by.items())})


def value(stage, opts, sims=400, last=230, extra=()):
    """extra：cards.py 對這次候選直接搜到的結果（評估關數相同的 rows）。"""
    more = {r['l']: [(frozenset(need), p) for need, p in r['pool']] for r in extra}
    own = [tuple(x) for x in B.load()['owned']]; have = {n for n, _ in own}; P = pool(have); ix = {n: i for i, n in enumerate(P)}; G = lib(own); wt = {l: w for l, w in weights(stage).items() if w > .05}; W = sum(wt.values())
    M = {}; bs = bases(own, 'drv')
    for l in wt:
        L = [(u, p) for u, (p, _, _) in G.get(l, {}).items()] + more.get(l, []); b = max([bs[l]] + [p for u, p in L if not u])
        it = [(sum(1 << ix[n] for n in u), p) for u, p in L if u and all(n in ix for n in u) and p > b]; it.sort(key=lambda z: -z[1])
        M[l] = (b, [m for m, _ in it], [p for _, p in it])
    memo = {}

    def V(S):                                                   # 之後遇到的敵陣（按次數加權）的平均勝率
        if S not in memo:
            s = 0.
            for l, w in wt.items():
                b, ms, ps = M[l]; s += w * next((p for m, p in zip(ms, ps) if m & ~S == 0), b)
            memo[S] = s / W
        return memo[S]
    lv = [LATE.get(n, 0) for n in P]; picks = list(range((stage // 5) * 5 + 6, last, 5)); rng = random.Random(5); D = [[rng.sample(range(len(P)), 5) for _ in picks] for _ in range(sims)]; out = {}
    for c in [None] + list(opts):
        tot = 0.
        for d in D:
            S = (1 << ix[c]) if c else 0; w = 0.
            for s, off in zip(picks, d):
                w += V(S)                                        # 這一段 5 關用目前的牌打
                cand = [i for i in off if not S >> i & 1]
                if cand: i = max(cand, key=lambda i: V(S | 1 << i) + .012 * lv[i]); S |= 1 << i
            tot += (w + V(S)) / (1 + len(picks))
        out[c or '（不拿）'] = (tot / sims, V((1 << ix[c]) if c else 0))
    return out, {l: M[l][0] for l in wt}, G


if __name__ == '__main__':
    if sys.argv[1] == 'migrate': migrate()
    elif sys.argv[1] == 'run': run(int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]) if len(sys.argv) > 4 else 16)
    else:
        st = int(sys.argv[2]); own = B.load()['owned']; opts = sys.argv[3:] or sorted(pool({n for n, _ in own}), key=lambda n: -LATE.get(n, 0))[:30]; t0 = time.time(); r, b, G = value(st, opts, 400 if len(sys.argv) > 3 else 120)
        print('隊庫 %s；現有 %s' % (' '.join('%d:%d' % (l, len(G[l])) for l in sorted(G)), ' '.join('%s%d %.0f' % (R.ROG[l].get('name'), l, 100 * p) for l, p in sorted(b.items(), key=lambda z: z[1])[:10])))
        for c, (a, v) in sorted(r.items(), key=lambda z: -z[1][0]): print('  %s 之後平均 %.2f%%｜只加它 %.1f%%' % (c, 100 * a, 100 * v))
        print('%.0f 秒' % (time.time() - t0))
