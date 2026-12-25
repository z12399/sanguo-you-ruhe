"""後段（第 100 關後 5 選 1）的選卡規劃。
run：對第 FAR 關（現在 150）的難隊找「現有持牌＋最多 3 張後段卡（新卡不算銘文）」的好隊，存成隊庫 draft-<片>.jsonl。
value：用隊庫模擬之後的 5 選 1，算這一次先拿哪張，之後整段的平均勝率最高。
用法：python draft.py run <片> <秒數上限> [每組秒數] | value <現在關數> [候選 候選 …]"""
import collections, glob, json, random, sys, time
import numpy as np
import rogsim as R, opt, brain as B, libd
FAR, MAXNEW, WAIT = 150, 3, True                          # WAIT：推關程式在算的時候也照跑
LATE = json.load(open(R.WORK / 'late.json', encoding='utf-8'))


class New(opt.Opt):
    """限制新卡（owned 清單第 m0 張以後）最多 MAXNEW 張。"""
    m0 = 0
    def ok(s, t): return sum(i >= s.m0 for i in t) <= MAXNEW and super().ok(t)


def pool(have): return [R.NAME[i] for i in sorted(R.POOL[3]) if R.NAME[i] not in have]


def lib(own, T=FAR):
    """隊庫：{敵陣: {新卡集合: (勝率, 隊伍, 兵法)}}；隊裡的舊卡都還在手上才算（銘文換過也算，影響小）。"""
    have = {n for n, _ in own}; G = collections.defaultdict(dict)
    for g in glob.glob(str(R.WORK / 'draft-*.jsonl')):
        for x in open(g, encoding='utf-8'):
            s = json.loads(x)
            if T and s.get('T', 126) != T: continue
            for t, sid, p in s['teams']:
                u = frozenset(n for n, _ in t if n not in have)
                if p > G[s['l']].get(u, (0,))[0]: G[s['l']][u] = (p, t, sid)
    return G


def own_teams(own, l, k=12):
    """隊庫（含 cards.py 沒存的除外）裡，現在手上的牌就湊得齊的好隊：[(卡名順序, 兵法)]。實戰找隊時當起點。"""
    have = {n for n, _ in own}; T = []
    for g in glob.glob(str(R.WORK / 'draft-*.jsonl')):
        for x in open(g, encoding='utf-8'):
            s = json.loads(x)
            if s['l'] == l: T += [(p, tuple(n for n, _ in t), sid) for t, sid, p in s['teams'] if all(n in have for n, _ in t)]
    return list(dict.fromkeys((t, sid) for p, t, sid in sorted(T, reverse=True)))[:k]


def own_rows(own, l, k=16):
    """同 libd.rows 的格式 [[卡名順序, 兵法, 勝率, 評估關數]]：隊庫裡現在就湊得齊、而且是第 FAR 關實測的隊。"""
    have = {n for n, _ in own}; T = {}
    for g in glob.glob(str(R.WORK / 'draft-*.jsonl')):
        for x in open(g, encoding='utf-8'):
            s = json.loads(x)
            if s['l'] == l and s.get('T', 126) == FAR:
                for t, sid, p in s['teams']:
                    if all(n in have for n, _ in t): T[(tuple(n for n, _ in t), sid)] = p
    return [[list(t), sid, p, FAR] for (t, sid), p in sorted(T.items(), key=lambda z: -z[1])[:k]]


BASE = {}


def bases(own, tag='drb'):
    """只用手上的牌：把背景隊庫與隊庫裡不靠新卡的隊拿到第 126 關重打，回傳 {敵陣: 勝率}。"""
    key = json.dumps(sorted(own))
    if key in BASE: return BASE[key]
    have = {n for n, _ in own}; enc = {n: R.deck([(n, i)])[0] for n, i in own}; J = []
    for l in R.level_ids(FAR):
        L = [(r[0], r[1]) for r in libd.rows(l) if all(n in have for n in r[0])][:14]
        L += [(list(t), sid) for t, sid in own_teams(own, l, 14)]
        for t, sid in L:
            t = list(t)
            while R.cost(tuple(enc[n] for n in t)) > R.cap(FAR): t.pop()
            J.append((tuple(enc[n] for n in t), sid, 0, FAR, l))
    J = list(dict.fromkeys(J)); w = R.run(J, 60, seed0=4400, tag=tag); by = collections.defaultdict(list)
    for j, r in zip(J, w): by[j[4]].append((r['win'], j))
    K = [j for l in by for _, j in sorted(by[l], key=lambda z: -z[0])[:4]]; w = R.run(K, 300, seed0=5500, tag=tag); out = {}
    for j, r in zip(K, w): out[j[4]] = max(out.get(j[4], 0), r['win'] / r['n'])
    BASE[key] = {l: out.get(l, 0.) for l in R.level_ids(FAR)}; return BASE[key]


def run(part, limit, secs):
    t0 = time.time(); rng = random.Random(time.time_ns() + part); f = open(R.WORK / ('draft-%d.jsonl' % part), 'a', encoding='utf-8'); k = part
    while time.time() - t0 < limit:
        b = R.WORK / 'busy'
        while not WAIT and b.exists() and time.time() - b.stat().st_mtime < 420: time.sleep(1)
        own = [tuple(x) for x in B.load()['owned']]; P = pool({n for n, _ in own}); bs = bases(own); hard = [l for l in R.level_ids(FAR) if bs[l] < .9]; l = hard[k % len(hard)]; k += 1
        A = []; q = {n: .12 + LATE.get(n, 0) for n in P}
        while len(A) < 13: n = rng.choices(list(q), list(q.values()))[0]; A.append(n); del q[n]
        o = New(own + [(n, '') for n in A], FAR, [l], tag='dr%d' % part); o.m0 = len(own); o.rng.seed(time.time_ns()); pos = {n: i for i, (n, _) in enumerate(o.owned)}; seeds = libd.seeds(o, l, 8)
        T = [(p, t, sid) for G in (lib(own).get(l, {}), lib(own, 126).get(l, {})) for p, t, sid in G.values()]
        for g in glob.glob(str(R.WORK / ('ceil-%d-*.json' % l))): T += [(p, [(R.NAME[x[0]], '') for x in c[0]], c[1]) for p, c in json.load(open(g, encoding='utf-8'))[str(l)]['good'][:25]]
        rng.shuffle(T); T.sort(key=lambda z: -z[0] * (.5 + .5 * sum(n in pos for n, _ in z[1]) / len(z[1]))); s2 = []
        for p, t, sid in T[:60]:                                # 有的卡留下，缺的跳過
            c = (tuple(pos[n] for n, _ in t if n in pos), sid, 0)
            if len(c[0]) >= 3: s2.append(c)
        r = o.search(seeds=[c for c in dict.fromkeys(seeds + s2)], iters=99, wide=220, per0=8, secs=secs, final=200, quiet=True); best = {}
        for c in o.top(400):                                    # 每種新卡組合留最好的一隊，再補打一次定勝率
            u = frozenset(i for i in c[0] if i >= o.m0)
            if u not in best and o.stat[c][1] >= 40: best[u] = c
        L = list(best.values())[:24]; o.eval(L, 250, 17); rows = [[[list(o.owned[i]) for i in c[0]], c[1], round(o.stat[(c, 17)][0] / o.stat[(c, 17)][1], 3)] for c in L]
        if not rows: time.sleep(5); continue
        f.write(json.dumps(dict(l=l, T=FAR, A=A, teams=rows), ensure_ascii=False) + '\n'); f.flush(); z = max(rows, key=lambda z: z[2]); have = {n for n, _ in own}
        print(time.strftime('%H:%M:%S'), l, R.ROG[l].get('name'), '現有 %.0f%%' % (100 * bs[l]), '最好 %.0f%%' % (100 * z[2]), '＋'.join(n for n, _ in z[0] if n not in have) or '（只用現有）', flush=True)
        bat = libd.battery(); time.sleep(3 if bat > 50 else 8 if bat > 36 else 30 if bat > 30 else 120)


def migrate(src=126, n=150):
    """把另一個評估關數的隊庫（每組敵陣、每種新卡組合的最好一隊）拿到第 FAR 關重打，存成 draft-mig.jsonl。"""
    own = [tuple(x) for x in B.load()['owned']]; ins = dict(own); G = lib(own, src); K = []
    for l, g in G.items():
        for u, (p, t, sid) in g.items():
            if p < .25: continue
            t = [(a, ins.get(a, b)) for a, b in t]
            while R.cost(R.deck(t)) > R.cap(FAR): t.pop()
            K.append((l, t, sid))
    w = R.run([(R.deck(t), sid, 0, FAR, l) for l, t, sid in K], n, seed0=7700, tag='mig'); by = collections.defaultdict(list)
    for (l, t, sid), r in zip(K, w): by[l].append([[list(x) for x in t], sid, round(r['win'] / r['n'], 3)])
    with open(R.WORK / 'draft-mig.jsonl', 'w', encoding='utf-8') as f:
        for l, v in by.items(): f.write(json.dumps(dict(l=l, T=FAR, A=[], teams=v), ensure_ascii=False) + '\n')
    print('搬了 %d 隊' % len(K), {l: (len(v), round(max(x[2] for x in v), 2)) for l, v in sorted(by.items())})


def value(stage, opts, sims=400, last=155, extra=()):
    """extra：cards.py 對這次候選直接搜到的結果（同一關數的 rows）。"""
    more = {r['l']: [(frozenset(need), p) for need, p in r['pool']] for r in extra}
    own = [tuple(x) for x in B.load()['owned']]; have = {n for n, _ in own}; P = pool(have); ix = {n: i for i, n in enumerate(P)}; G = lib(own); ids = R.level_ids(FAR); one = np.uint64(1)
    M = {}; bs = bases(own, 'drv')
    for l in ids:
        L = [(u, p) for u, (p, _, _) in G.get(l, {}).items()] + more.get(l, []); b = max([bs[l]] + [p for u, p in L if not u])
        it = [(sum(1 << ix[n] for n in u), p) for u, p in L if u and all(n in ix for n in u) and p > b]; it.sort(key=lambda z: -z[1])
        M[l] = (b, [m for m, _ in it], [p for _, p in it])
    memo = {}

    def V(S):                                                   # 第 121 關後遇到隨機一組敵陣的平均勝率
        if S not in memo:
            s = 0.
            for l in ids:
                b, ms, ps = M[l]; s += next((p for m, p in zip(ms, ps) if m & ~S == 0), b)
            memo[S] = s / len(ids)
        return memo[S]
    lv = [LATE.get(n, 0) for n in P]; picks = list(range((stage // 5) * 5 + 6, last, 5)); rng = random.Random(5); D = [[rng.sample(range(len(P)), 5) for _ in picks] for _ in range(sims)]; out = {}
    for c in [None] + list(opts):
        tot = 0.
        for d in D:
            S = (1 << ix[c]) if c else 0; w = 0.
            for s, off in zip(picks, d):
                if s > 121: w += V(S)                            # 這一段 5 關用目前的牌打
                cand = [i for i in off if not S >> i & 1]
                if cand: i = max(cand, key=lambda i: V(S | 1 << i) + .012 * lv[i]); S |= 1 << i
            tot += (w + V(S)) / (1 + sum(s > 121 for s in picks))
        out[c or '（不拿）'] = (tot / sims, V((1 << ix[c]) if c else 0))
    return out, {l: M[l][0] for l in ids}, G


if __name__ == '__main__':
    if sys.argv[1] == 'migrate': migrate()
    elif sys.argv[1] == 'run': run(int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]) if len(sys.argv) > 4 else 16)
    else:
        st = int(sys.argv[2]); own = B.load()['owned']; opts = sys.argv[3:] or sorted(pool({n for n, _ in own}), key=lambda n: -LATE.get(n, 0))[:30]; t0 = time.time(); r, b, G = value(st, opts, 400 if len(sys.argv) > 3 else 120)
        print('隊庫 %s；現有 %s' % (' '.join('%d:%d' % (l, len(G[l])) for l in sorted(G)), ' '.join('%s%d %.0f' % (R.ROG[l].get('name'), l, 100 * p) for l, p in sorted(b.items(), key=lambda z: z[1])[:10])))
        for c, (a, v) in sorted(r.items(), key=lambda z: -z[1][0]): print('  %s 之後平均 %.2f%%｜只加它 %.1f%%' % (c, 100 * a, 100 * v))
        print('%.0f 秒' % (time.time() - t0))
